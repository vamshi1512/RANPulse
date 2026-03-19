from __future__ import annotations

import asyncio

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.dependencies import get_current_user
from app.core.security import decode_token
from app.db.session import get_session, get_session_factory
from app.models.user import User
from app.schemas.dashboard import DashboardOverviewRead
from app.services.cache import StateCache
from app.services.dashboard import DashboardService, OVERVIEW_CACHE_KEY


router = APIRouter()


@router.get("/overview", response_model=DashboardOverviewRead)
async def overview(
    session: AsyncSession = Depends(get_session),
    _: User = Depends(get_current_user),
) -> DashboardOverviewRead:
    return await DashboardService(session).overview()


@router.websocket("/stream/live")
async def live_stream(websocket: WebSocket) -> None:
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=4401, reason="Missing token")
        return

    try:
        payload = decode_token(token)
    except Exception:  # noqa: BLE001
        await websocket.close(code=4401, reason="Invalid token")
        return

    session_factory = get_session_factory()
    async with session_factory() as session:
        user = await session.get(User, payload["sub"])
        if not user or not user.is_active:
            await websocket.close(code=4401, reason="User unavailable")
            return

    await websocket.accept()
    cache = StateCache()
    settings = get_settings()

    try:
        while True:
            snapshot = await cache.get_json(OVERVIEW_CACHE_KEY)
            if not snapshot:
                async with session_factory() as session:
                    snapshot = (await DashboardService(session).compute_overview()).model_dump(mode="json")
            await websocket.send_json(snapshot)
            await asyncio.sleep(settings.websocket_tick_seconds)
    except WebSocketDisconnect:
        return
