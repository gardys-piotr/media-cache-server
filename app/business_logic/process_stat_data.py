import logging
from typing import Any
from datetime import datetime
import httpx
from app.services.stats_service import (
    aggregate_unreported_stats,
    mark_as_reported,
    write_stats_report,
)
from app.core.settings import settings
from app.auth import get_valid_token

logger = logging.getLogger(__name__)


async def create_payloads() -> tuple[list[dict[str, Any]], datetime]:

    rows, end_time = await aggregate_unreported_stats()
    data = [
        {
            "video_id": r[0],
            "download_count": r[1],
            "total_bytes_transferred": int(r[2]),
            "start_time": r[3].isoformat(),
            "end_time": end_time.isoformat(),
        }
        for r in rows
    ]

    payloads = {"stats": data}

    return payloads, end_time


async def send_stats(payloads: dict[str, Any]) -> None:
    token = await get_valid_token()
    headers = {"Authorization": f"Bearer {token.access_token}"}

    try:
        async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT) as client:
            response = await client.post(
                f"{settings.API_BASE_URL}/api/v1/stats", headers=headers, json=payloads
            )
            response.raise_for_status()
    except (httpx.RequestError, httpx.HTTPStatusError) as e:
        logger.error(f"Failed to send stats payload: {e}")


async def create_report() -> None:
    payloads, end_time = await create_payloads()
    if len(payloads["stats"]) > 0:
        video_ids = [item["video_id"] for item in payloads["stats"]]
        min_start_time = min(
            [datetime.fromisoformat(item["start_time"]) for item in payloads["stats"]]
        )

        await write_stats_report(payloads.get("stats"))
        await send_stats(payloads)
        await mark_as_reported(video_ids, end_time, min_start_time)

        logger.info("Raport sent to base api")
    else:
        logger.info("Raport is empty. No new data")
