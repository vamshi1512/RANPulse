from __future__ import annotations

from sqlalchemy import Enum, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base_mixins import TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import ActionOutcome, ActionType


class ControlAction(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "control_actions"

    node_id: Mapped[str | None] = mapped_column(ForeignKey("nodes.id"), nullable=True, index=True)
    scenario_run_id: Mapped[str | None] = mapped_column(ForeignKey("scenario_runs.id"), nullable=True, index=True)
    action_type: Mapped[ActionType] = mapped_column(Enum(ActionType), index=True)
    outcome: Mapped[ActionOutcome] = mapped_column(Enum(ActionOutcome), default=ActionOutcome.SUCCESS)
    reason: Mapped[str] = mapped_column(Text)
    previous_capacity: Mapped[int] = mapped_column(Integer, default=0)
    new_capacity: Mapped[int] = mapped_column(Integer, default=0)
    details: Mapped[dict] = mapped_column(JSON, default=dict)

    node = relationship("Node", back_populates="actions")
