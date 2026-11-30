from __future__ import annotations

import logging
import os

from flask import Flask
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect

from flask_app.infrastructure.db.models import UserModel, db
from flask_app.web.routes import _FlaskUser, bp


def create_app() -> Flask:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    app = Flask(__name__, template_folder="templates")
    app.config.update(
        SECRET_KEY=os.environ["SECRET_KEY"],
        SQLALCHEMY_DATABASE_URI=os.environ["FLASK_DATABASE_URL"],
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    db.init_app(app)
    CSRFProtect(app)  # <-- Добавили инициализацию защиты от CSRF

    login_manager = LoginManager(app)
    login_manager.login_view = "main.login"
    login_manager.login_message_category = "warning"

    @login_manager.user_loader
    def load_user(user_id: str) -> _FlaskUser | None:
        row = db.session.get(UserModel, int(user_id))
        if row is None:
            return None
        return _FlaskUser(row.id, row.username)

    app.register_blueprint(bp)
    logging.getLogger(__name__).info("Flask app initialised")
    return app


app = create_app()
