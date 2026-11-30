"""Загрузка и инференс модели DGA-детектора."""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any

import joblib
import numpy as np

from fastapi_service.ml.features import FEATURE_NAMES, extract_features

logger = logging.getLogger(__name__)

_DEFAULT_MODEL_PATH = os.environ.get(
    "MODEL_PATH", "fastapi_service/ml/artifacts/dga_model.joblib"
)
_DEFAULT_INFO_PATH = os.environ.get(
    "MODEL_INFO_PATH", "fastapi_service/ml/artifacts/model_info.json"
)


class DgaModel:
    def __init__(self, pipeline: Any, info: dict[str, object]) -> None:
        self._pipeline = pipeline
        self._info = info

    @classmethod
    def load(
        cls,
        model_path: str | Path = _DEFAULT_MODEL_PATH,
        info_path: str | Path = _DEFAULT_INFO_PATH,
    ) -> DgaModel:
        p = Path(model_path)
        if not p.exists():
            raise FileNotFoundError(
                f"model not found at {p}. Run `python -m scripts.train` first."
            )
        pipeline = joblib.load(p)
        info: dict[str, object] = {
            "name": "dga-detector",
            "version": "1.0.0",
            "features": list(FEATURE_NAMES),
        }
        ip = Path(info_path)
        if ip.exists():
            info = json.loads(ip.read_text(encoding="utf-8"))
        logger.info("model loaded from %s (version=%s)", p, info.get("version"))
        return cls(pipeline, info)

    @staticmethod
    def info() -> dict[str, object]:
        return {
            "name": "dga-detector",
            "version": "1.0.0",
            "features": list(FEATURE_NAMES),
            "labels": ["legit", "dga"],
        }

    def predict(self, features: dict[str, float]) -> tuple[str, float, list[str]]:
        x = np.array([[features[name] for name in FEATURE_NAMES]], dtype=float)
        proba = float(self._pipeline.predict_proba(x)[0, 1])
        label = "dga" if proba >= 0.5 else "legit"
        
        top_features: list[str] = []
        if label == "dga":
            importances = self._pipeline.named_steps["clf"].feature_importances_
            indices = np.argsort(importances)[-3:][::-1]
            top_features = [FEATURE_NAMES[i] for i in indices]

        return label, round(proba, 4), top_features