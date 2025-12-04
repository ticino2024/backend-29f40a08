"""Board oriented operations."""

from typing import Sequence

from fastapi import HTTPException, status
from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models.board import Board, BoardColumn
from app.db.models.team import Team
from app.schemas.board import BoardCreate, BoardUpdate, ColumnCreate
from app.schemas.common import PaginationParams


class BoardService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def ensure_team(self, team_id: str) -> Team:
        team = await self.session.get(Team, team_id)
        if not team:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")
        return team

    async def create_board(self, payload: BoardCreate) -> Board:
        await self.ensure_team(payload.team_id)
        board = Board(team_id=payload.team_id, name=payload.name, description=payload.description)
        self.session.add(board)
        await self.session.flush()

        if payload.columns:
            for idx, column in enumerate(payload.columns):
                position = column.position if column.position is not None else idx
                col = BoardColumn(
                    board_id=board.id,
                    name=column.name,
                    position=position,
                    wip_limit=column.wip_limit,
                )
                self.session.add(col)
        await self.session.flush()
        return await self.get_board(board.id)

    async def get_board(self, board_id: str) -> Board:
        stmt = select(Board).options(selectinload(Board.columns)).where(Board.id == board_id)
        result = await self.session.execute(stmt)
        board = result.scalars().first()
        if not board:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Board not found")
        return board

    async def list_boards(self, team_id: str, params: PaginationParams) -> tuple[Sequence[Board], int]:
        await self.ensure_team(team_id)
        stmt: Select[tuple[Board]] = (
            select(Board)
            .options(selectinload(Board.columns))
            .where(Board.team_id == team_id, Board.is_archived.is_(False))
            .offset(params.offset)
            .limit(params.size)
        )
        result = await self.session.execute(stmt)
        boards = result.scalars().unique().all()

        total_stmt = select(func.count()).select_from(
            select(Board.id).where(Board.team_id == team_id, Board.is_archived.is_(False)).subquery()
        )
        total = (await self.session.execute(total_stmt)).scalar_one() or 0
        return boards, total

    async def update_board(self, board_id: str, payload: BoardUpdate) -> Board:
        board = await self.get_board(board_id)
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(board, key, value)
        await self.session.flush()
        return await self.get_board(board_id)

    async def add_column(self, board_id: str, payload: ColumnCreate) -> BoardColumn:
        await self.get_board(board_id)
        column = BoardColumn(
            board_id=board_id,
            name=payload.name,
            position=payload.position,
            wip_limit=payload.wip_limit,
        )
        self.session.add(column)
        await self.session.flush()
        return column
