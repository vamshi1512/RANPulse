from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="RANPULSE_", env_file=".env", extra="ignore")

    app_name: str = "RANPulse"
    api_prefix: str = "/api/v1"
    database_url: str = "postgresql+asyncpg://ranpulse:ranpulse@db:5432/ranpulse"
    redis_url: str = "redis://redis:6379/0"
    nats_url: str = "nats://nats:4222"
    jwt_secret: str = Field(default="ranpulse-dev-secret-key-change-me-2026-telecom", min_length=32)
    jwt_algorithm: str = "HS256"
    jwt_expiry_minutes: int = 60 * 12
    metrics_enabled: bool = True
    seed_on_start: bool = True
    demo_mode: bool = True
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:8080"]
    log_level: str = "INFO"
    simulator_tick_seconds: float = 2.0
    websocket_tick_seconds: float = 2.0
    allow_fallback_state: bool = True


@lru_cache
def get_settings() -> Settings:
    return Settings()
