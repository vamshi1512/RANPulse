from __future__ import annotations

from datetime import datetime
from typing import Literal

from app.schemas.common import AppBaseModel, JSONObject, TrendPoint
from app.schemas.incidents import IncidentRead


class MetricCardRead(AppBaseModel):
    label: str
    value: str
    helper: str
    tone: Literal["success", "warning", "danger", "info"]
    change: str


class RegionSummaryRead(AppBaseModel):
    region: str
    node_count: int
    health_score: float
    throughput_mbps: float
    avg_utilization_pct: float
    open_incidents: int


class NodeRankingRead(AppBaseModel):
    id: str
    name: str
    region: str
    status: str
    throughput_mbps: float
    latency_ms: float
    congestion_score: float
    health_score: float


class HeatmapCellRead(AppBaseModel):
    region: str
    node_name: str
    utilization_pct: float
    congestion_score: float
    health_score: float


class ControlActionRead(AppBaseModel):
    id: str
    node_id: str | None
    node_name: str | None
    action_type: str
    outcome: str
    reason: str
    previous_capacity: int
    new_capacity: int
    created_at: datetime
    details: JSONObject


class ScenarioBannerRead(AppBaseModel):
    active_run_id: str | None
    scenario_slug: str | None
    phase: str
    progress_pct: float


class DashboardOverviewRead(AppBaseModel):
    generated_at: datetime
    overview_cards: list[MetricCardRead]
    throughput_trend: list[TrendPoint]
    latency_trend: list[TrendPoint]
    incident_trend: list[TrendPoint]
    scaling_trend: list[TrendPoint]
    region_summary: list[RegionSummaryRead]
    node_ranking: list[NodeRankingRead]
    heatmap: list[HeatmapCellRead]
    active_incidents: list[IncidentRead]
    recent_actions: list[ControlActionRead]
    active_scenario: ScenarioBannerRead
