from __future__ import annotations

from domain.entities import User
from flask_app.infrastructure.db.models import UserModel, db


class SqlUserRepository:
    """Sync-репозиторий пользователей для Flask."""

    def get_by_username(self, username: str) -> User | None:
        row = db.session.execute(
            db.select(UserModel).where(UserModel.username == username)
        ).scalar_one_or_none()
        return None if row is None else _to_entity(row)

    def get_by_id(self, user_id: int) -> User | None:
        row = db.session.get(UserModel, user_id)
        return None if row is None else _to_entity(row)

    def create(self, username: str, hashed_password: str) -> User:
        row = UserModel(username=username, hashed_password=hashed_password)
        db.session.add(row)
        db.session.commit()
        db.session.refresh(row)
        return _to_entity(row)


def _to_entity(row: UserModel) -> User:
    return User(
        id=row.id,
        username=row.username,
        hashed_password=row.hashed_password,
        created_at=row.created_at,
    )
