from __future__ import annotations

import asyncio
import logging

from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.session import get_session_factory, init_db
from app.services.policies import PolicyService
from app.services.seed import SeedService
from app.services.simulation import SimulationRunner


logger = logging.getLogger(__name__)


async def simulation_interval() -> float:
    async with get_session_factory()() as session:
        simulation = await PolicyService(session).get_simulation()
        return float(simulation.tick_interval_seconds)


async def main() -> None:
    configure_logging()
    await init_db()
    if get_settings().seed_on_start:
        async with get_session_factory()() as session:
            await SeedService(session).seed()
            await session.commit()

    runner = SimulationRunner(get_session_factory())
    while True:
        try:
            await runner.step()
        except Exception:  # noqa: BLE001
            logger.exception("simulation_step_failed")
        await asyncio.sleep(await simulation_interval())


if __name__ == "__main__":
    asyncio.run(main())
