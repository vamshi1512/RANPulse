from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.base_mixins import TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import ScenarioRunStatus


class ScenarioTemplate(TimestampMixin, Base):
    __tablename__ = "scenario_templates"

    slug: Mapped[str] = mapped_column(String(80), primary_key=True)
    name: Mapped[str] = mapped_column(String(160))
    description: Mapped[str] = mapped_column(Text)
    region_scope: Mapped[str] = mapped_column(String(80), default="global")
    duration_seconds: Mapped[int] = mapped_column(Integer, default=180)
    deterministic_seed: Mapped[int] = mapped_column(Integer, default=1)
    tags: Mapped[list] = mapped_column(JSON, default=list)
    timeline: Mapped[list] = mapped_column(JSON, default=list)
    traffic_profile: Mapped[dict] = mapped_column(JSON, default=dict)


class ScenarioRun(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "scenario_runs"

    scenario_slug: Mapped[str] = mapped_column(ForeignKey("scenario_templates.slug"), index=True)
    status: Mapped[ScenarioRunStatus] = mapped_column(Enum(ScenarioRunStatus), default=ScenarioRunStatus.RUNNING)
    requested_by_id: Mapped[str | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    start_tick: Mapped[int] = mapped_column(Integer, default=0)
    elapsed_ticks: Mapped[int] = mapped_column(Integer, default=0)
    baseline_snapshot: Mapped[dict] = mapped_column(JSON, default=dict)
    comparison: Mapped[dict] = mapped_column(JSON, default=dict)
    notes: Mapped[str] = mapped_column(Text, default="")
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
