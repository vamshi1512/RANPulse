from __future__ import annotations

from datetime import datetime

from pydantic import Field

from app.models.enums import ScenarioRunStatus
from app.schemas.common import AppBaseModel, JSONObject, WriteBaseModel


class ScenarioTemplateRead(AppBaseModel):
    slug: str
    name: str
    description: str
    region_scope: str
    duration_seconds: int
    deterministic_seed: int
    tags: list[str]
    timeline: list[JSONObject]
    traffic_profile: JSONObject


class ScenarioRunRead(AppBaseModel):
    id: str
    scenario_slug: str
    status: ScenarioRunStatus
    start_tick: int
    elapsed_ticks: int
    baseline_snapshot: JSONObject
    comparison: JSONObject
    notes: str
    started_at: datetime
    completed_at: datetime | None


class ScenarioLaunchRequest(WriteBaseModel):
    notes: str = Field(default="", max_length=500)
