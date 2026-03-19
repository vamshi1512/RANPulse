from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, require_roles
from app.db.session import get_session
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.policies import (
    PolicyRead,
    PolicyUpdateRequest,
    SimulationConfigRead,
    SimulationConfigUpdateRequest,
)
from app.services.audit import AuditService
from app.services.policies import PolicyService


router = APIRouter()


@router.get("", response_model=PolicyRead)
async def get_policy(
    session: AsyncSession = Depends(get_session),
    _: User = Depends(get_current_user),
) -> PolicyRead:
    return PolicyRead.model_validate(await PolicyService(session).get_policy())


@router.put("", response_model=PolicyRead)
async def update_policy(
    payload: PolicyUpdateRequest,
    session: AsyncSession = Depends(get_session),
    actor: User = Depends(require_roles(UserRole.ADMIN, UserRole.OPERATOR)),
) -> PolicyRead:
    service = PolicyService(session)
    try:
        policy = await service.update_policy(payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    await AuditService(session).write(
        actor_id=actor.id,
        actor_email=actor.email,
        action="policy.update",
        target_type="policy",
        target_id="default",
        summary="Updated scaling thresholds and health policies",
        details=payload.model_dump(),
    )
    await session.commit()
    return PolicyRead.model_validate(policy)


@router.get("/simulation", response_model=SimulationConfigRead)
async def get_simulation(
    session: AsyncSession = Depends(get_session),
    _: User = Depends(get_current_user),
) -> SimulationConfigRead:
    return SimulationConfigRead.model_validate(await PolicyService(session).get_simulation())


@router.put("/simulation", response_model=SimulationConfigRead)
async def update_simulation(
    payload: SimulationConfigUpdateRequest,
    session: AsyncSession = Depends(get_session),
    actor: User = Depends(require_roles(UserRole.ADMIN, UserRole.OPERATOR)),
) -> SimulationConfigRead:
    simulation = await PolicyService(session).update_simulation(payload)
    await AuditService(session).write(
        actor_id=actor.id,
        actor_email=actor.email,
        action="simulation.update",
        target_type="simulation",
        target_id="default",
        summary="Updated simulator timing and retention controls",
        details=payload.model_dump(),
    )
    await session.commit()
    return SimulationConfigRead.model_validate(simulation)
