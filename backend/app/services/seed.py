from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.models.action import ControlAction
from app.models.enums import (
    ActionOutcome,
    ActionType,
    IncidentSeverity,
    IncidentStatus,
    IncidentType,
    NodeEnvironment,
    NodePriority,
    NodeStatus,
    ScenarioRunStatus,
    UserRole,
)
from app.models.incident import IncidentNote
from app.models.node import Node
from app.models.policy import PolicyConfig, SimulationConfig
from app.models.scenario import ScenarioRun, ScenarioTemplate
from app.models.user import User
from app.services.incidents import IncidentService
from app.services.telemetry import TelemetryService
from app.simulator.catalog import scenario_catalog
from app.simulator.engine import build_metric, historical_timestamps


def seed_nodes() -> list[dict]:
    return [
        {"name": "ran-eun1-cu-1", "region": "eu-north", "environment": NodeEnvironment.PRODUCTION, "status": NodeStatus.HEALTHY, "capacity": 8200, "priority": NodePriority.CRITICAL, "vendor": "Nokia", "site_code": "STO-CU-01", "base_load": 0.66, "region_weight": 1.1, "labels": {"cluster": "stockholm-metro", "domain": "cu-cp"}},
        {"name": "ran-eun1-du-1", "region": "eu-north", "environment": NodeEnvironment.PRODUCTION, "status": NodeStatus.HEALTHY, "capacity": 7600, "priority": NodePriority.CRITICAL, "vendor": "Ericsson", "site_code": "STO-DU-01", "base_load": 0.71, "region_weight": 1.18, "labels": {"cluster": "stockholm-metro", "domain": "du-up"}},
        {"name": "ran-eun1-ric-1", "region": "eu-north", "environment": NodeEnvironment.PRODUCTION, "status": NodeStatus.HEALTHY, "capacity": 5400, "priority": NodePriority.HIGH, "vendor": "Mavenir", "site_code": "STO-RIC-01", "base_load": 0.49, "region_weight": 1.03, "labels": {"cluster": "stockholm-metro", "domain": "ric"}},
        {"name": "ran-eun1-fh-1", "region": "eu-north", "environment": NodeEnvironment.PRODUCTION, "status": NodeStatus.HEALTHY, "capacity": 6100, "priority": NodePriority.HIGH, "vendor": "Ciena", "site_code": "STO-FH-01", "base_load": 0.53, "region_weight": 1.09, "labels": {"cluster": "stockholm-metro", "domain": "fronthaul"}},
        {"name": "ran-euc1-cu-1", "region": "eu-central", "environment": NodeEnvironment.PRODUCTION, "status": NodeStatus.HEALTHY, "capacity": 7900, "priority": NodePriority.CRITICAL, "vendor": "Nokia", "site_code": "FRA-CU-01", "base_load": 0.64, "region_weight": 1.06, "labels": {"cluster": "frankfurt-core", "domain": "cu-cp"}},
        {"name": "ran-euc1-du-1", "region": "eu-central", "environment": NodeEnvironment.PRODUCTION, "status": NodeStatus.HEALTHY, "capacity": 7100, "priority": NodePriority.HIGH, "vendor": "Samsung", "site_code": "FRA-DU-01", "base_load": 0.59, "region_weight": 1.02, "labels": {"cluster": "frankfurt-core", "domain": "du-up"}},
        {"name": "ran-euc1-ric-1", "region": "eu-central", "environment": NodeEnvironment.PRODUCTION, "status": NodeStatus.HEALTHY, "capacity": 5100, "priority": NodePriority.HIGH, "vendor": "Juniper", "site_code": "FRA-RIC-01", "base_load": 0.48, "region_weight": 1.01, "labels": {"cluster": "frankfurt-core", "domain": "ric"}},
        {"name": "ran-euc1-edge-1", "region": "eu-central", "environment": NodeEnvironment.STAGING, "status": NodeStatus.HEALTHY, "capacity": 4600, "priority": NodePriority.STANDARD, "vendor": "Wind River", "site_code": "FRA-EDGE-01", "base_load": 0.42, "region_weight": 0.96, "labels": {"cluster": "frankfurt-edge", "domain": "edge-apps"}},
        {"name": "ran-use1-cu-1", "region": "us-east", "environment": NodeEnvironment.PRODUCTION, "status": NodeStatus.HEALTHY, "capacity": 8400, "priority": NodePriority.CRITICAL, "vendor": "Ericsson", "site_code": "IAD-CU-01", "base_load": 0.62, "region_weight": 1.05, "labels": {"cluster": "ashburn-core", "domain": "cu-cp"}},
        {"name": "ran-use1-du-1", "region": "us-east", "environment": NodeEnvironment.PRODUCTION, "status": NodeStatus.HEALTHY, "capacity": 7300, "priority": NodePriority.HIGH, "vendor": "Nokia", "site_code": "IAD-DU-01", "base_load": 0.58, "region_weight": 1.01, "labels": {"cluster": "ashburn-core", "domain": "du-up"}},
        {"name": "ran-use1-ric-1", "region": "us-east", "environment": NodeEnvironment.PRODUCTION, "status": NodeStatus.HEALTHY, "capacity": 5200, "priority": NodePriority.HIGH, "vendor": "Juniper", "site_code": "IAD-RIC-01", "base_load": 0.47, "region_weight": 0.99, "labels": {"cluster": "ashburn-core", "domain": "ric"}},
        {"name": "ran-use1-edge-1", "region": "us-east", "environment": NodeEnvironment.STAGING, "status": NodeStatus.HEALTHY, "capacity": 4800, "priority": NodePriority.STANDARD, "vendor": "Wind River", "site_code": "IAD-EDGE-01", "base_load": 0.4, "region_weight": 0.95, "labels": {"cluster": "ashburn-edge", "domain": "edge-apps"}},
        {"name": "ran-apse1-cu-1", "region": "ap-southeast", "environment": NodeEnvironment.PRODUCTION, "status": NodeStatus.HEALTHY, "capacity": 7800, "priority": NodePriority.CRITICAL, "vendor": "Samsung", "site_code": "SIN-CU-01", "base_load": 0.6, "region_weight": 1.08, "labels": {"cluster": "singapore-core", "domain": "cu-cp"}},
        {"name": "ran-apse1-du-1", "region": "ap-southeast", "environment": NodeEnvironment.PRODUCTION, "status": NodeStatus.HEALTHY, "capacity": 7000, "priority": NodePriority.HIGH, "vendor": "Ericsson", "site_code": "SIN-DU-01", "base_load": 0.55, "region_weight": 1.03, "labels": {"cluster": "singapore-core", "domain": "du-up"}},
        {"name": "ran-apse1-ric-1", "region": "ap-southeast", "environment": NodeEnvironment.LAB, "status": NodeStatus.HEALTHY, "capacity": 4300, "priority": NodePriority.STANDARD, "vendor": "Mavenir", "site_code": "SIN-RIC-01", "base_load": 0.45, "region_weight": 0.94, "labels": {"cluster": "singapore-lab", "domain": "ric"}},
        {"name": "ran-apse1-fh-1", "region": "ap-southeast", "environment": NodeEnvironment.PRODUCTION, "status": NodeStatus.HEALTHY, "capacity": 5900, "priority": NodePriority.HIGH, "vendor": "Ciena", "site_code": "SIN-FH-01", "base_load": 0.51, "region_weight": 1.01, "labels": {"cluster": "singapore-core", "domain": "fronthaul"}},
    ]


def seeded_scenario(node: Node, point_index: int, points: int, templates: dict[str, dict]) -> dict:
    progress = point_index / max(points - 1, 1)
    scenario = templates["steady-state"]
    if node.region == "eu-north" and 0.18 <= progress < 0.42:
        scenario = templates["metro-evening-peak"]
    elif node.region == "eu-central" and 0.28 <= progress < 0.5:
        scenario = templates["metro-evening-peak"]
    elif node.region == "us-east" and 0.58 <= progress < 0.82:
        scenario = templates["fiber-cut-failover"]
    elif node.region == "ap-southeast" and 0.68 <= progress < 0.92:
        scenario = templates["massive-iot-storm"]
    return scenario


def seeded_noise(point_index: int, points: int) -> float:
    progress = point_index / max(points - 1, 1)
    if progress < 0.2:
        return 0.05
    if progress < 0.6:
        return 0.08
    return 0.11


class SeedService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def seed(self) -> None:
        if not await self.session.scalar(select(User.id).limit(1)):
            self.session.add_all(
                [
                    User(email="admin@ranpulse.dev", full_name="Nadia Hart", password_hash=hash_password("Admin123!"), role=UserRole.ADMIN),
                    User(email="operator@ranpulse.dev", full_name="Omar Lind", password_hash=hash_password("Operator123!"), role=UserRole.OPERATOR),
                    User(email="observer@ranpulse.dev", full_name="Iris Chen", password_hash=hash_password("Observer123!"), role=UserRole.OBSERVER),
                ]
            )

        if not await self.session.get(PolicyConfig, "default"):
            self.session.add(PolicyConfig(id="default"))
        if not await self.session.get(SimulationConfig, "default"):
            self.session.add(SimulationConfig(id="default"))
        await self.session.flush()

        existing_nodes = await self.session.execute(select(Node.id))
        if not existing_nodes.first():
            for payload in seed_nodes():
                self.session.add(Node(**payload))

        existing_scenarios = await self.session.execute(select(ScenarioTemplate.slug))
        if not existing_scenarios.first():
            for scenario in scenario_catalog():
                self.session.add(ScenarioTemplate(**scenario))

        await self.session.flush()

        telemetry = TelemetryService(self.session)
        has_seeded_actions = bool(await self.session.scalar(select(ControlAction.id).limit(1)))
        has_scenario_runs = bool(await self.session.scalar(select(ScenarioRun.id).limit(1)))

        nodes = list((await self.session.execute(select(Node).order_by(Node.region, Node.name))).scalars().all())
        templates = {scenario["slug"]: scenario for scenario in scenario_catalog()}
        simulation = await self.session.get(SimulationConfig, "default")
        points = simulation.history_seed_points if simulation else 72
        timestamps = historical_timestamps(points)
        users = {
            user.email: user
            for user in list((await self.session.execute(select(User))).scalars().all())
        }

        if not has_seeded_actions:
            generated = []
            for index, timestamp in enumerate(timestamps):
                for node in nodes:
                    scenario = seeded_scenario(node, index, points, templates)
                    metric = build_metric(
                        node,
                        scenario,
                        tick=index + 12,
                        recorded_at=timestamp,
                        global_noise=seeded_noise(index, points),
                    )
                    node.status = metric.node_status
                    node.health_score = metric.health_score
                    node.last_metric_at = timestamp
                    generated.append(metric)
            await telemetry.persist_generated(generated)

            incident_service = IncidentService(self.session)
            problem_nodes = {node.name: node for node in nodes}
            now = datetime.now(timezone.utc)
            congestion_incident = await incident_service.raise_or_refresh(
                node=problem_nodes["ran-eun1-du-1"],
                region="eu-north",
                incident_type=IncidentType.CONGESTION,
                severity=IncidentSeverity.CRITICAL,
                title="Congestion detected on ran-eun1-du-1",
                summary="Metro edge capacity is saturated after a seeded stadium-adjacent traffic burst and backhaul contention.",
                metric_name="congestion_score",
                current_value=88.4,
                threshold_value=74.0,
                seen_at=now,
            )
            packet_loss_incident = await incident_service.raise_or_refresh(
                node=problem_nodes["ran-use1-du-1"],
                region="us-east",
                incident_type=IncidentType.PACKET_LOSS_SPIKE,
                severity=IncidentSeverity.HIGH,
                title="Packet loss spike on ran-use1-du-1",
                summary="Regional failover is still shedding packets after the seeded fiber cut and protection reroute.",
                metric_name="packet_loss_pct",
                current_value=2.4,
                threshold_value=1.1,
                seen_at=now - timedelta(minutes=8),
            )
            await incident_service.raise_or_refresh(
                node=problem_nodes["ran-euc1-edge-1"],
                region="eu-central",
                incident_type=IncidentType.LATENCY_THRESHOLD,
                severity=IncidentSeverity.WARNING,
                title="Latency threshold crossed on ran-euc1-edge-1",
                summary="The staging edge profile is absorbing spillover traffic from the Frankfurt core replay window.",
                metric_name="latency_ms",
                current_value=41.6,
                threshold_value=36.0,
                seen_at=now - timedelta(minutes=4),
            )

            operator = users.get("operator@ranpulse.dev")
            if operator:
                packet_loss_incident.status = IncidentStatus.ACKNOWLEDGED
                packet_loss_incident.acknowledged_by_id = operator.id
                packet_loss_incident.acknowledged_at = now - timedelta(minutes=6)
                self.session.add(
                    IncidentNote(
                        incident_id=packet_loss_incident.id,
                        author_id=operator.id,
                        content="Traffic is stabilized on the secondary path. Monitoring packet loss before clearing the event.",
                    )
                )
                self.session.add(
                    IncidentNote(
                        incident_id=congestion_incident.id,
                        author_id=operator.id,
                        content="Autoscale request executed. Watching metro scheduler latency and bearer admission pressure.",
                    )
                )

            self.session.add_all(
                [
                    ControlAction(
                        node_id=problem_nodes["ran-eun1-cu-1"].id,
                        action_type=ActionType.SCALE_UP,
                        outcome=ActionOutcome.SUCCESS,
                        reason="Peak-hour scale-out preserved metro throughput headroom across the Stockholm pool",
                        previous_capacity=1,
                        new_capacity=2,
                        details={"trigger": "utilization", "source": "seed", "tick": 70},
                    ),
                    ControlAction(
                        node_id=problem_nodes["ran-use1-cu-1"].id,
                        action_type=ActionType.REBALANCE,
                        outcome=ActionOutcome.SIMULATED,
                        reason="Failover redistributed sessions away from the impaired Ashburn transport segment",
                        previous_capacity=1,
                        new_capacity=1,
                        details={"trigger": "packet_loss", "source": "seed", "tick": 74},
                    ),
                    ControlAction(
                        node_id=problem_nodes["ran-apse1-cu-1"].id,
                        action_type=ActionType.SCALE_UP,
                        outcome=ActionOutcome.SUCCESS,
                        reason="IoT attach surge required temporary CU capacity expansion in the Singapore cluster",
                        previous_capacity=2,
                        new_capacity=3,
                        details={"trigger": "session_density", "source": "seed", "tick": 67},
                    ),
                ]
            )
            await self.session.flush()

        if not has_scenario_runs:
            self.session.add_all(
                [
                    ScenarioRun(
                        scenario_slug="metro-evening-peak",
                        requested_by_id=users["admin@ranpulse.dev"].id if users.get("admin@ranpulse.dev") else None,
                        status=ScenarioRunStatus.COMPLETED,
                        start_tick=max(points - 32, 0),
                        elapsed_ticks=24,
                        baseline_snapshot={"region": "eu-north", "health_score": 93.4, "throughput_gbps": 14.6},
                        comparison={
                            "avg_latency_ms": 31.8,
                            "avg_health_score": 85.7,
                            "throughput_gbps": 17.9,
                            "control_actions": 4,
                            "incident_delta": 2,
                        },
                        notes="Historical metro replay used for demo baseline comparison.",
                        started_at=datetime.now(timezone.utc) - timedelta(hours=3, minutes=20),
                        completed_at=datetime.now(timezone.utc) - timedelta(hours=3, minutes=5),
                    ),
                    ScenarioRun(
                        scenario_slug="fiber-cut-failover",
                        requested_by_id=users["operator@ranpulse.dev"].id if users.get("operator@ranpulse.dev") else None,
                        status=ScenarioRunStatus.COMPLETED,
                        start_tick=max(points - 18, 0),
                        elapsed_ticks=28,
                        baseline_snapshot={"region": "us-east", "health_score": 91.1, "throughput_gbps": 15.4},
                        comparison={
                            "avg_latency_ms": 43.2,
                            "avg_health_score": 76.4,
                            "throughput_gbps": 13.8,
                            "control_actions": 5,
                            "incident_delta": 3,
                        },
                        notes="Seeded failover drill for policy tuning review.",
                        started_at=datetime.now(timezone.utc) - timedelta(hours=1, minutes=45),
                        completed_at=datetime.now(timezone.utc) - timedelta(hours=1, minutes=20),
                    ),
                ]
            )
            await self.session.flush()
