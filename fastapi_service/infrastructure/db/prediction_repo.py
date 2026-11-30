from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from domain.entities import Prediction
from fastapi_service.infrastructure.db.models import PredictionModel


class SqlPredictionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._s = session

    async def save(self, prediction: Prediction) -> Prediction:
        row = PredictionModel(
            user_id=prediction.user_id,
            input_data=prediction.input_data,
            prediction=prediction.prediction,
        )
        self._s.add(row)
        await self._s.commit()
        await self._s.refresh(row)
        return _to_entity(row)

    async def list_by_user(self, user_id: int, limit: int = 50) -> list[Prediction]:
        stmt = (
            select(PredictionModel)
            .where(PredictionModel.user_id == user_id)
            .order_by(PredictionModel.created_at.desc())
            .limit(limit)
        )
        rows = (await self._s.execute(stmt)).scalars().all()
        return [_to_entity(r) for r in rows]


def _to_entity(row: PredictionModel) -> Prediction:
    return Prediction(
        id=row.id,
        user_id=row.user_id,
        input_data=row.input_data,
        prediction=row.prediction,
        created_at=row.created_at,
    )
