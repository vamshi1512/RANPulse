from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.policy import PolicyConfig, SimulationConfig
from app.schemas.policies import PolicyUpdateRequest, SimulationConfigUpdateRequest


class PolicyService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_policy(self) -> PolicyConfig:
        policy = await self.session.get(PolicyConfig, "default")
        if not policy:
            policy = PolicyConfig(id="default")
            self.session.add(policy)
            await self.session.flush()
        return policy

    async def get_simulation(self) -> SimulationConfig:
        simulation = await self.session.get(SimulationConfig, "default")
        if not simulation:
            simulation = SimulationConfig(id="default")
            self.session.add(simulation)
            await self.session.flush()
        return simulation

    async def update_policy(self, payload: PolicyUpdateRequest) -> PolicyConfig:
        policy = await self.get_policy()
        if payload.min_scale > payload.max_scale:
            raise ValueError("min_scale cannot exceed max_scale")
        for field, value in payload.model_dump().items():
            setattr(policy, field, value)
        await self.session.flush()
        return policy

    async def update_simulation(self, payload: SimulationConfigUpdateRequest) -> SimulationConfig:
        simulation = await self.get_simulation()
        for field, value in payload.model_dump().items():
            setattr(simulation, field, value)
        await self.session.flush()
        return simulation
