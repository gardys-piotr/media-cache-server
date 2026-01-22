import logging
from urllib.parse import urljoin
import m3u8
import httpx
import asyncio
import os
from urllib.parse import urljoin
from app.core.settings import settings
from app.core.cache import save_file

logger = logging.getLogger(__name__)
logging.getLogger("httpx").disabled = True
logging.getLogger("httpcore").disabled = True


async def fetch_text(url: str) -> str:
    async with httpx.AsyncClient(
        timeout=settings.REQUEST_TIMEOUT, follow_redirects=True
    ) as client:
        r = await client.get(url)
        r.raise_for_status()
        return r.text


async def fetch_bytes(url: str) -> bytes:
    async with httpx.AsyncClient(
        timeout=settings.REQUEST_TIMEOUT, follow_redirects=True
    ) as client:
        r = await client.get(url)
        r.raise_for_status()
        return r.content


async def download_segments(
    playlist: m3u8.M3U8, segments_dir: str, media_url: str
) -> None:
    tasks = []

    for i, seg in enumerate(playlist.segments):
        ext = "ts"
        if "subtitles" in segments_dir:
            ext = "vtt"

        seg_name = f"seg_{i:03d}.{ext}"
        seg_path = os.path.join(segments_dir, seg_name)

        base_url = media_url.rsplit("/", 1)[0] + "/"
        segment_full_url = urljoin(base_url, seg.uri)

        tasks.append(fetch_and_save_segment(segment_full_url, seg_path))
    try:
        await asyncio.gather(*tasks)
    except Exception as e:
        logger.error(
            f"Error occurred while downloading segments in {segments_dir}: {e}"
        )

    for i, seg in enumerate(playlist.segments):
        ext = "ts"
        if "vtt" in seg.uri:
            ext = "vtt"

        seg.uri = os.path.join("segments", f"seg_{i:03d}.{ext}")


async def fetch_and_save_segment(url: str, path: str) -> None:
    try:
        content = await fetch_bytes(url) if url.startswith("http") else b""
        await save_file(path, content, mode="wb")
    except Exception as e:
        logger.error(f"Failed to fetch or save segment {url} -> {path}: {e}")


async def download_media(url: str, type_: str, variant: str, video_id: int) -> None:
    folder = os.path.join(settings.CACHE_DIR, str(video_id), type_, variant)
    os.makedirs(folder, exist_ok=True)

    text = await fetch_text(url)
    playlist = m3u8.loads(text)
    playlist.filename = os.path.join(folder, "media.m3u8")

    segments_dir = os.path.join(folder, "segments")
    os.makedirs(segments_dir, exist_ok=True)

    await download_segments(playlist, segments_dir, url)
    await save_file(playlist.filename, playlist.dumps())


async def rewrite_index_file(video_id: int) -> None:
    index_path = os.path.join(settings.CACHE_DIR, str(video_id), "playlist.m3u8")

    index_playlist = m3u8.load(index_path)

    for media in index_playlist.media:
        if media.type == "AUDIO":
            variant = media.name.lower()
            media.uri = os.path.join("audio", variant, "media.m3u8")

        elif media.type == "SUBTITLES":
            variant = media.language.lower()
            media.uri = os.path.join("subtitles", variant, "media.m3u8")

    for pl in index_playlist.playlists:
        res = pl.stream_info.resolution[1]
        variant = f"{res}p"
        pl.uri = os.path.join("video", variant, "media.m3u8")

    index_playlist.dump(index_path)


async def download_index_file(video: dict) -> None:
    index_text = await fetch_text(video.get("url"))
    index_playlist = m3u8.loads(index_text)
    index_path = os.path.join(settings.CACHE_DIR, str(video.get("id")), "playlist.m3u8")
    await save_file(index_path, index_text)

    tasks = []

    for media in index_playlist.media:
        if media.type == "AUDIO":
            variant = media.name.lower()
            tasks.append(download_media(media.uri, "audio", variant, video.get("id")))

        elif media.type == "SUBTITLES":
            variant = media.language.lower()
            tasks.append(
                download_media(media.uri, "subtitles", variant, video.get("id"))
            )

    for pl in index_playlist.playlists:
        res = pl.stream_info.resolution[1] if pl.stream_info.resolution else "unknown"
        variant = f"{res}p"
        tasks.append(download_media(pl.uri, "video", variant, video.get("id")))

    await asyncio.gather(*tasks)
    await rewrite_index_file(video.get("id"))
    logger.info("All playlists and segments downloaded in modular folders.")
