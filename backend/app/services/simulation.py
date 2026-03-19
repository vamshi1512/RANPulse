from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.models.action import ControlAction
from app.models.enums import ActionOutcome, ActionType, ScenarioRunStatus
from app.models.node import Node
from app.models.scenario import ScenarioRun, ScenarioTemplate
from app.services.cache import StateCache
from app.services.control_plane import ControlPlaneService
from app.services.dashboard import OVERVIEW_CACHE_KEY, DashboardService
from app.services.event_bus import EventBus
from app.services.incidents import IncidentService
from app.services.policies import PolicyService
from app.services.telemetry import TelemetryService
from app.simulator.catalog import scenario_catalog
from app.simulator.engine import build_metric


class SimulationRunner:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self.session_factory = session_factory
        self.cache = StateCache()
        self.bus = EventBus()

    async def step(self) -> None:
        async with self.session_factory() as session:
            policy_service = PolicyService(session)
            policy = await policy_service.get_policy()
            simulation = await policy_service.get_simulation()

            nodes = list((await session.execute(select(Node).order_by(Node.region, Node.name))).scalars().all())
            if not nodes:
                await session.commit()
                return

            template_map = {template["slug"]: template for template in scenario_catalog()}
            active_template = template_map["steady-state"]
            active_run: ScenarioRun | None = None
            if simulation.active_run_id and simulation.active_scenario_slug:
                active_run = await session.get(ScenarioRun, simulation.active_run_id)
                stored_template = await session.get(ScenarioTemplate, simulation.active_scenario_slug)
                if active_run and stored_template:
                    active_template = {
                        "slug": stored_template.slug,
                        "duration_seconds": stored_template.duration_seconds,
                        "timeline": stored_template.timeline,
                        "traffic_profile": stored_template.traffic_profile,
                    }

            telemetry = TelemetryService(session)
            incident_service = IncidentService(session)
            control_plane = ControlPlaneService(session, incident_service)

            metrics = []
            actions: list[ControlAction] = []
            now = datetime.now(timezone.utc)
            for node in nodes:
                metric = build_metric(
                    node,
                    active_template,
                    tick=simulation.clock_tick,
                    recorded_at=now,
                    global_noise=simulation.global_noise,
                )
                node.status = metric.node_status
                node.health_score = metric.health_score
                node.last_metric_at = now
                node.current_scale = max(node.current_scale, policy.min_scale)
                metrics.append(metric)
                actions.extend(
                    await control_plane.evaluate(
                        node=node,
                        metric=metric,
                        policy=policy,
                        tick=simulation.clock_tick,
                        scenario_run_id=active_run.id if active_run else None,
                    )
                )

            await telemetry.persist_generated(metrics)

            simulation.clock_tick += 1
            if simulation.clock_tick % 20 == 0:
                await telemetry.prune_older_than(simulation.retention_hours)

            if active_run:
                active_run.elapsed_ticks = simulation.clock_tick - active_run.start_tick
                active_run.comparison = await self._comparison_payload(metrics, actions)
                if active_run.elapsed_ticks * simulation.tick_interval_seconds >= active_template["duration_seconds"]:
                    active_run.status = ScenarioRunStatus.COMPLETED
                    active_run.completed_at = now
                    simulation.active_run_id = None
                    simulation.active_scenario_slug = None
                    session.add(
                        ControlAction(
                            scenario_run_id=active_run.id,
                            action_type=ActionType.FAILOVER,
                            outcome=ActionOutcome.SIMULATED,
                            reason="Scenario replay completed and network returned to baseline control posture",
                            previous_capacity=0,
                            new_capacity=0,
                            details={"completed": True},
                        )
                    )

            await session.flush()
            overview = await DashboardService(session).compute_overview()
            payload = overview.model_dump(mode="json")
            await self.cache.set_json(OVERVIEW_CACHE_KEY, payload)
            await self.bus.publish("ranpulse.metrics.live", payload)
            await session.commit()

    async def _comparison_payload(self, metrics, actions) -> dict:
        if not metrics:
            return {}
        return {
            "avg_latency_ms": round(sum(metric.latency_ms for metric in metrics) / len(metrics), 2),
            "avg_health_score": round(sum(metric.health_score for metric in metrics) / len(metrics), 2),
            "throughput_gbps": round(sum(metric.throughput_mbps for metric in metrics) / 1000, 2),
            "control_actions": len(actions),
            "open_pressure_nodes": [metric.node_id for metric in metrics if metric.congestion_score > 75][:5],
        }
