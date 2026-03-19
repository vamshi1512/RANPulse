from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import require_roles
from app.db.session import get_session
from app.models.audit import AuditEntry
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.admin import AuditEntryRead
from app.schemas.common import ListResponse


router = APIRouter()


@router.get("/audit", response_model=ListResponse[AuditEntryRead])
async def list_audit(
    session: AsyncSession = Depends(get_session),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> ListResponse[AuditEntryRead]:
    entries = list((await session.execute(select(AuditEntry).order_by(desc(AuditEntry.created_at)).limit(100))).scalars().all())
    return ListResponse(items=[AuditEntryRead.model_validate(entry) for entry in entries], total=len(entries))
