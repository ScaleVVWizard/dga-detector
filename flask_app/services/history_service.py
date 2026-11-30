from __future__ import annotations

from domain.entities import Prediction
from flask_app.infrastructure.db.prediction_repo import SqlPredictionRepository


class HistoryService:
    def __init__(self, repo: SqlPredictionRepository) -> None:
        self._repo = repo

    def list_for_user(self, user_id: int, limit: int = 50) -> list[Prediction]:
        return self._repo.list_by_user(user_id, limit)

    def get_stats(self, user_id: int) -> dict[str, int]:
        return self._repo.get_stats(user_id)
