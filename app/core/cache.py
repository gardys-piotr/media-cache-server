import shutil
import os
import aiofiles
import asyncio
from pathlib import Path
from typing import List

from app.core.settings import settings


def video_dir(video_id: int) -> Path:
    return settings.CACHE_DIR / str(video_id)


def is_cached(video_id: int) -> bool:
    return video_dir(video_id).exists()


async def save_file(path: Path, data: bytes, mode: str = "w"):
    os.makedirs(os.path.dirname(path), exist_ok=True)

    async with aiofiles.open(path, mode) as f:
        await f.write(data)


def get_file_path(video_id: int, filename: str) -> Path:
    return video_dir(video_id) / filename


def list_cached_videos() -> List[int]:
    if not settings.CACHE_DIR.exists():
        return []

    return [
        int(content.name)
        for content in settings.CACHE_DIR.iterdir()
        if content.is_dir() and content.name.isdigit()
    ]


async def remove_cached_video(video_id: int):
    loop = asyncio.get_running_loop()
    path = video_dir(video_id)

    await loop.run_in_executor(None, shutil.rmtree, path, True)
