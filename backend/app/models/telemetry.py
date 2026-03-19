from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base_mixins import UUIDPrimaryKeyMixin


class MetricPoint(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "metric_points"

    node_id: Mapped[str] = mapped_column(ForeignKey("nodes.id"), index=True)
    scenario_slug: Mapped[str | None] = mapped_column(String(80), nullable=True, index=True)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    throughput_mbps: Mapped[float] = mapped_column(Float)
    latency_ms: Mapped[float] = mapped_column(Float)
    jitter_ms: Mapped[float] = mapped_column(Float)
    packet_loss_pct: Mapped[float] = mapped_column(Float)
    utilization_pct: Mapped[float] = mapped_column(Float)
    congestion_score: Mapped[float] = mapped_column(Float)
    active_sessions: Mapped[int] = mapped_column(Integer)
    scale_status: Mapped[str] = mapped_column(String(40), default="stable")
    health_status: Mapped[str] = mapped_column(String(40), default="healthy")
    health_score: Mapped[float] = mapped_column(Float)
    service_health: Mapped[float] = mapped_column(Float)

    node = relationship("Node", back_populates="metrics")
