from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

from app.models.enums import NodeEnvironment, NodePriority, NodeStatus
from app.schemas.common import AppBaseModel


class MetricSnapshotRead(AppBaseModel):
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


class NodeRead(AppBaseModel):
    id: str
    name: str
    region: str
    environment: NodeEnvironment
    status: NodeStatus
    capacity: int
    priority: NodePriority
    vendor: str
    site_code: str
    current_scale: int
    health_score: float
    labels: dict[str, str]
    latest_metric: MetricSnapshotRead | None = None
    open_incidents: int = 0


class NodeActionRead(AppBaseModel):
    id: str
    action_type: str
    outcome: str
    reason: str
    previous_capacity: int
    new_capacity: int
    created_at: datetime


class NodeIncidentSummaryRead(AppBaseModel):
    id: str
    title: str
    severity: str
    status: str
    last_seen_at: datetime


class NodeDetailRead(NodeRead):
    recent_actions: list[NodeActionRead]
    recent_incidents: list[NodeIncidentSummaryRead]
    metric_history: list[MetricSnapshotRead]


class NodeFilterParams(BaseModel):
    q: str | None = None
    region: str | None = None
    status: NodeStatus | None = None
