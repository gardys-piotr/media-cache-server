from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional


class StatsCreate(BaseModel):
    video_id: int
    bytes_transferred: int


class StatsReportCreate(BaseModel):
    video_id: int
    download_count: int = Field(ge=0)
    total_bytes_transferred: int = Field(ge=0)
    start_time: datetime
    end_time: datetime

    model_config = ConfigDict(from_attributes=True)
