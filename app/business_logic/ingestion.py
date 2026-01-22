import httpx
import logging
from typing import Dict, List

from app.core.settings import settings
from app.auth import get_valid_token
from app.business_logic.hls import download_index_file
from app.core.cache import is_cached, remove_cached_video, list_cached_videos

logger = logging.getLogger(__name__)


async def sync_videos() -> None:
    """
    Ingestion job.
    """
    logger.info("Starting video sync")

    videos = await fetch_videos()

    for video in videos:
        video_id = video.get("id")

        if not is_cached(video_id):
            logger.info(f"Caching video_id {video_id}")
            try:
                await download_index_file(video)
            except Exception as e:
                logger.error(f"Failed to cache video {video_id}: {e}")

    current_video_ids = [video.get("id") for video in videos]
    await cleanup_cached_videos(current_video_ids)

    logger.info("Video sync finished")


async def fetch_videos() -> List[Dict[str, int | str]]:
    """
    Fetch video list from external API.
    """
    token = await get_valid_token()
    headers = {"Authorization": f"Bearer {token.access_token}"}

    try:
        async with httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT) as client:
            response = await client.get(
                f"{settings.API_BASE_URL}/api/v1/videos", headers=headers
            )
            response.raise_for_status()
            data = response.json()
            videos = data.get("videos") or []
            return videos
    except (httpx.RequestError, httpx.HTTPStatusError) as e:
        logger.error(f"Failed to fetch videos: {e}")
        return []


async def cleanup_cached_videos(current_videos: List[int]) -> None:
    """
    Remove cached videos that are no longer present in API.
    """
    cached_ids = list_cached_videos()

    for video_id in cached_ids:
        if video_id not in current_videos:
            try:
                await remove_cached_video(video_id)
            except Exception as e:
                logger.error(f"Failed to remove cached video {video_id}: {e}")
