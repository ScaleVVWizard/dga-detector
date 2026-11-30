"""Бизнес-сущности. Не зависят от БД и веб-фреймворков."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass(frozen=True)
class User:
    id: int
    username: str
    hashed_password: str
    created_at: datetime


@dataclass
class Prediction:
    user_id: int
    input_data: dict[str, object]
    prediction: dict[str, object]
    id: int | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))