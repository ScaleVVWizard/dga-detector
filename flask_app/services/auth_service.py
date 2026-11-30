from __future__ import annotations

import logging

from werkzeug.security import check_password_hash, generate_password_hash

from domain.repositories import UserRepository

logger = logging.getLogger(__name__)


class AuthService:
    def __init__(self, users: UserRepository) -> None:
        self._users = users

    def register(self, username: str, password: str) -> None:
        if self._users.get_by_username(username) is not None:
            raise ValueError("username_taken")
        self._users.create(username, generate_password_hash(password))
        logger.info("user registered username=%s", username)

    def authenticate(self, username: str, password: str) -> bool:
        user = self._users.get_by_username(username)
        if user is None or not check_password_hash(user.hashed_password, password):
            logger.warning("login failed username=%s", username)
            return False
        logger.info("login ok username=%s", username)
        return True
