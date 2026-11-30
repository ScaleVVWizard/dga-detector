from __future__ import annotations

import csv
import io
import logging
import os

import httpx
from flask import Blueprint, Response, flash, redirect, render_template, url_for
from flask_login import current_user, login_required, login_user, logout_user
from flask_login.mixins import UserMixin
from werkzeug.wrappers import Response as WerkzeugResponse

from flask_app.infrastructure.db.prediction_repo import SqlPredictionRepository
from flask_app.infrastructure.db.user_repo import SqlUserRepository
from flask_app.services.auth_service import AuthService
from flask_app.services.history_service import HistoryService
from flask_app.web.forms import BatchForm, LoginForm, PredictForm, RegisterForm

logger = logging.getLogger(__name__)
bp = Blueprint("main", __name__)

ML_API_URL = os.environ.get("ML_API_URL", "http://fastapi:8000")


class _FlaskUser(UserMixin):
    def __init__(self, user_id: int, username: str) -> None:
        self.id = user_id
        self.username = username

    def get_id(self) -> str:
        return str(self.id)


def _error_result(domain: str) -> dict[str, object]:
    return {"domain": domain, "label": "error", "score": 0, "top_features": []}


@bp.get("/")
def index() -> str:
    stats = {"total": 0, "dga": 0, "legit": 0}
    recent = []
    if current_user.is_authenticated:
        service = HistoryService(SqlPredictionRepository())
        stats = service.get_stats(int(current_user.get_id()))
        recent = service.list_for_user(int(current_user.get_id()), limit=3)
    return render_template("index.html", stats=stats, recent=recent)


@bp.route("/register", methods=["GET", "POST"])
def register() -> str | WerkzeugResponse:
    form = RegisterForm()
    if form.validate_on_submit():
        service = AuthService(SqlUserRepository())
        try:
            service.register(form.username.data, form.password.data)
        except ValueError:
            flash("Username is already taken", "danger")
            return render_template("register.html", form=form)
        flash("Registered, please log in", "success")
        return redirect(url_for("main.login"))
    return render_template("register.html", form=form)


@bp.route("/login", methods=["GET", "POST"])
def login() -> str | WerkzeugResponse:
    form = LoginForm()
    if form.validate_on_submit():
        service = AuthService(SqlUserRepository())
        if service.authenticate(form.username.data, form.password.data):
            user = SqlUserRepository().get_by_username(form.username.data)
            if user is not None:
                login_user(_FlaskUser(user.id, user.username))
            return redirect(url_for("main.index"))
        flash("Invalid credentials", "danger")
    return render_template("login.html", form=form)


@bp.post("/logout")
@login_required
def logout() -> WerkzeugResponse:
    logout_user()
    return redirect(url_for("main.index"))


@bp.route("/predict", methods=["GET", "POST"])
@login_required
def predict() -> str:
    form = PredictForm()
    result: dict[str, object] | None = None
    if form.validate_on_submit():
        try:
            response = httpx.post(
                f"{ML_API_URL}/predict",
                json={"user_id": int(current_user.get_id()), "domain": form.domain.data},
                timeout=10.0,
            )
            response.raise_for_status()
            result = response.json()
            logger.info("predict ok user_id=%s domain=%s", current_user.get_id(), form.domain.data)
        except httpx.HTTPError:
            logger.exception("ML API request failed")
            flash("ML API is unavailable, try again later", "danger")
    return render_template("predict.html", form=form, result=result)


@bp.route("/batch", methods=["GET", "POST"])
@login_required
def batch_predict() -> str:
    form = BatchForm()
    results: list[dict[str, object]] = []
    if form.validate_on_submit():
        file = form.file.data
        content = file.read().decode("utf-8")
        domains = [line.strip() for line in content.splitlines() if line.strip()][:50]

        for domain in domains:
            try:
                response = httpx.post(
                    f"{ML_API_URL}/predict",
                    json={"user_id": int(current_user.get_id()), "domain": domain},
                    timeout=5.0,
                )
                if response.status_code == 200:
                    results.append({"domain": domain, **response.json()})
                else:
                    results.append(_error_result(domain))
            except httpx.HTTPError:
                logger.exception("ML API request failed for domain=%s", domain)
                results.append(_error_result(domain))

    return render_template("batch.html", form=form, results=results)


@bp.get("/history")
@login_required
def history() -> str:
    service = HistoryService(SqlPredictionRepository())
    items = service.list_for_user(int(current_user.get_id()))
    return render_template("history.html", items=items)


@bp.get("/history/export")
@login_required
def export_history() -> Response:
    service = HistoryService(SqlPredictionRepository())
    items = service.list_for_user(int(current_user.get_id()), limit=1000)

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Domain", "Label", "Score", "Date"])

    for item in items:
        writer.writerow(
            [
                item.input_data.get("domain", ""),
                item.prediction.get("label", ""),
                item.prediction.get("score", ""),
                item.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            ]
        )

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-disposition": "attachment; filename=my_dga_history.csv"},
    )
