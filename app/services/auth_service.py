"""Authentication related business logic."""

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import (
    TokenType,
    UserRole,
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_password,
)
from app.db.models.user import User
from app.schemas.auth import LoginRequest, RefreshRequest, RegisterRequest, TokenResponse
from app.schemas.user import UserCreate
from app.services.user_service import UserService


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.user_service = UserService(session)

    async def register(self, payload: RegisterRequest) -> User:
        existing = await self.user_service.get_by_email(payload.email)
        if existing:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

        user = await self.user_service.create_user(
            UserCreate(
                email=payload.email,
                full_name=payload.full_name,
                password=payload.password,
                role=UserRole.MEMBER,
                timezone=payload.timezone or "UTC",
            )
        )
        return user

    async def authenticate(self, email: str, password: str) -> User:
        user = await self.user_service.get_by_email(email)
        if not user or not user.is_active:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
        if not verify_password(password, user.password_hash):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
        return user

    async def login(self, payload: LoginRequest) -> TokenResponse:
        user = await self.authenticate(payload.email, payload.password)
        access_token = create_access_token(user.id, user.role)
        refresh_token = create_refresh_token(user.id, user.role)
        await self.user_service.set_last_login(user)

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.access_token_expire_minutes * 60,
        )

    async def refresh(self, payload: RefreshRequest) -> TokenResponse:
        token_payload = decode_token(payload.refresh_token, token_type=TokenType.REFRESH)
        user = await self.user_service.get_by_id(token_payload.sub)
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User no longer exists")

        return TokenResponse(
            access_token=create_access_token(user.id, user.role),
            refresh_token=create_refresh_token(user.id, user.role),
            expires_in=settings.access_token_expire_minutes * 60,
        )
