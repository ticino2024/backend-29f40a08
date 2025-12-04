"""Notification service."""

from datetime import datetime, timezone
from typing import Sequence

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.notification import Notification
from app.db.models.user import User
from app.schemas.common import PaginationParams
from app.schemas.notification import NotificationCreate
from app.utils.notifications import notification_manager


class NotificationService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_notification(self, payload: NotificationCreate) -> Notification:
        user = await self.session.get(User, payload.user_id)
        if not user:
            raise HTTPException(status_code=404, detail="Recipient not found")
        notification = Notification(**payload.model_dump())
        self.session.add(notification)
        await self.session.flush()
        await self.session.refresh(notification)
        await notification_manager.push(
            payload.user_id,
            {
                "id": notification.id,
                "type": notification.type,
                "message": notification.message,
                "payload": notification.payload,
                "created_at": notification.created_at.isoformat(),
            },
        )
        return notification

    async def list_notifications(self, user_id: str, params: PaginationParams) -> tuple[Sequence[Notification], int]:
        stmt = (
            select(Notification)
            .where(Notification.user_id == user_id)
            .order_by(Notification.created_at.desc())
            .offset(params.offset)
            .limit(params.size)
        )
        result = await self.session.execute(stmt)
        notifications = result.scalars().all()

        total_stmt = select(func.count()).select_from(
            select(Notification.id).where(Notification.user_id == user_id).subquery()
        )
        total = (await self.session.execute(total_stmt)).scalar_one() or 0
        return notifications, total

    async def mark_read(self, notification_id: str, user_id: str) -> Notification:
        notification = await self.session.get(Notification, notification_id)
        if not notification or notification.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
        if not notification.read_at:
            notification.read_at = datetime.now(timezone.utc)
            await self.session.flush()
            await self.session.refresh(notification)
        return notification
