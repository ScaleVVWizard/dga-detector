"""Абстракции репозиториев (Protocol). Внутренние слои не знают о БД."""

from __future__ import annotations

from typing import Protocol

from domain.entities import Prediction, User


class UserRepository(Protocol):
    def get_by_username(self, username: str) -> User | None: ...
    def get_by_id(self, user_id: int) -> User | None: ...
    def create(self, username: str, hashed_password: str) -> User: ...


class PredictionRepository(Protocol):
    async def save(self, prediction: Prediction) -> Prediction: ...
    async def list_by_user(self, user_id: int, limit: int = 50) -> list[Prediction]: ...
