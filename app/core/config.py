"""Application configuration module."""

from functools import lru_cache
from typing import List

from pydantic import AnyUrl, Field, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """App settings loaded from environment variables."""

    app_name: str = Field("TaskFlow API", description="Application name")
    app_env: str = Field("development", description="Application environment")
    app_version: str = Field("0.1.0", description="Semantic version")
    debug: bool = Field(False, description="Enable debug mode")

    database_url: str = Field(..., alias="DATABASE_URL")
    sync_database_url: str = Field(..., alias="SYNC_DATABASE_URL")
    test_database_url: str = Field("sqlite+aiosqlite:///./test.db", alias="TEST_DATABASE_URL")
    redis_url: AnyUrl = Field("redis://localhost:6379/0", alias="REDIS_URL")

    secret_key: str = Field(..., alias="SECRET_KEY")
    jwt_algorithm: str = Field("HS256", alias="ALGORITHM")
    access_token_expire_minutes: int = Field(30, alias="ACCESS_TOKEN_EXPIRE_MINUTES")
    refresh_token_expire_minutes: int = Field(60 * 24 * 3, alias="REFRESH_TOKEN_EXPIRE_MINUTES")

    allowed_origins: List[str] = Field(
        default_factory=lambda: ["http://localhost", "http://localhost:3000", "http://localhost:8000"],
        alias="ALLOWED_ORIGINS",
    )

    cache_default_ttl: int = Field(60, alias="CACHE_DEFAULT_TTL")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        populate_by_name = True

    @field_validator("allowed_origins", mode="before")
    @classmethod
    def _parse_origins(cls, value: List[str] | str) -> List[str]:
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance."""

    return Settings()


settings = get_settings()
