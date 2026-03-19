from __future__ import annotations

from datetime import datetime

from app.schemas.common import AppBaseModel, JSONObject


class AuditEntryRead(AppBaseModel):
    id: str
    actor_id: str | None
    actor_email: str
    action: str
    target_type: str
    target_id: str
    summary: str
    details: JSONObject
    created_at: datetime
