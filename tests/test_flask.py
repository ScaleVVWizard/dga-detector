from __future__ import annotations

import os

import pytest

pytestmark = pytest.mark.skipif(
    not os.environ.get("RUN_INTEGRATION"),
    reason="set RUN_INTEGRATION=1 with a running postgres to run",
)


def test_register_login_flow() -> None:
    from flask_app.web.app import create_app

    app = create_app()
    app.config["WTF_CSRF_ENABLED"] = False
    client = app.test_client()

    r = client.get("/")
    assert r.status_code == 200

    r = client.post(
        "/register",
        data={"username": "tester", "password": "secret123"},
        follow_redirects=True,
    )
    assert r.status_code == 200
