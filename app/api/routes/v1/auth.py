"""Authentication endpoints."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.schemas.auth import LoginRequest, RefreshRequest, RegisterRequest, TokenResponse
from app.schemas.user import UserResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(payload: RegisterRequest, session: AsyncSession = Depends(get_db)) -> UserResponse:
    service = AuthService(session)
    user = await service.register(payload)
    return UserResponse.model_validate(user)


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, session: AsyncSession = Depends(get_db)) -> TokenResponse:
    service = AuthService(session)
    return await service.login(payload)


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(payload: RefreshRequest, session: AsyncSession = Depends(get_db)) -> TokenResponse:
    service = AuthService(session)
    return await service.refresh(payload)
