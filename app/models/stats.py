from sqlalchemy import Column, Integer, BigInteger, Boolean, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from datetime import datetime, timezone
from app.db.session import Base


class Stats(Base):
    __tablename__ = "stats"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, index=True)
    video_id: Mapped[int] = mapped_column(nullable=False)
    bytes_transferred: Mapped[int] = mapped_column(BigInteger, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    is_sent: Mapped[bool] = mapped_column(default=False)


class StatsReport(Base):
    __tablename__ = "stats_reports"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, index=True)
    video_id: Mapped[int] = mapped_column(nullable=False)
    download_count: Mapped[int] = mapped_column(nullable=False)
    total_bytes_transferred: Mapped[int] = mapped_column(BigInteger, nullable=False)
    start_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    end_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
