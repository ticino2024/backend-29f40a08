"""Security helpers including hashing and JWT utilities."""

from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Optional

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import HTTPException, status
from jose import JWTError, jwt
from pydantic import BaseModel

from app.core.config import settings

password_hasher = PasswordHasher()


class UserRole(str, Enum):
    """Supported user roles."""

    ADMIN = "admin"
    MANAGER = "manager"
    MEMBER = "member"
    VIEWER = "viewer"


class TokenType(str, Enum):
    """Token types to distinguish between access and refresh tokens."""

    ACCESS = "access"
    REFRESH = "refresh"


class TokenPayload(BaseModel):
    """JWT token payload."""

    sub: str
    exp: int
    type: TokenType
    role: UserRole


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return password_hasher.verify(hashed_password, plain_password)
    except VerifyMismatchError:
        return False


def get_password_hash(password: str) -> str:
    return password_hasher.hash(password)


def _create_token(subject: str, expires_delta: timedelta, token_type: TokenType, role: UserRole) -> str:
    now = datetime.now(tz=timezone.utc)
    payload = {
        "sub": subject,
        "exp": now + expires_delta,
        "iat": now,
        "type": token_type.value,
        "role": role.value,
    }
    return jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)


def create_access_token(subject: str, role: UserRole) -> str:
    return _create_token(
        subject=subject,
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
        token_type=TokenType.ACCESS,
        role=role,
    )


def create_refresh_token(subject: str, role: UserRole) -> str:
    return _create_token(
        subject=subject,
        expires_delta=timedelta(minutes=settings.refresh_token_expire_minutes),
        token_type=TokenType.REFRESH,
        role=role,
    )


def decode_token(token: str, token_type: Optional[TokenType] = None) -> TokenPayload:
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
        data = TokenPayload(**payload)
    except JWTError as exc:  # pragma: no cover - defensive
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc

    if token_type and data.type != token_type:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")

    return data
