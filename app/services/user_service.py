"""User service providing higher level operations."""

from typing import Sequence

from sqlalchemy import Select, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.db.models.user import User
from app.schemas.common import PaginationParams
from app.schemas.user import UserCreate, UserUpdate


class UserService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_user(self, payload: UserCreate) -> User:
        user = User(
            email=payload.email.lower(),
            full_name=payload.full_name,
            password_hash=get_password_hash(payload.password),
            role=payload.role,
            timezone=payload.timezone,
        )
        self.session.add(user)
        await self.session.flush()
        return user

    async def get_by_email(self, email: str) -> User | None:
        stmt: Select[tuple[User]] = select(User).where(User.email == email.lower(), User.is_active.is_(True))
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_id(self, user_id: str) -> User | None:
        return await self.session.get(User, user_id)

    async def list_users(self, params: PaginationParams) -> tuple[Sequence[User], int]:
        stmt = select(User).where(User.is_active.is_(True)).offset(params.offset).limit(params.size)
        result = await self.session.execute(stmt)
        users = result.scalars().all()

        total_stmt = select(func.count()).select_from(select(User.id).where(User.is_active.is_(True)).subquery())
        total = (await self.session.execute(total_stmt)).scalar_one() or 0
        return users, total

    async def update_user(self, user: User, payload: UserUpdate) -> User:
        data = payload.model_dump(exclude_none=True)
        if not data:
            return user
        await self.session.execute(update(User).where(User.id == user.id).values(**data))
        await self.session.flush()
        await self.session.refresh(user)
        return user

    async def set_last_login(self, user: User) -> None:
        await self.session.execute(update(User).where(User.id == user.id).values(last_login_at=func.now()))
        await self.session.flush()
