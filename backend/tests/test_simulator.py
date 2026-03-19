from __future__ import annotations

from app.models.enums import NodeEnvironment, NodePriority, NodeStatus
from app.models.node import Node
from app.simulator.catalog import scenario_catalog
from app.simulator.engine import build_metric


def test_simulator_is_deterministic():
    node = Node(
        id="node-1",
        name="ran-eun1-cu-1",
        region="eu-north",
        environment=NodeEnvironment.PRODUCTION,
        status=NodeStatus.HEALTHY,
        capacity=8000,
        priority=NodePriority.CRITICAL,
        vendor="Nokia",
        site_code="STO-CU-01",
        base_load=0.65,
        region_weight=1.1,
        current_scale=1,
        health_score=98,
        labels={"cluster": "stockholm"},
    )
    scenario = next(item for item in scenario_catalog() if item["slug"] == "metro-evening-peak")
    first = build_metric(node, scenario, tick=42)
    second = build_metric(node, scenario, tick=42)

    assert first.throughput_mbps == second.throughput_mbps
    assert first.latency_ms == second.latency_ms
    assert first.phase_label == second.phase_label
