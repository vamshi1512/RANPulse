from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit import AuditEntry


class AuditService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def write(
        self,
        *,
        actor_id: str | None,
        actor_email: str,
        action: str,
        target_type: str,
        target_id: str,
        summary: str,
        details: dict | None = None,
    ) -> AuditEntry:
        entry = AuditEntry(
            actor_id=actor_id,
            actor_email=actor_email,
            action=action,
            target_type=target_type,
            target_id=target_id,
            summary=summary,
            details=details or {},
        )
        self.session.add(entry)
        await self.session.flush()
        return entry
