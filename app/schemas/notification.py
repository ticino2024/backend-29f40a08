"""Notification schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class NotificationCreate(BaseModel):
    user_id: str
    type: str = Field(..., max_length=100)
    message: str = Field(..., min_length=1)
    payload: dict | None = None


class NotificationResponse(NotificationCreate):
    id: str
    read_at: datetime | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
