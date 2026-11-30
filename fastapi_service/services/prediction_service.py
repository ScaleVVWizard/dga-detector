from __future__ import annotations

import logging

from domain.entities import Prediction
from domain.repositories import PredictionRepository
from fastapi_service.ml.features import extract_features
from fastapi_service.ml.model import DgaModel

logger = logging.getLogger(__name__)


class PredictionService:
    def __init__(self, repo: PredictionRepository, model: DgaModel) -> None:
        self._repo = repo
        self._model = model

    async def predict(self, user_id: int, domain: str) -> Prediction:
        features = extract_features(domain)
        label, score, top_features = self._model.predict(features)
        
        prediction = Prediction(
            user_id=user_id,
            input_data={"domain": domain, **features},
            prediction={
                "label": label, 
                "score": score, 
                "model_version": "1.0.0",
                "top_features": top_features,
            },
        )
        saved = await self._repo.save(prediction)
        logger.info("prediction saved id=%s user_id=%s label=%s", saved.id, user_id, label)
        return saved