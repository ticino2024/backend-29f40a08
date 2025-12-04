"""Analytics endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, require_roles
from app.db.models.user import User
from app.schemas.analytics import BoardAnalyticsResponse
from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/boards/{board_id}", response_model=BoardAnalyticsResponse)
async def board_analytics(
    board_id: str,
    _: User = Depends(require_roles()),
    session: AsyncSession = Depends(get_db),
) -> BoardAnalyticsResponse:
    service = AnalyticsService(session)
    return await service.board_summary(board_id)
