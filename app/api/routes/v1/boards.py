"""Board endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, pagination_params, require_roles
from app.core.security import UserRole
from app.db.models.user import User
from app.schemas.board import BoardCreate, BoardResponse, BoardUpdate, ColumnCreate
from app.schemas.common import PaginatedResponse, PaginationParams
from app.services.board_service import BoardService

router = APIRouter(prefix="/boards", tags=["boards"])


@router.post("", response_model=BoardResponse, status_code=201)
async def create_board(
    payload: BoardCreate,
    session: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER)),
) -> BoardResponse:
    service = BoardService(session)
    board = await service.create_board(payload)
    await session.refresh(board, attribute_names=["columns"])
    return BoardResponse.model_validate(board)


@router.get("/teams/{team_id}", response_model=PaginatedResponse[BoardResponse])
async def list_boards(
    team_id: str,
    params: PaginationParams = Depends(pagination_params),
    session: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles()),
):
    service = BoardService(session)
    boards, total = await service.list_boards(team_id, params)
    return PaginatedResponse[BoardResponse].from_results(
        [BoardResponse.model_validate(board) for board in boards], total, params
    )


@router.get("/{board_id}", response_model=BoardResponse)
async def get_board(
    board_id: str,
    session: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles()),
) -> BoardResponse:
    service = BoardService(session)
    board = await service.get_board(board_id)
    await session.refresh(board, attribute_names=["columns"])
    return BoardResponse.model_validate(board)


@router.patch("/{board_id}", response_model=BoardResponse)
async def update_board(
    board_id: str,
    payload: BoardUpdate,
    session: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER)),
) -> BoardResponse:
    service = BoardService(session)
    board = await service.update_board(board_id, payload)
    return BoardResponse.model_validate(board)


@router.post("/{board_id}/columns", response_model=BoardResponse)
async def add_column(
    board_id: str,
    payload: ColumnCreate,
    session: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.MANAGER)),
) -> BoardResponse:
    service = BoardService(session)
    await service.add_column(board_id, payload)
    board = await service.get_board(board_id)
    await session.refresh(board, attribute_names=["columns"])
    return BoardResponse.model_validate(board)
