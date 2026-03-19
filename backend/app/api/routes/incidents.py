from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, require_roles
from app.db.session import get_session
from app.models.enums import IncidentSeverity, IncidentStatus, UserRole
from app.models.user import User
from app.schemas.common import ListResponse
from app.schemas.incidents import IncidentAcknowledgeRequest, IncidentNoteCreateRequest, IncidentRead
from app.services.audit import AuditService
from app.services.incidents import IncidentService


router = APIRouter()


@router.get("", response_model=ListResponse[IncidentRead])
async def list_incidents(
    q: str | None = Query(default=None),
    region: str | None = Query(default=None),
    status_filter: IncidentStatus | None = Query(default=None, alias="status"),
    severity: IncidentSeverity | None = Query(default=None),
    session: AsyncSession = Depends(get_session),
    _: User = Depends(get_current_user),
) -> ListResponse[IncidentRead]:
    service = IncidentService(session)
    incidents = await service.list_incidents(q=q, region=region, status=status_filter, severity=severity)
    serialized = [await service.serialize(incident) for incident in incidents]
    return ListResponse(items=serialized, total=len(serialized))


@router.get("/{incident_id}", response_model=IncidentRead)
async def get_incident(
    incident_id: str,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(get_current_user),
) -> IncidentRead:
    service = IncidentService(session)
    incident = await service.get(incident_id)
    if not incident:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found")
    return await service.serialize(incident)


@router.post("/{incident_id}/acknowledge", response_model=IncidentRead)
async def acknowledge_incident(
    incident_id: str,
    payload: IncidentAcknowledgeRequest,
    session: AsyncSession = Depends(get_session),
    actor: User = Depends(require_roles(UserRole.ADMIN, UserRole.OPERATOR)),
) -> IncidentRead:
    service = IncidentService(session)
    try:
        await service.ensure_can_ack(actor)
        incident = await service.acknowledge(incident_id, actor, payload.note)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    await AuditService(session).write(
        actor_id=actor.id,
        actor_email=actor.email,
        action="incident.acknowledge",
        target_type="incident",
        target_id=incident.id,
        summary=f"Acknowledged incident {incident.title}",
        details={"status": incident.status.value},
    )
    await session.commit()
    return await service.serialize(incident)


@router.post("/{incident_id}/notes", response_model=IncidentRead)
async def add_note(
    incident_id: str,
    payload: IncidentNoteCreateRequest,
    session: AsyncSession = Depends(get_session),
    actor: User = Depends(require_roles(UserRole.ADMIN, UserRole.OPERATOR)),
) -> IncidentRead:
    service = IncidentService(session)
    try:
        await service.add_note(incident_id, actor, payload.content)
        incident = await service.get(incident_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    await AuditService(session).write(
        actor_id=actor.id,
        actor_email=actor.email,
        action="incident.note",
        target_type="incident",
        target_id=incident_id,
        summary=f"Added note to incident {incident_id}",
        details={"content_length": len(payload.content)},
    )
    await session.commit()
    return await service.serialize(incident)
