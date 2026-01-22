import os
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import FileResponse, RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.stats import Stats
from app.core.cache import get_file_path, is_cached
from app.deps import get_db
from app.services.stats_service import record_download

router = APIRouter(prefix="/api/v1/videos")


@router.get("/{video_id}")
def get_video(video_id: int) -> RedirectResponse:
    if not is_cached(video_id):
        raise HTTPException(status_code=404, detail="Video not cached")

    return RedirectResponse(
        url=f"/api/v1/videos/{video_id}/playlist.m3u8", status_code=302
    )


@router.get("/{video_id}/{filename:path}")
async def get_segment(
    video_id: int, filename: str, db: AsyncSession = Depends(get_db)
) -> FileResponse:
    if not is_cached(video_id):
        raise HTTPException(status_code=404, detail="Video not cached")

    file_path = get_file_path(video_id, filename)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")

    file_size = os.path.getsize(file_path)

    await record_download(db, video_id, file_size)

    return FileResponse(file_path)
