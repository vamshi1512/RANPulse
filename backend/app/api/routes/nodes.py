from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.db.session import get_session
from app.models.user import User
from app.schemas.common import ListResponse
from app.schemas.nodes import NodeDetailRead, NodeRead
from app.services.nodes import NodeService


router = APIRouter()


@router.get("", response_model=ListResponse[NodeRead])
async def list_nodes(
    q: str | None = Query(default=None),
    region: str | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    session: AsyncSession = Depends(get_session),
    _: User = Depends(get_current_user),
) -> ListResponse[NodeRead]:
    items = await NodeService(session).list_nodes(q=q, region=region, status=status_filter)
    return ListResponse(items=items, total=len(items))


@router.get("/{node_id}", response_model=NodeDetailRead)
async def get_node(
    node_id: str,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(get_current_user),
) -> NodeDetailRead:
    try:
        return await NodeService(session).get_node(node_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
