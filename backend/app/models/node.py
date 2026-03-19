from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Enum, Float, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base_mixins import TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import NodeEnvironment, NodePriority, NodeStatus


class Node(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "nodes"

    name: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    region: Mapped[str] = mapped_column(String(80), index=True)
    environment: Mapped[NodeEnvironment] = mapped_column(Enum(NodeEnvironment), index=True)
    status: Mapped[NodeStatus] = mapped_column(Enum(NodeStatus), index=True, default=NodeStatus.HEALTHY)
    capacity: Mapped[int] = mapped_column(Integer)
    priority: Mapped[NodePriority] = mapped_column(Enum(NodePriority), index=True)
    vendor: Mapped[str] = mapped_column(String(80))
    site_code: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    base_load: Mapped[float] = mapped_column(Float, default=0.55)
    region_weight: Mapped[float] = mapped_column(Float, default=1.0)
    current_scale: Mapped[int] = mapped_column(Integer, default=1)
    health_score: Mapped[float] = mapped_column(Float, default=98.0)
    last_metric_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    labels: Mapped[dict] = mapped_column(JSON, default=dict)

    metrics = relationship("MetricPoint", back_populates="node", order_by="desc(MetricPoint.recorded_at)")
    incidents = relationship("Incident", back_populates="node")
    actions = relationship("ControlAction", back_populates="node")
