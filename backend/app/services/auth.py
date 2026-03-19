from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.schemas.auth import UserCreateRequest


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def authenticate(self, email: str, password: str) -> tuple[str, User]:
        result = await self.session.execute(select(User).where(User.email == email.lower()))
        user = result.scalar_one_or_none()
        if not user or not verify_password(password, user.password_hash):
            raise ValueError("Invalid credentials")
        return create_access_token(user.id, user.role.value), user

    async def create_user(self, payload: UserCreateRequest) -> User:
        existing = await self.session.execute(select(User).where(User.email == payload.email.lower()))
        if existing.scalar_one_or_none():
            raise ValueError("User already exists")

        user = User(
            email=payload.email.lower(),
            full_name=payload.full_name,
            password_hash=hash_password(payload.password),
            role=payload.role,
            is_active=True,
        )
        self.session.add(user)
        await self.session.flush()
        return user
