"""Обучение модели и сохранение артефакта.

Запуск: `uv run python -m scripts.train`
Результат: fastapi_service/ml/artifacts/dga_model.joblib + model_info.json
"""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from fastapi_service.ml.features import FEATURE_NAMES, extract_features
from fastapi_service.ml.model import DgaModel

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "data" / "dataset.csv"
ARTIFACTS = ROOT / "fastapi_service" / "ml" / "artifacts"
MODEL_PATH = ARTIFACTS / "dga_model.joblib"
INFO_PATH = ARTIFACTS / "model_info.json"


def main() -> None:
    if not DATASET.exists():
        raise SystemExit(f"{DATASET} not found. Run `python -m scripts.build_dataset` first.")
    df = pd.read_csv(DATASET)
    X = pd.DataFrame([extract_features(d) for d in df["domain"]], columns=list(FEATURE_NAMES))
    y = df["label"].astype(int)

    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.15, stratify=y, random_state=42)
    pipe = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("clf", RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)),
        ]
    )
    pipe.fit(X_tr, y_tr)
    proba = pipe.predict_proba(X_te)[:, 1]
    print(classification_report(y_te, pipe.predict(X_te)))
    print("ROC-AUC:", round(roc_auc_score(y_te, proba), 4))

    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipe, MODEL_PATH)
    INFO_PATH.write_text(
        json.dumps(
            {
                "name": "dga-detector",
                "version": "1.0.0",
                "features": list(FEATURE_NAMES),
                "labels": ["legit", "dga"],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    _ = DgaModel.load(MODEL_PATH, INFO_PATH)
    print(f"model saved: {MODEL_PATH}")


if __name__ == "__main__":
    main()
