from __future__ import annotations

from pydantic import BaseModel, Field


class PredictRequest(BaseModel):
    user_id: int = Field(gt=0)
    domain: str = Field(min_length=1, max_length=253)


class PredictResponse(BaseModel):
    label: str
    score: float
    model_version: str
    top_features: list[str]
