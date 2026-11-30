from __future__ import annotations

from sqlalchemy import func

from domain.entities import Prediction
from flask_app.infrastructure.db.models import PredictionModel, db


class SqlPredictionRepository:
    def list_by_user(self, user_id: int, limit: int = 50) -> list[Prediction]:
        rows = (
            db.session.execute(
                db.select(PredictionModel)
                .where(PredictionModel.user_id == user_id)
                .order_by(PredictionModel.created_at.desc())
                .limit(limit)
            )
            .scalars()
            .all()
        )
        return [_to_entity(r) for r in rows]

    def get_stats(self, user_id: int) -> dict[str, int]:
        total = (
            db.session.execute(
                db.select(func.count(PredictionModel.id)).where(PredictionModel.user_id == user_id)
            ).scalar()
            or 0
        )

        # Извлекаем предсказания и считаем DGA в Python (надежно для JSONB)
        rows = (
            db.session.execute(
                db.select(PredictionModel.prediction).where(PredictionModel.user_id == user_id)
            )
            .scalars()
            .all()
        )

        dga_count = sum(1 for row in rows if row.get("label") == "dga")

        return {"total": total, "dga": dga_count, "legit": total - dga_count}


def _to_entity(row: PredictionModel) -> Prediction:
    return Prediction(
        id=row.id,
        user_id=row.user_id,
        input_data=row.input_data,
        prediction=row.prediction,
        created_at=row.created_at,
    )
