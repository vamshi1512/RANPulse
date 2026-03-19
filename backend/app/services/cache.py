from __future__ import annotations

import json
import logging
from typing import Any

from redis.asyncio import Redis

from app.core.config import get_settings


logger = logging.getLogger(__name__)
_redis_client: Redis | None = None
_redis_attempted = False
_memory_state: dict[str, str] = {}


async def get_redis() -> Redis | None:
    global _redis_client, _redis_attempted
    if _redis_attempted:
        return _redis_client

    _redis_attempted = True
    settings = get_settings()
    try:
        client = Redis.from_url(settings.redis_url, decode_responses=True)
        await client.ping()
        _redis_client = client
    except Exception as exc:  # noqa: BLE001
        if settings.allow_fallback_state:
            logger.warning("redis_unavailable_falling_back_to_memory", extra={"error": str(exc)})
            _redis_client = None
        else:
            raise
    return _redis_client


class StateCache:
    async def set_json(self, key: str, payload: Any) -> None:
        raw = json.dumps(payload, default=str)
        redis = await get_redis()
        if redis:
            await redis.set(key, raw)
            return
        _memory_state[key] = raw

    async def get_json(self, key: str) -> Any | None:
        redis = await get_redis()
        if redis:
            raw = await redis.get(key)
        else:
            raw = _memory_state.get(key)
        if not raw:
            return None
        return json.loads(raw)
