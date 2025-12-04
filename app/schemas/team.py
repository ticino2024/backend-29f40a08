"""Team schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class TeamBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=150)
    description: str | None = Field(None, max_length=500)


class TeamCreate(TeamBase):
    pass


class TeamResponse(TeamBase):
    id: str
    created_at: datetime
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}
