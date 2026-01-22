import asyncio
import logging

from app.core.settings import settings
from app.business_logic.ingestion import sync_videos
from app.business_logic.process_stat_data import create_report

logger = logging.getLogger(__name__)


class Scheduler:
    def __init__(self):
        self._tasks: list[asyncio.Task] = []
        self._stop_event = asyncio.Event()

    async def start(self) -> None:
        logger.info("Starting scheduler")

        self._tasks.append(asyncio.create_task(self._ingestion_loop()))
        self._tasks.append(asyncio.create_task(self._stats_loop()))

    async def stop(self) -> None:
        logger.info("Stopping scheduler")
        self._stop_event.set()

        await asyncio.gather(*self._tasks, return_exceptions=True)

    async def _loop(self, job_func: callable, job_name: str) -> None:
        while not self._stop_event.is_set():
            try:
                logger.info(f"Running {job_name} job")
                await job_func()
            except Exception:
                logger.exception(f"{job_name} job failed")

            try:
                await asyncio.wait_for(
                    self._stop_event.wait(), timeout=settings.SCHEDULER_TIMEOUT
                )
            except asyncio.TimeoutError:
                continue

    async def _ingestion_loop(self) -> None:
        await self._loop(sync_videos, "ingestion")

    async def _stats_loop(self) -> None:
        await self._loop(create_report, "stats")
