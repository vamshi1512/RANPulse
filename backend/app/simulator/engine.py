from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from app.models.enums import NodeStatus
from app.models.node import Node


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def stable_unit(seed: str) -> float:
    digest = hashlib.sha256(seed.encode("utf-8")).hexdigest()
    return int(digest[:8], 16) / 0xFFFFFFFF


@dataclass(slots=True)
class GeneratedMetric:
    node_id: str
    recorded_at: datetime
    throughput_mbps: float
    latency_ms: float
    jitter_ms: float
    packet_loss_pct: float
    utilization_pct: float
    congestion_score: float
    active_sessions: int
    scale_status: str
    health_status: str
    health_score: float
    service_health: float
    phase_label: str
    node_status: NodeStatus
    scenario_slug: str | None


def phase_for_tick(scenario: dict, elapsed_seconds: int) -> dict:
    duration = max(int(scenario["duration_seconds"]), 1)
    position = elapsed_seconds % duration
    for phase in scenario["timeline"]:
        start = int(phase["start"])
        end = start + int(phase["duration"])
        if start <= position < end:
            return phase
    return scenario["timeline"][-1]


def scenario_progress(scenario: dict, elapsed_seconds: int) -> float:
    duration = max(int(scenario["duration_seconds"]), 1)
    return clamp((elapsed_seconds / duration) * 100, 0, 100)


def build_metric(
    node: Node,
    scenario: dict,
    tick: int,
    recorded_at: datetime | None = None,
    global_noise: float = 0.12,
) -> GeneratedMetric:
    recorded_at = recorded_at or datetime.now(timezone.utc)
    elapsed_seconds = tick * 2
    phase = phase_for_tick(scenario, elapsed_seconds)
    profile = scenario.get("traffic_profile", {})
    region_bias = phase.get("region_bias", {}).get(node.region, 1.0)

    node_noise = stable_unit(f"{scenario['slug']}:{node.name}:{tick}")
    wave = 0.9 + 0.14 * math.sin((tick / 5) + stable_unit(node.site_code) * math.pi)
    micro = 0.96 + ((node_noise - 0.5) * global_noise)
    burst_factor = 1.16 if node.name in phase.get("burst_nodes", []) else 1.0
    failure_factor = 0.18 if node.name in phase.get("failure_nodes", []) else 1.0

    capacity_pool = max(node.capacity * node.current_scale, 1)
    traffic_factor = clamp(node.base_load * node.region_weight * wave * micro * phase["load"] * region_bias * burst_factor, 0.06, 1.8)
    throughput = capacity_pool * traffic_factor * failure_factor
    utilization = clamp((throughput / capacity_pool) * 100, 0, 170)

    latency = 7 + (utilization * 0.42) + phase["latency_boost"] + (stable_unit(f"lat:{node.id}:{tick}") * 2.4)
    jitter = 1.1 + (utilization * 0.06) + phase["jitter_boost"] + (stable_unit(f"jit:{node.id}:{tick}") * 1.6)
    packet_loss = max(0.01, max(utilization - 68, 0) * 0.028 + phase["packet_loss_boost"] + (stable_unit(f"loss:{node.id}:{tick}") * 0.12))

    if node.name in phase.get("failure_nodes", []):
        latency += 45
        jitter += 10
        packet_loss += 2.6

    congestion = clamp((utilization * 0.68) + (jitter * 1.4) + (packet_loss * 17) + phase["congestion_boost"], 0, 100)
    health_penalty = latency * 0.44 + jitter * 1.2 + packet_loss * 24 + max(utilization - 84, 0) * 0.48 + phase["health_penalty"]
    health_score = clamp(100 - health_penalty, 0, 100)
    service_health = clamp(health_score - (packet_loss * 2.4), 0, 100)

    if node.name in phase.get("failure_nodes", []):
        node_status = NodeStatus.OFFLINE if health_score < 20 else NodeStatus.UNHEALTHY
    elif health_score < 40:
        node_status = NodeStatus.UNHEALTHY
    elif health_score < 68:
        node_status = NodeStatus.DEGRADED
    else:
        node_status = NodeStatus.HEALTHY

    active_sessions = int(throughput * profile.get("session_density", 2.2))

    return GeneratedMetric(
        node_id=node.id,
        recorded_at=recorded_at,
        throughput_mbps=round(throughput, 2),
        latency_ms=round(latency, 2),
        jitter_ms=round(jitter, 2),
        packet_loss_pct=round(packet_loss, 3),
        utilization_pct=round(utilization, 2),
        congestion_score=round(congestion, 2),
        active_sessions=active_sessions,
        scale_status="stable",
        health_status=node_status.value,
        health_score=round(health_score, 2),
        service_health=round(service_health, 2),
        phase_label=phase["label"],
        node_status=node_status,
        scenario_slug=None if scenario["slug"] == "steady-state" else scenario["slug"],
    )


def historical_timestamps(points: int, spacing_minutes: int = 5) -> list[datetime]:
    end = datetime.now(timezone.utc)
    start = end - timedelta(minutes=spacing_minutes * max(points - 1, 0))
    return [start + timedelta(minutes=spacing_minutes * index) for index in range(points)]
