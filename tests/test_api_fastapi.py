from __future__ import annotations

import os

import pytest

pytestmark = pytest.mark.skipif(
    not os.environ.get("RUN_INTEGRATION"),
    reason="set RUN_INTEGRATION=1 with a running postgres to run",
)


def test_health() -> None:
    from fastapi.testclient import TestClient

    from fastapi_service.api.main import app

    with TestClient(app) as client:
        r = client.get("/health")
        assert r.status_code == 200
        assert r.json() == {"status": "ok"}


def test_model_info() -> None:
    from fastapi.testclient import TestClient

    from fastapi_service.api.main import app

    with TestClient(app) as client:
        r = client.get("/model-info")
        assert r.status_code == 200
        body = r.json()
        assert body["name"] == "dga-detector"
        assert "features" in body
