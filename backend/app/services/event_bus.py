from __future__ import annotations

import json
import logging

from nats.aio.client import Client as NATS

from app.core.config import get_settings


logger = logging.getLogger(__name__)
_nats_client: NATS | None = None


async def get_nats() -> NATS | None:
    global _nats_client
    if _nats_client and _nats_client.is_connected:
        return _nats_client

    settings = get_settings()
    try:
        client = NATS()
        await client.connect(servers=[settings.nats_url], connect_timeout=1)
        _nats_client = client
    except Exception as exc:  # noqa: BLE001
        logger.warning("nats_unavailable_disabling_publish", extra={"error": str(exc)})
        _nats_client = None
    return _nats_client


class EventBus:
    async def publish(self, subject: str, payload: dict) -> None:
        client = await get_nats()
        if not client:
            return
        await client.publish(subject, json.dumps(payload, default=str).encode("utf-8"))
