"""Analytics service for reporting."""

from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.models.board import Board
from app.db.models.task import Task, TaskStatus
from app.schemas.analytics import BoardAnalyticsResponse, TrendPoint
from app.utils.cache import redis_client


class AnalyticsService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def board_summary(self, board_id: str) -> BoardAnalyticsResponse:
        board = await self.session.get(Board, board_id)
        if not board:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Board not found")

        cache_key = f"analytics:board:{board_id}"
        try:
            cached = await redis_client.get_json(cache_key)
            if cached:
                return BoardAnalyticsResponse.model_validate(cached)
        except Exception:  # pragma: no cover - cache failures shouldn't break API
            cached = None

        result = await self.session.execute(select(Task).where(Task.board_id == board_id))
        tasks = result.scalars().all()
        total = len(tasks)
        completed = len([t for t in tasks if t.status == TaskStatus.DONE])
        in_progress = len([t for t in tasks if t.status == TaskStatus.IN_PROGRESS])
        overdue = len(
            [
                t
                for t in tasks
                if t.due_date and t.due_date < datetime.now(timezone.utc) and t.status != TaskStatus.DONE
            ]
        )

        cycle_times: list[float] = []
        for task in tasks:
            if task.updated_at and task.created_at:
                delta = task.updated_at - task.created_at
                cycle_times.append(delta.total_seconds() / 3600)
        avg_cycle = sum(cycle_times) / len(cycle_times) if cycle_times else 0

        trend = self._build_trend(tasks)

        response = BoardAnalyticsResponse(
            board_id=board_id,
            total_tasks=total,
            completed_tasks=completed,
            in_progress_tasks=in_progress,
            overdue_tasks=overdue,
            average_cycle_time_hours=round(avg_cycle, 2),
            trend=trend,
        )

        try:
            await redis_client.set_json(cache_key, response.model_dump(), expire=settings.cache_default_ttl)
        except Exception:  # pragma: no cover - cache failures ignored
            pass

        return response

    def _build_trend(self, tasks: list[Task]) -> list[TrendPoint]:
        today = datetime.now(timezone.utc).date()
        buckets = {today - timedelta(days=idx): {"created": 0, "completed": 0} for idx in range(6, -1, -1)}
        for task in tasks:
            created_date = task.created_at.date() if task.created_at else None
            if created_date in buckets:
                buckets[created_date]["created"] += 1
            if task.status == TaskStatus.DONE and task.updated_at and task.updated_at.date() in buckets:
                buckets[task.updated_at.date()]["completed"] += 1

        return [
            TrendPoint(date=datetime.combine(day, datetime.min.time(), tzinfo=timezone.utc), **values)
            for day, values in buckets.items()
        ]
