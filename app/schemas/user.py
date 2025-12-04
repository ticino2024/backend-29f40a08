"""User schemas."""

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.core.security import UserRole


class UserBase(BaseModel):
    email: EmailStr = Field(..., description="Unique email address")
    full_name: str = Field(..., min_length=1, max_length=120)


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=128)
    role: UserRole = Field(UserRole.MEMBER)
    timezone: str = Field("UTC", max_length=64)


class UserUpdate(BaseModel):
    full_name: str | None = Field(None, min_length=1, max_length=120)
    timezone: str | None = Field(None, max_length=64)


class UserResponse(UserBase):
    id: str
    role: UserRole
    timezone: str
    is_active: bool
    created_at: datetime
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class MeResponse(UserResponse):
    last_login_at: datetime | None = None
