from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import select

from app.models.enums import IncidentType, NodeEnvironment, NodePriority, NodeStatus
from app.models.incident import Incident
from app.models.node import Node
from app.models.policy import PolicyConfig
from app.services.control_plane import ControlPlaneService
from app.services.incidents import IncidentService
from app.simulator.catalog import scenario_catalog
from app.simulator.engine import build_metric


async def test_control_plane_creates_packet_loss_incident(session_factory):
    async with session_factory() as session:
        node = Node(
            name="alert-node",
            region="us-east",
            environment=NodeEnvironment.PRODUCTION,
            status=NodeStatus.HEALTHY,
            capacity=6000,
            priority=NodePriority.HIGH,
            vendor="Ericsson",
            site_code="ALT-01",
            base_load=0.9,
            region_weight=1.2,
            current_scale=1,
            health_score=88,
            labels={},
        )
        session.add(node)
        await session.flush()

        policy = PolicyConfig(
            id="alert-policy",
            scale_up_utilization_pct=90,
            scale_down_utilization_pct=10,
            latency_threshold_ms=80,
            packet_loss_threshold_pct=0.5,
            congestion_threshold=95,
            unhealthy_health_score=30,
            min_scale=1,
            max_scale=4,
            max_scale_step=1,
            cooldown_ticks=5,
            routing_bias=0.1,
        )
        scenario = next(item for item in scenario_catalog() if item["slug"] == "fiber-cut-failover")
        metric = build_metric(node, scenario, tick=90, recorded_at=datetime.now(timezone.utc), global_noise=0.05)
        metric.packet_loss_pct = 2.8

        await ControlPlaneService(session, IncidentService(session)).evaluate(
            node=node,
            metric=metric,
            policy=policy,
            tick=90,
            scenario_run_id=None,
        )

        incidents = list((await session.execute(select(Incident))).scalars().all())
        assert incidents
        assert any(incident.incident_type == IncidentType.PACKET_LOSS_SPIKE for incident in incidents)
