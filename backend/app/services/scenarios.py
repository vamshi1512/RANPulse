from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import ScenarioRunStatus
from app.models.scenario import ScenarioRun, ScenarioTemplate
from app.models.user import User
from app.schemas.scenarios import ScenarioLaunchRequest
from app.services.dashboard import DashboardService
from app.services.policies import PolicyService


class ScenarioService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_templates(self) -> list[ScenarioTemplate]:
        result = await self.session.execute(select(ScenarioTemplate).order_by(ScenarioTemplate.name))
        return list(result.scalars().all())

    async def list_runs(self, limit: int = 12) -> list[ScenarioRun]:
        result = await self.session.execute(select(ScenarioRun).order_by(desc(ScenarioRun.started_at)).limit(limit))
        return list(result.scalars().all())

    async def get_template(self, slug: str) -> ScenarioTemplate | None:
        return await self.session.get(ScenarioTemplate, slug)

    async def get_run(self, run_id: str) -> ScenarioRun | None:
        return await self.session.get(ScenarioRun, run_id)

    async def launch(self, slug: str, payload: ScenarioLaunchRequest, user: User) -> ScenarioRun:
        template = await self.get_template(slug)
        if not template:
            raise ValueError("Scenario not found")

        policy_service = PolicyService(self.session)
        simulation = await policy_service.get_simulation()
        if simulation.active_run_id:
            raise ValueError("A scenario replay is already running")

        run = ScenarioRun(
            scenario_slug=slug,
            requested_by_id=user.id,
            status=ScenarioRunStatus.RUNNING,
            start_tick=simulation.clock_tick,
            elapsed_ticks=0,
            baseline_snapshot=(await DashboardService(self.session).compute_overview()).model_dump(mode="json"),
            comparison={},
            notes=payload.notes,
            started_at=datetime.now(timezone.utc),
        )
        self.session.add(run)
        await self.session.flush()

        simulation.active_run_id = run.id
        simulation.active_scenario_slug = slug
        await self.session.flush()
        return run
