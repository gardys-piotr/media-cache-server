import asyncio
import logging

from fastapi import FastAPI

from app.core.scheduler import Scheduler
from app.db.init_db import init_db
from app.api.api import router

app = FastAPI(title="HLS Media Cache Server")
app.include_router(router)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

scheduler = Scheduler()


@app.on_event("startup")
async def startup_event():
    logger.info("Application startup")
    await init_db()
    await scheduler.start()


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Application shutdown")
    await scheduler.stop()


@app.get("/health")
async def healthcheck():
    return {"status": "ok"}
