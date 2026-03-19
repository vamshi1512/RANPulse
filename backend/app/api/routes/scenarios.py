from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, require_roles
from app.db.session import get_session
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.common import ListResponse
from app.schemas.scenarios import ScenarioLaunchRequest, ScenarioRunRead, ScenarioTemplateRead
from app.services.audit import AuditService
from app.services.scenarios import ScenarioService


router = APIRouter()


@router.get("", response_model=ListResponse[ScenarioTemplateRead])
async def list_templates(
    session: AsyncSession = Depends(get_session),
    _: User = Depends(get_current_user),
) -> ListResponse[ScenarioTemplateRead]:
    templates = await ScenarioService(session).list_templates()
    return ListResponse(items=[ScenarioTemplateRead.model_validate(template) for template in templates], total=len(templates))


@router.get("/runs", response_model=ListResponse[ScenarioRunRead])
async def list_runs(
    session: AsyncSession = Depends(get_session),
    _: User = Depends(get_current_user),
) -> ListResponse[ScenarioRunRead]:
    runs = await ScenarioService(session).list_runs()
    return ListResponse(items=[ScenarioRunRead.model_validate(run) for run in runs], total=len(runs))


@router.post("/{slug}/launch", response_model=ScenarioRunRead)
async def launch_scenario(
    slug: str,
    payload: ScenarioLaunchRequest,
    session: AsyncSession = Depends(get_session),
    actor: User = Depends(require_roles(UserRole.ADMIN, UserRole.OPERATOR)),
) -> ScenarioRunRead:
    service = ScenarioService(session)
    try:
        run = await service.launch(slug, payload, actor)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    await AuditService(session).write(
        actor_id=actor.id,
        actor_email=actor.email,
        action="scenario.launch",
        target_type="scenario",
        target_id=run.id,
        summary=f"Launched scenario {slug}",
        details={"notes": payload.notes},
    )
    await session.commit()
    return ScenarioRunRead.model_validate(run)
