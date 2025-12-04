"""FastAPI application entry point."""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.v1 import analytics, auth, boards, health, notifications, tasks, users
from app.core.config import settings
from app.core.logging import configure_logging
from app.utils.cache import redis_client

configure_logging()
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event() -> None:
    try:
        await redis_client.connect(str(settings.redis_url))
    except Exception as exc:  # pragma: no cover - optional dependency
        logger.warning("Redis connection skipped: %s", exc)


@app.on_event("shutdown")
async def shutdown_event() -> None:
    try:
        await redis_client.close()
    except Exception:
        pass


app.include_router(health.router, prefix="/api/v1", tags=["health"])
app.include_router(auth.router, prefix="/api/v1", tags=["auth"])
app.include_router(users.router, prefix="/api/v1", tags=["users"])
app.include_router(boards.router, prefix="/api/v1", tags=["boards"])
app.include_router(tasks.router, prefix="/api/v1", tags=["tasks"])
app.include_router(notifications.router, prefix="/api/v1", tags=["notifications"])
app.include_router(analytics.router, prefix="/api/v1", tags=["analytics"])
