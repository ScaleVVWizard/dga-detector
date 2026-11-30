from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from domain.entities import User
from fastapi_service.infrastructure.db.models import UserModel


class SqlUserRepository:
    """Async-репозиторий пользователей (для валидации user_id в FastAPI)."""

    def __init__(self, session: AsyncSession) -> None:
        self._s = session

    async def get_by_id(self, user_id: int) -> User | None:
        row = await self._s.get(UserModel, user_id)
        return None if row is None else _to_entity(row)

    async def get_by_username(self, username: str) -> User | None:
        stmt = select(UserModel).where(UserModel.username == username)
        row = (await self._s.execute(stmt)).scalar_one_or_none()
        return None if row is None else _to_entity(row)


def _to_entity(row: UserModel) -> User:
    return User(
        id=row.id,
        username=row.username,
        hashed_password=row.hashed_password,
        created_at=row.created_at,
    )
