from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
from typing import Sequence

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.action import ControlAction
from app.models.enums import IncidentStatus
from app.models.incident import Incident
from app.models.node import Node
from app.models.policy import SimulationConfig
from app.models.scenario import ScenarioRun, ScenarioTemplate
from app.models.telemetry import MetricPoint
from app.schemas.dashboard import (
    ControlActionRead,
    DashboardOverviewRead,
    HeatmapCellRead,
    MetricCardRead,
    NodeRankingRead,
    RegionSummaryRead,
    ScenarioBannerRead,
)
from app.schemas.incidents import IncidentRead
from app.schemas.common import TrendPoint
from app.services.cache import StateCache
from app.services.incidents import IncidentService
from app.services.telemetry import TelemetryService
from app.simulator.engine import phase_for_tick, scenario_progress


OVERVIEW_CACHE_KEY = "ranpulse:overview"
WINDOW_MINUTES = 15
TREND_POINTS = 12


class DashboardService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.telemetry = TelemetryService(session)
        self.incidents = IncidentService(session)
        self.cache = StateCache()

    async def overview(self, use_cache: bool = True) -> DashboardOverviewRead:
        if use_cache:
            cached = await self.cache.get_json(OVERVIEW_CACHE_KEY)
            if cached:
                return DashboardOverviewRead.model_validate(cached)

        payload = await self.compute_overview()
        await self.cache.set_json(OVERVIEW_CACHE_KEY, payload.model_dump(mode="json"))
        return payload

    async def compute_overview(self) -> DashboardOverviewRead:
        nodes = list((await self.session.execute(select(Node).order_by(Node.region, Node.name))).scalars().all())
        latest_map = await self.telemetry.latest_by_node()
        recent_metrics = await self.telemetry.recent_window(hours=6)
        incidents = list(
            (
                await self.session.execute(
                    select(Incident).order_by(desc(Incident.last_seen_at)).limit(50)
                )
            )
            .scalars()
            .all()
        )
        actions = list(
            (
                await self.session.execute(
                    select(ControlAction).order_by(desc(ControlAction.created_at)).limit(50)
                )
            )
            .scalars()
            .all()
        )

        latest_metrics = [latest_map[node.id] for node in nodes if node.id in latest_map]
        total_throughput = sum(metric.throughput_mbps for metric in latest_metrics)
        avg_latency = self._average(metric.latency_ms for metric in latest_metrics)
        avg_congestion = self._average(metric.congestion_score for metric in latest_metrics)
        avg_health = self._average(metric.health_score for metric in latest_metrics)
        total_sessions = int(round(sum(metric.active_sessions for metric in latest_metrics)))
        open_incidents = [incident for incident in incidents if incident.status in {IncidentStatus.OPEN, IncidentStatus.ACKNOWLEDGED}]
        recent_scaling = [action for action in actions if action.action_type.value in {"scale_up", "scale_down", "rebalance"}]
        metric_buckets = TelemetryService.bucket_metrics(recent_metrics, minutes=WINDOW_MINUTES)
        bucket_summaries = [self._summarize_metric_bucket(items) for items in metric_buckets.values()]
        previous_window = bucket_summaries[-2] if len(bucket_summaries) > 1 else None
        throughput_trend, latency_trend, incident_trend, scaling_trend = self._build_trends(metric_buckets, incidents, actions)

        node_by_id = {node.id: node for node in nodes}
        region_map: dict[str, list] = defaultdict(list)
        for metric in latest_metrics:
            node = node_by_id[metric.node_id]
            region_map[node.region].append((node, metric))

        hot_regions = sum(1 for region in region_map.values() if self._average(metric.congestion_score for _, metric in region) >= 72)
        latest_incident_creations = int(incident_trend[-1].value) if incident_trend else 0

        overview_cards = [
            MetricCardRead(
                label="Network Health",
                value=f"{avg_health:.0f}%",
                helper="Composite service health across active cells and controllers",
                tone="success" if avg_health >= 82 else "warning",
                change=self._format_absolute_delta(
                    avg_health,
                    previous_window["health_score"] if previous_window else None,
                    suffix="pts vs prior window",
                ),
            ),
            MetricCardRead(
                label="Aggregate Throughput",
                value=f"{total_throughput / 1000:.2f} Gbps",
                helper="User-plane throughput across all simulated nodes",
                tone="info",
                change=self._format_percent_delta(
                    total_throughput,
                    previous_window["throughput_mbps"] if previous_window else None,
                    suffix="vs prior window",
                ),
            ),
            MetricCardRead(
                label="Average Latency",
                value=f"{avg_latency:.1f} ms",
                helper="Regional transport latency approximation across active nodes",
                tone="warning" if avg_latency >= 32 else "success",
                change=self._format_absolute_delta(
                    avg_latency,
                    previous_window["latency_ms"] if previous_window else None,
                    suffix="ms vs prior window",
                ),
            ),
            MetricCardRead(
                label="Congestion Pressure",
                value=f"{avg_congestion:.0f}",
                helper="Composite congestion score from utilization, jitter, and packet loss",
                tone="danger" if avg_congestion >= 78 else "warning",
                change=(
                    self._format_absolute_delta(
                        avg_congestion,
                        previous_window["congestion_score"] if previous_window else None,
                        suffix="pts vs prior window",
                    )
                    if hot_regions == 0
                    else f"{hot_regions} hot regions above watch threshold"
                ),
            ),
            MetricCardRead(
                label="Active Sessions",
                value=f"{total_sessions:,}",
                helper="Current simulated subscribers, signaling sessions, and bearer churn",
                tone="info",
                change=self._format_percent_delta(
                    total_sessions,
                    previous_window["active_sessions"] if previous_window else None,
                    suffix="vs prior window",
                ),
            ),
            MetricCardRead(
                label="Open Incidents",
                value=str(len(open_incidents)),
                helper="Active congestion, latency, packet-loss, and health incidents",
                tone="danger" if open_incidents else "success",
                change=(
                    f"{latest_incident_creations} created in the last {WINDOW_MINUTES}m"
                    if latest_incident_creations
                    else f"{len(recent_scaling)} control actions on record"
                ),
            ),
        ]

        region_summary = sorted(
            [
                RegionSummaryRead(
                    region=region,
                    node_count=len(entries),
                    health_score=round(sum(metric.health_score for _, metric in entries) / len(entries), 2),
                    throughput_mbps=round(sum(metric.throughput_mbps for _, metric in entries), 2),
                    avg_utilization_pct=round(sum(metric.utilization_pct for _, metric in entries) / len(entries), 2),
                    open_incidents=sum(1 for incident in open_incidents if incident.region == region),
                )
                for region, entries in region_map.items()
            ],
            key=lambda entry: (-entry.open_incidents, entry.health_score, entry.region),
        )

        ranking = sorted(
            [
                NodeRankingRead(
                    id=node.id,
                    name=node.name,
                    region=node.region,
                    status=metric.health_status,
                    throughput_mbps=metric.throughput_mbps,
                    latency_ms=metric.latency_ms,
                    congestion_score=metric.congestion_score,
                    health_score=metric.health_score,
                )
                for node, metric in ((node_by_id[metric.node_id], metric) for metric in latest_metrics)
            ],
            key=lambda entry: (entry.health_score, -entry.congestion_score),
        )[:8]

        heatmap = sorted(
            [
                HeatmapCellRead(
                    region=node.region,
                    node_name=node.name,
                    utilization_pct=metric.utilization_pct,
                    congestion_score=metric.congestion_score,
                    health_score=metric.health_score,
                )
                for node, metric in ((node_by_id[metric.node_id], metric) for metric in latest_metrics)
            ],
            key=lambda cell: (-cell.congestion_score, cell.health_score, cell.node_name),
        )

        action_nodes = {action.node_id: node_by_id.get(action.node_id) for action in actions if action.node_id}
        recent_actions = [
            ControlActionRead(
                id=action.id,
                node_id=action.node_id,
                node_name=action_nodes.get(action.node_id).name if action.node_id and action_nodes.get(action.node_id) else None,
                action_type=action.action_type.value,
                outcome=action.outcome.value,
                reason=action.reason,
                previous_capacity=action.previous_capacity,
                new_capacity=action.new_capacity,
                created_at=action.created_at,
                details=action.details,
            )
            for action in actions[:8]
        ]

        active_incidents = [await self.incidents.serialize(incident) for incident in open_incidents[:8]]

        simulation = await self.session.get(SimulationConfig, "default")
        banner = await self._build_scenario_banner(simulation)

        return DashboardOverviewRead(
            generated_at=datetime.now(timezone.utc),
            overview_cards=overview_cards,
            throughput_trend=throughput_trend,
            latency_trend=latency_trend,
            incident_trend=incident_trend,
            scaling_trend=scaling_trend,
            region_summary=region_summary,
            node_ranking=ranking,
            heatmap=heatmap,
            active_incidents=active_incidents,
            recent_actions=recent_actions,
            active_scenario=banner,
        )

    async def _build_scenario_banner(self, simulation: SimulationConfig | None) -> ScenarioBannerRead:
        if not simulation or not simulation.active_run_id or not simulation.active_scenario_slug:
            return ScenarioBannerRead(active_run_id=None, scenario_slug=None, phase="Baseline", progress_pct=0)
        run = await self.session.get(ScenarioRun, simulation.active_run_id)
        template = await self.session.get(ScenarioTemplate, simulation.active_scenario_slug)
        if not run or not template:
            return ScenarioBannerRead(active_run_id=None, scenario_slug=None, phase="Baseline", progress_pct=0)
        elapsed_seconds = int(run.elapsed_ticks * simulation.tick_interval_seconds)
        phase = phase_for_tick(
            {
                "timeline": template.timeline,
                "duration_seconds": template.duration_seconds,
            },
            elapsed_seconds,
        )
        return ScenarioBannerRead(
            active_run_id=run.id,
            scenario_slug=run.scenario_slug,
            phase=phase.get("label", "running"),
            progress_pct=round(
                scenario_progress({"duration_seconds": template.duration_seconds}, elapsed_seconds),
                2,
            ),
        )

    def _build_trends(
        self,
        metric_buckets: dict[datetime, list[MetricPoint]],
        incidents: Sequence[Incident],
        actions: Sequence[ControlAction],
    ) -> tuple[list[TrendPoint], list[TrendPoint], list[TrendPoint], list[TrendPoint]]:
        bucket_order = list(metric_buckets.keys())[-TREND_POINTS:]
        bucket_summaries = {bucket: self._summarize_metric_bucket(items) for bucket, items in metric_buckets.items()}
        throughput_trend = [
            TrendPoint(timestamp=bucket, value=bucket_summaries[bucket]["throughput_mbps"])
            for bucket in bucket_order
        ]
        latency_trend = [
            TrendPoint(timestamp=bucket, value=bucket_summaries[bucket]["latency_ms"])
            for bucket in bucket_order
        ]

        incident_counts: dict[datetime, int] = defaultdict(int)
        for incident in incidents:
            bucket = self._floor_bucket(incident.created_at)
            incident_counts[bucket] += 1

        scaling_counts: dict[datetime, int] = defaultdict(int)
        for action in actions:
            bucket = self._floor_bucket(action.created_at)
            scaling_counts[bucket] += 1

        if bucket_order:
            incident_trend = [TrendPoint(timestamp=bucket, value=float(incident_counts.get(bucket, 0))) for bucket in bucket_order]
            scaling_trend = [TrendPoint(timestamp=bucket, value=float(scaling_counts.get(bucket, 0))) for bucket in bucket_order]
        else:
            incident_trend = [TrendPoint(timestamp=timestamp, value=float(value)) for timestamp, value in sorted(incident_counts.items())][-TREND_POINTS:]
            scaling_trend = [TrendPoint(timestamp=timestamp, value=float(value)) for timestamp, value in sorted(scaling_counts.items())][-TREND_POINTS:]

        return throughput_trend, latency_trend, incident_trend, scaling_trend

    def _summarize_metric_bucket(self, items: Sequence[MetricPoint]) -> dict[str, float]:
        metrics_by_node: dict[str, list[MetricPoint]] = defaultdict(list)
        for item in items:
            metrics_by_node[item.node_id].append(item)

        per_node = []
        for node_metrics in metrics_by_node.values():
            per_node.append(
                {
                    "throughput_mbps": self._average(metric.throughput_mbps for metric in node_metrics),
                    "latency_ms": self._average(metric.latency_ms for metric in node_metrics),
                    "congestion_score": self._average(metric.congestion_score for metric in node_metrics),
                    "health_score": self._average(metric.health_score for metric in node_metrics),
                    "active_sessions": self._average(metric.active_sessions for metric in node_metrics),
                }
            )

        return {
            "throughput_mbps": round(sum(metric["throughput_mbps"] for metric in per_node), 2),
            "latency_ms": round(self._average(metric["latency_ms"] for metric in per_node), 2),
            "congestion_score": round(self._average(metric["congestion_score"] for metric in per_node), 2),
            "health_score": round(self._average(metric["health_score"] for metric in per_node), 2),
            "active_sessions": round(sum(metric["active_sessions"] for metric in per_node), 2),
        }

    def _floor_bucket(self, value: datetime, minutes: int = WINDOW_MINUTES) -> datetime:
        return value.replace(minute=(value.minute // minutes) * minutes, second=0, microsecond=0)

    def _average(self, values) -> float:
        collected = list(values)
        if not collected:
            return 0.0
        return round(sum(collected) / len(collected), 2)

    def _format_percent_delta(self, current: float, previous: float | None, *, suffix: str) -> str:
        if previous is None or previous <= 0:
            return "Baseline window"
        delta = ((current - previous) / previous) * 100
        return f"{delta:+.1f}% {suffix}"

    def _format_absolute_delta(self, current: float, previous: float | None, *, suffix: str) -> str:
        if previous is None:
            return "Baseline window"
        return f"{current - previous:+.1f} {suffix}"
