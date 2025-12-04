"""User endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, pagination_params, require_roles
from app.core.security import UserRole
from app.db.models.user import User
from app.schemas.common import PaginatedResponse, PaginationParams
from app.schemas.user import MeResponse, UserResponse, UserUpdate
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=MeResponse)
async def read_me(current_user: User = Depends(require_roles())) -> MeResponse:
    return MeResponse.model_validate(current_user)


@router.patch("/me", response_model=MeResponse)
async def update_me(
    payload: UserUpdate,
    current_user: User = Depends(require_roles()),
    session: AsyncSession = Depends(get_db),
) -> MeResponse:
    service = UserService(session)
    user = await service.update_user(current_user, payload)
    return MeResponse.model_validate(user)


@router.get("", response_model=PaginatedResponse[UserResponse])
async def list_users(
    params: PaginationParams = Depends(pagination_params),
    session: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER)),
):
    service = UserService(session)
    items, total = await service.list_users(params)
    return PaginatedResponse[UserResponse].from_results(
        [UserResponse.model_validate(u) for u in items], total, params
    )


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: str,
    session: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER)),
) -> UserResponse:
    service = UserService(session)
    user = await service.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return UserResponse.model_validate(user)
