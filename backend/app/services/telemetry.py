from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timedelta, timezone

from sqlalchemy import delete, desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.telemetry import MetricPoint
from app.simulator.engine import GeneratedMetric


class TelemetryService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def persist_generated(self, metrics: list[GeneratedMetric]) -> list[MetricPoint]:
        rows: list[MetricPoint] = []
        for metric in metrics:
            row = MetricPoint(
                node_id=metric.node_id,
                scenario_slug=metric.scenario_slug,
                recorded_at=metric.recorded_at,
                throughput_mbps=metric.throughput_mbps,
                latency_ms=metric.latency_ms,
                jitter_ms=metric.jitter_ms,
                packet_loss_pct=metric.packet_loss_pct,
                utilization_pct=metric.utilization_pct,
                congestion_score=metric.congestion_score,
                active_sessions=metric.active_sessions,
                scale_status=metric.scale_status,
                health_status=metric.health_status,
                health_score=metric.health_score,
                service_health=metric.service_health,
            )
            self.session.add(row)
            rows.append(row)
        await self.session.flush()
        return rows

    async def latest_by_node(self) -> dict[str, MetricPoint]:
        recent = await self.session.execute(select(MetricPoint).order_by(desc(MetricPoint.recorded_at)).limit(2000))
        latest: dict[str, MetricPoint] = {}
        for metric in recent.scalars():
            if metric.node_id not in latest:
                latest[metric.node_id] = metric
        return latest

    async def history_for_node(self, node_id: str, limit: int = 72) -> list[MetricPoint]:
        result = await self.session.execute(
            select(MetricPoint)
            .where(MetricPoint.node_id == node_id)
            .order_by(desc(MetricPoint.recorded_at))
            .limit(limit)
        )
        return list(reversed(list(result.scalars().all())))

    async def recent_window(self, hours: int = 6) -> list[MetricPoint]:
        since = datetime.now(timezone.utc) - timedelta(hours=hours)
        result = await self.session.execute(
            select(MetricPoint).where(MetricPoint.recorded_at >= since).order_by(MetricPoint.recorded_at)
        )
        return list(result.scalars().all())

    async def prune_older_than(self, hours: int) -> int:
        cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
        to_prune = list(
            (
                await self.session.execute(select(MetricPoint.id).where(MetricPoint.recorded_at < cutoff))
            )
            .scalars()
            .all()
        )
        if to_prune:
            await self.session.execute(delete(MetricPoint).where(MetricPoint.id.in_(to_prune)))
        return len(to_prune)

    @staticmethod
    def bucket_metrics(metrics: list[MetricPoint], minutes: int = 15) -> dict[datetime, list[MetricPoint]]:
        buckets: dict[datetime, list[MetricPoint]] = defaultdict(list)
        for metric in metrics:
            bucket = metric.recorded_at.replace(
                minute=(metric.recorded_at.minute // minutes) * minutes,
                second=0,
                microsecond=0,
            )
            buckets[bucket].append(metric)
        return dict(sorted(buckets.items(), key=lambda item: item[0]))
