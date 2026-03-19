from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, require_roles
from app.db.session import get_session
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.auth import LoginRequest, TokenResponse, UserCreateRequest, UserRead
from app.schemas.common import ListResponse
from app.services.audit import AuditService
from app.services.auth import AuthService


router = APIRouter()


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, session: AsyncSession = Depends(get_session)) -> TokenResponse:
    try:
        token, user = await AuthService(session).authenticate(payload.email, payload.password)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc
    return TokenResponse(access_token=token, user=UserRead.model_validate(user))


@router.get("/me", response_model=UserRead)
async def me(user: User = Depends(get_current_user)) -> UserRead:
    return UserRead.model_validate(user)


@router.get("/users", response_model=ListResponse[UserRead])
async def list_users(
    session: AsyncSession = Depends(get_session),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> ListResponse[UserRead]:
    users = list((await session.execute(select(User).order_by(User.full_name))).scalars().all())
    return ListResponse(items=[UserRead.model_validate(user) for user in users], total=len(users))


@router.post("/users", response_model=UserRead)
async def create_user(
    payload: UserCreateRequest,
    session: AsyncSession = Depends(get_session),
    actor: User = Depends(require_roles(UserRole.ADMIN)),
) -> UserRead:
    try:
        user = await AuthService(session).create_user(payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    await AuditService(session).write(
        actor_id=actor.id,
        actor_email=actor.email,
        action="user.create",
        target_type="user",
        target_id=user.id,
        summary=f"Created {user.email} with role {user.role.value}",
        details={"role": user.role.value},
    )
    await session.commit()
    return UserRead.model_validate(user)
