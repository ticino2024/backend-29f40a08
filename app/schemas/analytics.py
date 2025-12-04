"""Analytics schemas."""

from datetime import datetime
from typing import List

from pydantic import BaseModel, Field


class TrendPoint(BaseModel):
    date: datetime
    completed: int
    created: int


class BoardAnalyticsResponse(BaseModel):
    board_id: str
    total_tasks: int
    completed_tasks: int
    in_progress_tasks: int
    overdue_tasks: int
    average_cycle_time_hours: float
    trend: List[TrendPoint] = Field(default_factory=list)
