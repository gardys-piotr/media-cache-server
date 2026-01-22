from datetime import datetime, timedelta, timezone
from sqlalchemy import func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from app.db.session import AsyncSessionLocal
from app.models.stats import Stats, StatsReport
from app.schemas.stats import StatsReportCreate, StatsCreate


async def record_download(
    db: AsyncSession,
    video_id: int,
    bytes_count: int,
) -> None:
    stats_in = StatsCreate(
        video_id=video_id,
        bytes_transferred=bytes_count,
    )
    stat = Stats(**stats_in.model_dump())

    db.add(stat)
    await db.commit()


async def aggregate_unreported_stats():
    """
    Get aggregated data from db.
    """
    async with AsyncSessionLocal() as db:
        end_time = datetime.now(timezone.utc)
        ten_minutes_ago = end_time - timedelta(minutes=10)

        stmt = (
            select(
                Stats.video_id,
                func.count(Stats.id).label("download_count"),
                func.sum(Stats.bytes_transferred).label("total_bytes_transferred"),
                func.min(Stats.created_at).label("start_time"),
            )
            .where(Stats.is_sent == False, Stats.created_at >= ten_minutes_ago)
            .group_by(Stats.video_id)
        )

        results = await db.execute(stmt)
        rows = results.all()

    return rows, end_time


async def mark_as_reported(
    video_ids: list[int], end_time: datetime, min_start_time: datetime
) -> None:

    async with AsyncSessionLocal() as db:
        stmt = (
            update(Stats)
            .where(
                Stats.video_id.in_(video_ids),
                Stats.created_at <= end_time,
                Stats.created_at >= min_start_time,
                Stats.is_sent.is_(False),
            )
            .values(is_sent=True)
        )

        await db.execute(stmt)
        await db.commit()


async def write_stats_report(data: list[dict]) -> None:
    async with AsyncSessionLocal() as db:
        for report in data:
            stats_in = StatsReportCreate(**report)
            stats_report = StatsReport(**stats_in.model_dump())

            db.add(stats_report)

        await db.commit()
