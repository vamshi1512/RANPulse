from __future__ import annotations

from app.models.action import ControlAction
from app.models.enums import (
    ActionOutcome,
    ActionType,
    IncidentSeverity,
    IncidentType,
    NodeStatus,
)
from app.models.node import Node
from app.models.policy import PolicyConfig
from app.services.incidents import IncidentService
from app.simulator.engine import GeneratedMetric, stable_unit


class ControlPlaneService:
    def __init__(self, session, incident_service: IncidentService) -> None:
        self.session = session
        self.incident_service = incident_service

    async def evaluate(
        self,
        *,
        node: Node,
        metric: GeneratedMetric,
        policy: PolicyConfig,
        tick: int,
        scenario_run_id: str | None,
    ) -> list[ControlAction]:
        actions: list[ControlAction] = []
        labels = dict(node.labels or {})
        last_action_tick = int(labels.get("last_action_tick", -10_000))
        cooldown_passed = tick - last_action_tick >= policy.cooldown_ticks

        if metric.utilization_pct >= policy.scale_up_utilization_pct and node.current_scale < policy.max_scale and cooldown_passed:
            failure_bias = 0.2 if metric.health_score < 45 or metric.packet_loss_pct > policy.packet_loss_threshold_pct * 1.75 else 0.05
            should_fail = stable_unit(f"scale-fail:{node.id}:{tick}:{node.current_scale}") < failure_bias
            if should_fail:
                metric.scale_status = "scale_failed"
                action = ControlAction(
                    node_id=node.id,
                    scenario_run_id=scenario_run_id,
                    action_type=ActionType.SCALE_UP,
                    outcome=ActionOutcome.FAILED,
                    reason="Autoscaling command rejected by degraded edge cluster",
                    previous_capacity=node.current_scale,
                    new_capacity=node.current_scale,
                    details={"tick": tick, "health_score": metric.health_score},
                )
                self.session.add(action)
                actions.append(action)
                await self.incident_service.raise_or_refresh(
                    node=node,
                    region=node.region,
                    incident_type=IncidentType.SCALE_FAILURE,
                    severity=IncidentSeverity.CRITICAL,
                    title=f"Scale-out failed on {node.name}",
                    summary="Capacity expansion was attempted but the simulated cluster rejected the action under degraded conditions.",
                    metric_name="scale_action",
                    current_value=float(node.current_scale),
                    threshold_value=float(policy.max_scale),
                    seen_at=metric.recorded_at,
                )
            else:
                new_scale = min(policy.max_scale, node.current_scale + policy.max_scale_step)
                metric.scale_status = "scaling_up"
                action = ControlAction(
                    node_id=node.id,
                    scenario_run_id=scenario_run_id,
                    action_type=ActionType.SCALE_UP,
                    outcome=ActionOutcome.SUCCESS,
                    reason="Utilization crossed scale-up threshold",
                    previous_capacity=node.current_scale,
                    new_capacity=new_scale,
                    details={"tick": tick, "utilization_pct": metric.utilization_pct},
                )
                node.current_scale = new_scale
                labels["last_action_tick"] = tick
                node.labels = labels
                self.session.add(action)
                actions.append(action)
        elif (
            metric.utilization_pct <= policy.scale_down_utilization_pct
            and node.current_scale > policy.min_scale
            and cooldown_passed
            and metric.node_status == NodeStatus.HEALTHY
        ):
            new_scale = max(policy.min_scale, node.current_scale - policy.max_scale_step)
            metric.scale_status = "scaling_down"
            action = ControlAction(
                node_id=node.id,
                scenario_run_id=scenario_run_id,
                action_type=ActionType.SCALE_DOWN,
                outcome=ActionOutcome.SUCCESS,
                reason="Sustained underutilization triggered scale-in",
                previous_capacity=node.current_scale,
                new_capacity=new_scale,
                details={"tick": tick, "utilization_pct": metric.utilization_pct},
            )
            node.current_scale = new_scale
            labels["last_action_tick"] = tick
            node.labels = labels
            self.session.add(action)
            actions.append(action)
        elif metric.congestion_score >= policy.congestion_threshold + 10 and cooldown_passed and metric.node_status != NodeStatus.OFFLINE:
            metric.scale_status = "rebalancing"
            action = ControlAction(
                node_id=node.id,
                scenario_run_id=scenario_run_id,
                action_type=ActionType.REBALANCE,
                outcome=ActionOutcome.SIMULATED,
                reason="Congestion policy shifted traffic toward neighboring pool",
                previous_capacity=node.current_scale,
                new_capacity=node.current_scale,
                details={"tick": tick, "congestion_score": metric.congestion_score},
            )
            labels["last_action_tick"] = tick
            node.labels = labels
            self.session.add(action)
            actions.append(action)

        node.status = metric.node_status
        node.health_score = metric.health_score
        node.last_metric_at = metric.recorded_at

        await self._sync_metric_incidents(node=node, metric=metric, policy=policy)
        await self.session.flush()
        return actions

    async def _sync_metric_incidents(self, *, node: Node, metric: GeneratedMetric, policy: PolicyConfig) -> None:
        if metric.congestion_score >= policy.congestion_threshold:
            await self.incident_service.raise_or_refresh(
                node=node,
                region=node.region,
                incident_type=IncidentType.CONGESTION,
                severity=IncidentSeverity.CRITICAL if metric.congestion_score > 90 else IncidentSeverity.HIGH,
                title=f"Congestion detected on {node.name}",
                summary="Congestion score breached the control-plane policy threshold and triggered operator attention.",
                metric_name="congestion_score",
                current_value=metric.congestion_score,
                threshold_value=policy.congestion_threshold,
                seen_at=metric.recorded_at,
            )
        else:
            await self.incident_service.resolve_open(node.id, node.region, IncidentType.CONGESTION)

        if metric.latency_ms >= policy.latency_threshold_ms:
            await self.incident_service.raise_or_refresh(
                node=node,
                region=node.region,
                incident_type=IncidentType.LATENCY_THRESHOLD,
                severity=IncidentSeverity.HIGH if metric.latency_ms < policy.latency_threshold_ms * 1.5 else IncidentSeverity.CRITICAL,
                title=f"Latency threshold breach on {node.name}",
                summary="End-to-end latency exceeded the configured limit for this RAN workload profile.",
                metric_name="latency_ms",
                current_value=metric.latency_ms,
                threshold_value=policy.latency_threshold_ms,
                seen_at=metric.recorded_at,
            )
        else:
            await self.incident_service.resolve_open(node.id, node.region, IncidentType.LATENCY_THRESHOLD)

        if metric.packet_loss_pct >= policy.packet_loss_threshold_pct:
            await self.incident_service.raise_or_refresh(
                node=node,
                region=node.region,
                incident_type=IncidentType.PACKET_LOSS_SPIKE,
                severity=IncidentSeverity.CRITICAL if metric.packet_loss_pct > policy.packet_loss_threshold_pct * 2 else IncidentSeverity.HIGH,
                title=f"Packet loss spike on {node.name}",
                summary="Packet loss exceeded policy and may impact user-plane traffic or signaling completion rates.",
                metric_name="packet_loss_pct",
                current_value=metric.packet_loss_pct,
                threshold_value=policy.packet_loss_threshold_pct,
                seen_at=metric.recorded_at,
            )
        else:
            await self.incident_service.resolve_open(node.id, node.region, IncidentType.PACKET_LOSS_SPIKE)

        if metric.health_score <= policy.unhealthy_health_score or metric.node_status in {NodeStatus.UNHEALTHY, NodeStatus.OFFLINE}:
            await self.incident_service.raise_or_refresh(
                node=node,
                region=node.region,
                incident_type=IncidentType.UNHEALTHY_NODE,
                severity=IncidentSeverity.CRITICAL if metric.node_status == NodeStatus.OFFLINE else IncidentSeverity.HIGH,
                title=f"Node health degraded for {node.name}",
                summary="Composite health score crossed the unhealthy threshold and the node requires operator attention.",
                metric_name="health_score",
                current_value=metric.health_score,
                threshold_value=policy.unhealthy_health_score,
                seen_at=metric.recorded_at,
            )
        else:
            await self.incident_service.resolve_open(node.id, node.region, IncidentType.UNHEALTHY_NODE)
