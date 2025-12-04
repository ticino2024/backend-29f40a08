"""Task endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, pagination_params, require_roles
from app.db.models.user import User
from app.schemas.common import PaginatedResponse, PaginationParams
from app.schemas.task import CommentCreate, CommentResponse, TaskCreate, TaskResponse, TaskUpdate
from app.services.task_service import TaskService

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskResponse, status_code=201)
async def create_task(
    payload: TaskCreate,
    session: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles()),
) -> TaskResponse:
    service = TaskService(session)
    task = await service.create_task(payload)
    task_with_relations = await service.get_task(task.id)
    return TaskResponse.model_validate(task_with_relations)


@router.get("/boards/{board_id}", response_model=PaginatedResponse[TaskResponse])
async def list_tasks(
    board_id: str,
    params: PaginationParams = Depends(pagination_params),
    session: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles()),
):
    service = TaskService(session)
    tasks, total = await service.list_tasks(board_id, params)
    return PaginatedResponse[TaskResponse].from_results(
        [TaskResponse.model_validate(task) for task in tasks], total, params
    )


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: str,
    session: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles()),
) -> TaskResponse:
    service = TaskService(session)
    task = await service.get_task(task_id)
    return TaskResponse.model_validate(task)


@router.patch("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: str,
    payload: TaskUpdate,
    session: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles()),
) -> TaskResponse:
    service = TaskService(session)
    task = await service.update_task(task_id, payload)
    return TaskResponse.model_validate(task)


@router.post("/{task_id}/comments", response_model=CommentResponse)
async def add_comment(
    task_id: str,
    payload: CommentCreate,
    current_user: User = Depends(require_roles()),
    session: AsyncSession = Depends(get_db),
) -> CommentResponse:
    service = TaskService(session)
    comment = await service.add_comment(task_id, payload, current_user.id)
    return CommentResponse.model_validate(comment)
