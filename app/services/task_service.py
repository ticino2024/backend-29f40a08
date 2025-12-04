"""Task management service layer."""

from typing import Sequence

from fastapi import HTTPException, status
from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models.board import Board, BoardColumn
from app.db.models.task import Comment, Task
from app.db.models.user import User
from app.schemas.common import PaginationParams
from app.schemas.task import CommentCreate, TaskCreate, TaskUpdate


class TaskService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def ensure_board(self, board_id: str) -> Board:
        board = await self.session.get(Board, board_id)
        if not board:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Board not found")
        return board

    async def ensure_user(self, user_id: str | None) -> User | None:
        if not user_id:
            return None
        user = await self.session.get(User, user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignee not found")
        return user

    async def ensure_column(self, column_id: str | None, board_id: str | None = None) -> BoardColumn | None:
        if not column_id:
            return None
        column = await self.session.get(BoardColumn, column_id)
        if not column:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Column not found")
        if board_id and column.board_id != board_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Column not in board")
        return column

    async def create_task(self, payload: TaskCreate) -> Task:
        await self.ensure_board(payload.board_id)
        await self.ensure_user(payload.assignee_id)
        await self.ensure_column(payload.column_id, payload.board_id)
        task = Task(**payload.model_dump())
        self.session.add(task)
        await self.session.flush()
        await self.session.refresh(task)
        return task

    async def get_task(self, task_id: str) -> Task:
        stmt = select(Task).options(selectinload(Task.comments)).where(Task.id == task_id)
        result = await self.session.execute(stmt)
        task = result.scalars().first()
        if not task:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
        return task

    async def list_tasks(self, board_id: str, params: PaginationParams) -> tuple[Sequence[Task], int]:
        await self.ensure_board(board_id)
        stmt: Select[tuple[Task]] = (
            select(Task)
            .options(selectinload(Task.comments))
            .where(Task.board_id == board_id)
            .offset(params.offset)
            .limit(params.size)
        )
        result = await self.session.execute(stmt)
        tasks = result.scalars().unique().all()

        total_stmt = select(func.count()).select_from(select(Task.id).where(Task.board_id == board_id).subquery())
        total = (await self.session.execute(total_stmt)).scalar_one() or 0
        return tasks, total

    async def update_task(self, task_id: str, payload: TaskUpdate) -> Task:
        task = await self.get_task(task_id)
        data = payload.model_dump(exclude_unset=True)
        if "assignee_id" in data:
            await self.ensure_user(data["assignee_id"])
        if "column_id" in data:
            await self.ensure_column(data["column_id"], board_id=task.board_id)

        for key, value in data.items():
            setattr(task, key, value)
        await self.session.flush()
        await self.session.refresh(task)
        return task

    async def add_comment(self, task_id: str, payload: CommentCreate, author_id: str | None) -> Comment:
        task = await self.get_task(task_id)
        comment = Comment(task_id=task.id, author_id=author_id, content=payload.content)
        self.session.add(comment)
        await self.session.flush()
        await self.session.refresh(comment)
        return comment
