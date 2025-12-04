"""Task schemas."""

from datetime import datetime
from typing import List

from pydantic import BaseModel, Field

from app.db.models.task import TaskPriority, TaskStatus


class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: str | None = None
    status: TaskStatus = TaskStatus.BACKLOG
    priority: TaskPriority = TaskPriority.MEDIUM
    story_points: int | None = Field(None, ge=0)
    due_date: datetime | None = None
    labels: dict | None = None
    custom_fields: dict | None = None


class TaskCreate(TaskBase):
    board_id: str
    column_id: str | None = None
    assignee_id: str | None = None


class TaskUpdate(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=200)
    description: str | None = None
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    column_id: str | None = None
    assignee_id: str | None = None
    story_points: int | None = Field(None, ge=0)
    due_date: datetime | None = None
    labels: dict | None = None
    custom_fields: dict | None = None


class CommentCreate(BaseModel):
    content: str = Field(..., min_length=1)


class CommentResponse(BaseModel):
    id: str
    author_id: str | None
    content: str
    created_at: datetime

    model_config = {"from_attributes": True}


class TaskResponse(TaskBase):
    id: str
    board_id: str
    column_id: str | None
    assignee_id: str | None
    created_at: datetime
    updated_at: datetime | None
    comments: List[CommentResponse] | None = None

    model_config = {"from_attributes": True}
