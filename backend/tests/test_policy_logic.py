from __future__ import annotations

from datetime import datetime, timezone

from app.models.enums import NodeEnvironment, NodePriority, NodeStatus
from app.models.node import Node
from app.models.policy import PolicyConfig
from app.services.control_plane import ControlPlaneService
from app.services.incidents import IncidentService
from app.simulator.catalog import scenario_catalog
from app.simulator.engine import build_metric


async def test_control_plane_scales_up_when_utilization_high(session_factory):
    async with session_factory() as session:
        node = Node(
            name="policy-node",
            region="eu-north",
            environment=NodeEnvironment.PRODUCTION,
            status=NodeStatus.HEALTHY,
            capacity=1200,
            priority=NodePriority.CRITICAL,
            vendor="Nokia",
            site_code="POL-01",
            base_load=1.1,
            region_weight=1.3,
            current_scale=1,
            health_score=90,
            labels={},
        )
        session.add(node)
        await session.flush()

        policy = PolicyConfig(
            id="policy-test",
            scale_up_utilization_pct=60,
            scale_down_utilization_pct=20,
            latency_threshold_ms=30,
            packet_loss_threshold_pct=1.5,
            congestion_threshold=70,
            unhealthy_health_score=55,
            min_scale=1,
            max_scale=4,
            max_scale_step=1,
            cooldown_ticks=1,
            routing_bias=0.2,
        )
        scenario = next(item for item in scenario_catalog() if item["slug"] == "metro-evening-peak")
        metric = build_metric(node, scenario, tick=65, recorded_at=datetime.now(timezone.utc), global_noise=0.05)
        metric.utilization_pct = 92

        actions = await ControlPlaneService(session, IncidentService(session)).evaluate(
            node=node,
            metric=metric,
            policy=policy,
            tick=65,
            scenario_run_id=None,
        )

        assert actions
        assert any(action.action_type.value == "scale_up" for action in actions)
        assert node.current_scale >= 1
