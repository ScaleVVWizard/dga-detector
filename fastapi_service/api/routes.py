from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from fastapi_service.api.schemas import PredictRequest, PredictResponse
from fastapi_service.infrastructure.db.prediction_repo import SqlPredictionRepository
from fastapi_service.infrastructure.db.session import get_session
from fastapi_service.infrastructure.db.user_repo import SqlUserRepository
from fastapi_service.ml.model import DgaModel
from fastapi_service.services.prediction_service import PredictionService

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/model-info")
async def model_info() -> dict[str, object]:
    return DgaModel.info()


@router.post("/predict", response_model=PredictResponse)
async def predict(
    body: PredictRequest,
    session: AsyncSession = Depends(get_session),
) -> PredictResponse:
    users = SqlUserRepository(session)
    if await users.get_by_id(body.user_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "user not found")

    repo = SqlPredictionRepository(session)
    model = DgaModel.load()
    service = PredictionService(repo, model)
    try:
        saved = await service.predict(body.user_id, body.domain)
    except Exception:
        logger.exception("predict failed for user_id=%s", body.user_id)
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "internal error") from None
    return PredictResponse(**saved.prediction)  # type: ignore[arg-type]