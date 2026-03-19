from __future__ import annotations

from pydantic import Field, model_validator

from app.schemas.common import AppBaseModel, WriteBaseModel


class PolicyRead(AppBaseModel):
    scale_up_utilization_pct: float
    scale_down_utilization_pct: float
    latency_threshold_ms: float
    packet_loss_threshold_pct: float
    congestion_threshold: float
    unhealthy_health_score: float
    min_scale: int
    max_scale: int
    max_scale_step: int
    cooldown_ticks: int
    routing_bias: float


class PolicyUpdateRequest(WriteBaseModel):
    scale_up_utilization_pct: float = Field(ge=40, le=98)
    scale_down_utilization_pct: float = Field(ge=5, le=75)
    latency_threshold_ms: float = Field(ge=5, le=200)
    packet_loss_threshold_pct: float = Field(ge=0, le=10)
    congestion_threshold: float = Field(ge=10, le=100)
    unhealthy_health_score: float = Field(ge=0, le=100)
    min_scale: int = Field(ge=1, le=4)
    max_scale: int = Field(ge=1, le=8)
    max_scale_step: int = Field(ge=1, le=4)
    cooldown_ticks: int = Field(ge=1, le=30)
    routing_bias: float = Field(ge=0, le=1)

    @model_validator(mode="after")
    def validate_thresholds(self) -> "PolicyUpdateRequest":
        if self.min_scale > self.max_scale:
            raise ValueError("min_scale cannot exceed max_scale")
        if self.scale_down_utilization_pct >= self.scale_up_utilization_pct:
            raise ValueError("scale_down_utilization_pct must remain below scale_up_utilization_pct")
        if self.max_scale_step > self.max_scale:
            raise ValueError("max_scale_step cannot exceed max_scale")
        return self


class SimulationConfigRead(AppBaseModel):
    tick_interval_seconds: float
    retention_hours: int
    history_seed_points: int
    global_noise: float
    clock_tick: int
    active_run_id: str | None
    active_scenario_slug: str | None


class SimulationConfigUpdateRequest(WriteBaseModel):
    tick_interval_seconds: float = Field(ge=0.5, le=10)
    retention_hours: int = Field(ge=1, le=168)
    history_seed_points: int = Field(ge=24, le=240)
    global_noise: float = Field(ge=0, le=1)

    @model_validator(mode="after")
    def validate_history_window(self) -> "SimulationConfigUpdateRequest":
        max_reasonable_points = int((self.retention_hours * 60) / 5)
        if self.history_seed_points > max_reasonable_points:
            raise ValueError("history_seed_points exceeds the configured retention window")
        return self
