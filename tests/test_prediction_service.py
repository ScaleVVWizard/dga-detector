from __future__ import annotations

import pytest

from domain.entities import Prediction
from fastapi_service.services.prediction_service import PredictionService


class InMemoryPredictionRepository:
    def __init__(self) -> None:
        self.saved: list[Prediction] = []

    async def save(self, prediction: Prediction) -> Prediction:
        saved = Prediction(
            id=len(self.saved) + 1,
            user_id=prediction.user_id,
            input_data=prediction.input_data,
            prediction=prediction.prediction,
        )
        self.saved.append(saved)
        return saved

    async def list_by_user(self, user_id: int, limit: int = 50) -> list[Prediction]:
        return [p for p in self.saved if p.user_id == user_id][:limit]


class FakeModel:
    def predict(self, features: dict[str, float]) -> tuple[str, float, list[str]]:
        # Возвращаем три значения, как настоящая модель
        label = "dga" if features["entropy"] > 3.0 else "legit"
        return (label, 0.91, ["entropy", "digit_ratio"])


@pytest.mark.asyncio
async def test_predict_saves_domain_and_features() -> None:
    repo = InMemoryPredictionRepository()
    service = PredictionService(repo, FakeModel())  # type: ignore[arg-type]
    result = await service.predict(1, "xk3j9f2q8z1m.com")
    assert result.id == 1
    assert repo.saved[0].input_data["domain"] == "xk3j9f2q8z1m.com"
    assert "entropy" in repo.saved[0].input_data
    assert repo.saved[0].prediction["label"] == "dga"


@pytest.mark.asyncio
async def test_predict_legit_domain() -> None:
    repo = InMemoryPredictionRepository()
    service = PredictionService(repo, FakeModel())  # type: ignore[arg-type]
    result = await service.predict(2, "google.com")
    assert result.prediction["label"] == "legit"
    assert result.user_id == 2
