from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import and_, desc, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.enums import IncidentSeverity, IncidentStatus, IncidentType, UserRole
from app.models.incident import Incident, IncidentNote
from app.models.node import Node
from app.models.user import User
from app.schemas.auth import UserRead
from app.schemas.incidents import IncidentNoteRead, IncidentRead


class IncidentService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_incidents(
        self,
        *,
        q: str | None = None,
        region: str | None = None,
        status: IncidentStatus | None = None,
        severity: IncidentSeverity | None = None,
    ) -> list[Incident]:
        statement = (
            select(Incident)
            .options(selectinload(Incident.notes).selectinload(IncidentNote.author), selectinload(Incident.acknowledged_by))
            .order_by(desc(Incident.last_seen_at))
        )
        if q:
            like = f"%{q.lower()}%"
            statement = statement.where(
                or_(
                    Incident.title.ilike(like),
                    Incident.summary.ilike(like),
                    Incident.region.ilike(like),
                )
            )
        if region:
            statement = statement.where(Incident.region == region)
        if status:
            statement = statement.where(Incident.status == status)
        if severity:
            statement = statement.where(Incident.severity == severity)
        result = await self.session.execute(statement)
        return list(result.scalars().unique().all())

    async def get(self, incident_id: str) -> Incident | None:
        result = await self.session.execute(
            select(Incident)
            .where(Incident.id == incident_id)
            .options(selectinload(Incident.notes).selectinload(IncidentNote.author), selectinload(Incident.acknowledged_by))
        )
        return result.scalar_one_or_none()

    async def acknowledge(self, incident_id: str, user: User, note: str | None = None) -> Incident:
        incident = await self.get(incident_id)
        if not incident:
            raise ValueError("Incident not found")
        incident.status = IncidentStatus.ACKNOWLEDGED
        incident.acknowledged_by_id = user.id
        incident.acknowledged_at = datetime.now(timezone.utc)
        if note:
            await self.add_note(incident_id, user, note)
        await self.session.flush()
        refreshed = await self.get(incident_id)
        if not refreshed:
            raise ValueError("Incident not found")
        return refreshed

    async def add_note(self, incident_id: str, user: User, content: str) -> IncidentNote:
        incident = await self.session.get(Incident, incident_id)
        if not incident:
            raise ValueError("Incident not found")
        note = IncidentNote(incident_id=incident_id, author_id=user.id, content=content)
        self.session.add(note)
        incident.last_seen_at = datetime.now(timezone.utc)
        await self.session.flush()
        return note

    async def raise_or_refresh(
        self,
        *,
        node: Node | None,
        region: str,
        incident_type: IncidentType,
        severity: IncidentSeverity,
        title: str,
        summary: str,
        metric_name: str,
        current_value: float | None,
        threshold_value: float | None,
        seen_at: datetime,
    ) -> Incident:
        statement = select(Incident).where(
            and_(
                Incident.incident_type == incident_type,
                Incident.status.in_([IncidentStatus.OPEN, IncidentStatus.ACKNOWLEDGED]),
                Incident.region == region,
                Incident.node_id == (node.id if node else None),
            )
        )
        result = await self.session.execute(statement)
        incident = result.scalar_one_or_none()
        if incident:
            incident.severity = severity
            incident.title = title
            incident.summary = summary
            incident.metric_name = metric_name
            incident.current_value = current_value
            incident.threshold_value = threshold_value
            incident.last_seen_at = seen_at
        else:
            incident = Incident(
                node_id=node.id if node else None,
                region=region,
                severity=severity,
                status=IncidentStatus.OPEN,
                incident_type=incident_type,
                title=title,
                summary=summary,
                metric_name=metric_name,
                current_value=current_value,
                threshold_value=threshold_value,
                last_seen_at=seen_at,
            )
            self.session.add(incident)
        await self.session.flush()
        return incident

    async def resolve_open(self, node_id: str | None, region: str, incident_type: IncidentType) -> None:
        result = await self.session.execute(
            select(Incident).where(
                and_(
                    Incident.node_id == node_id,
                    Incident.region == region,
                    Incident.incident_type == incident_type,
                    Incident.status.in_([IncidentStatus.OPEN, IncidentStatus.ACKNOWLEDGED]),
                )
            )
        )
        for incident in result.scalars().all():
            incident.status = IncidentStatus.RESOLVED
            incident.resolved_at = datetime.now(timezone.utc)
        await self.session.flush()

    async def serialize(self, incident: Incident) -> IncidentRead:
        detailed = await self.get(incident.id)
        if detailed:
            incident = detailed
        node_name = None
        if incident.node_id:
            node = await self.session.get(Node, incident.node_id)
            node_name = node.name if node else None
        notes = [
            IncidentNoteRead(
                id=note.id,
                content=note.content,
                created_at=note.created_at,
                author=UserRead.model_validate(note.author),
            )
            for note in incident.notes
        ]
        return IncidentRead(
            id=incident.id,
            node_id=incident.node_id,
            node_name=node_name,
            region=incident.region,
            severity=incident.severity,
            status=incident.status,
            incident_type=incident.incident_type,
            title=incident.title,
            summary=incident.summary,
            metric_name=incident.metric_name,
            current_value=incident.current_value,
            threshold_value=incident.threshold_value,
            last_seen_at=incident.last_seen_at,
            acknowledged_at=incident.acknowledged_at,
            resolved_at=incident.resolved_at,
            acknowledged_by=UserRead.model_validate(incident.acknowledged_by) if incident.acknowledged_by else None,
            notes=notes,
        )

    async def ensure_can_ack(self, user: User) -> None:
        if user.role == UserRole.OBSERVER:
            raise ValueError("Observers cannot acknowledge incidents")
