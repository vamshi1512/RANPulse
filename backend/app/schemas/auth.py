from __future__ import annotations

from pydantic import EmailStr, Field

from app.models.enums import UserRole
from app.schemas.common import AppBaseModel, WriteBaseModel


class LoginRequest(WriteBaseModel):
    email: EmailStr
    password: str = Field(min_length=8)


class UserCreateRequest(WriteBaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=255)
    password: str = Field(min_length=8, max_length=255)
    role: UserRole


class UserRead(AppBaseModel):
    id: str
    email: EmailStr
    full_name: str
    role: UserRole
    is_active: bool


class TokenResponse(AppBaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserRead
