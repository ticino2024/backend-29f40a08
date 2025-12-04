"""Board schemas."""

from datetime import datetime
from typing import List

from pydantic import BaseModel, Field


class ColumnBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    position: int = Field(0, ge=0)
    wip_limit: int | None = Field(None, ge=1)


class ColumnCreate(ColumnBase):
    pass


class ColumnResponse(ColumnBase):
    id: str
    created_at: datetime

    model_config = {"from_attributes": True}


class BoardBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=150)
    description: str | None = Field(None, max_length=500)


class BoardCreate(BoardBase):
    team_id: str
    columns: List[ColumnCreate] | None = None


class BoardUpdate(BoardBase):
    is_archived: bool | None = None


class BoardResponse(BoardBase):
    id: str
    team_id: str
    is_archived: bool
    columns: List[ColumnResponse] | None = None
    created_at: datetime
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}
