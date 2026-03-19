from __future__ import annotations

from sqlalchemy import Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.base_mixins import TimestampMixin


class PolicyConfig(TimestampMixin, Base):
    __tablename__ = "policy_configs"

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default="default")
    scale_up_utilization_pct: Mapped[float] = mapped_column(Float, default=78.0)
    scale_down_utilization_pct: Mapped[float] = mapped_column(Float, default=42.0)
    latency_threshold_ms: Mapped[float] = mapped_column(Float, default=36.0)
    packet_loss_threshold_pct: Mapped[float] = mapped_column(Float, default=1.1)
    congestion_threshold: Mapped[float] = mapped_column(Float, default=74.0)
    unhealthy_health_score: Mapped[float] = mapped_column(Float, default=58.0)
    min_scale: Mapped[int] = mapped_column(Integer, default=1)
    max_scale: Mapped[int] = mapped_column(Integer, default=4)
    max_scale_step: Mapped[int] = mapped_column(Integer, default=1)
    cooldown_ticks: Mapped[int] = mapped_column(Integer, default=3)
    routing_bias: Mapped[float] = mapped_column(Float, default=0.18)


class SimulationConfig(TimestampMixin, Base):
    __tablename__ = "simulation_configs"

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default="default")
    tick_interval_seconds: Mapped[float] = mapped_column(Float, default=2.0)
    retention_hours: Mapped[int] = mapped_column(Integer, default=12)
    history_seed_points: Mapped[int] = mapped_column(Integer, default=72)
    global_noise: Mapped[float] = mapped_column(Float, default=0.12)
    clock_tick: Mapped[int] = mapped_column(Integer, default=0)
    active_run_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    active_scenario_slug: Mapped[str | None] = mapped_column(String(80), nullable=True)
