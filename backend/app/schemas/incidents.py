from __future__ import annotations

from datetime import datetime

from pydantic import Field

from app.models.enums import IncidentSeverity, IncidentStatus, IncidentType
from app.schemas.auth import UserRead
from app.schemas.common import AppBaseModel, WriteBaseModel


class IncidentNoteCreateRequest(WriteBaseModel):
    content: str = Field(min_length=2, max_length=2000)


class IncidentNoteRead(AppBaseModel):
    id: str
    content: str
    created_at: datetime
    author: UserRead


class IncidentRead(AppBaseModel):
    id: str
    node_id: str | None
    node_name: str | None = None
    region: str
    severity: IncidentSeverity
    status: IncidentStatus
    incident_type: IncidentType
    title: str
    summary: str
    metric_name: str
    current_value: float | None
    threshold_value: float | None
    last_seen_at: datetime
    acknowledged_at: datetime | None
    resolved_at: datetime | None
    acknowledged_by: UserRead | None = None
    notes: list[IncidentNoteRead] = Field(default_factory=list)


class IncidentAcknowledgeRequest(WriteBaseModel):
    note: str | None = Field(default=None, max_length=2000)
