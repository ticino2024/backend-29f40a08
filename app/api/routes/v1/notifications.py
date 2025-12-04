"""Notification endpoints, including WebSocket streaming."""

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_notification_manager, pagination_params, require_roles
from app.core.security import UserRole, decode_token
from app.db.models.user import User
from app.schemas.common import PaginatedResponse, PaginationParams
from app.schemas.notification import NotificationCreate, NotificationResponse
from app.services.notification_service import NotificationService
from app.utils.notifications import NotificationManager

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("", response_model=PaginatedResponse[NotificationResponse])
async def list_notifications(
    params: PaginationParams = Depends(pagination_params),
    current_user: User = Depends(require_roles()),
    session: AsyncSession = Depends(get_db),
):
    service = NotificationService(session)
    notifications, total = await service.list_notifications(current_user.id, params)
    return PaginatedResponse[NotificationResponse].from_results(
        [NotificationResponse.model_validate(n) for n in notifications], total, params
    )


@router.post("", response_model=NotificationResponse, status_code=201)
async def create_notification(
    payload: NotificationCreate,
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER)),
    session: AsyncSession = Depends(get_db),
) -> NotificationResponse:
    service = NotificationService(session)
    notification = await service.create_notification(payload)
    return NotificationResponse.model_validate(notification)


@router.post("/{notification_id}/read", response_model=NotificationResponse)
async def mark_notification_read(
    notification_id: str,
    current_user: User = Depends(require_roles()),
    session: AsyncSession = Depends(get_db),
) -> NotificationResponse:
    service = NotificationService(session)
    notification = await service.mark_read(notification_id, current_user.id)
    return NotificationResponse.model_validate(notification)


@router.websocket("/ws")
async def notifications_socket(
    websocket: WebSocket,
    token: str,
    session: AsyncSession = Depends(get_db),
    manager: NotificationManager = Depends(get_notification_manager),
) -> None:
    payload = decode_token(token)
    user = await session.get(User, payload.sub)
    if not user:
        await websocket.close()
        return

    await manager.connect(user.id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(user.id, websocket)
