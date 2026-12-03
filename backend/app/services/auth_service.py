import logging
from datetime import datetime, timezone

from werkzeug.security import check_password_hash, generate_password_hash

from app.auth.token import create_token, decode_token
from app.common.exceptions import NotFoundError, UnauthorizedError
from app.config import settings
from app.database.db.session import get_session
from app.database.models.users import User
from app.repositories.revoked_tokens_repository import RevokedTokensRepository
from app.repositories.users_repository import UsersRepository

logger = logging.getLogger(__name__)

_DUMMY_HASH = generate_password_hash("timing-attack-protection")


class AuthService:
    def __init__(self):
        session = get_session()
        self.users = UsersRepository(session)
        self.revoked = RevokedTokensRepository(session)

    def login(self, email: str, password: str, ip: str | None = None) -> tuple[User, str]:
        user = self.users.get_by_email(email)
        password_ok = check_password_hash(user.password_hash if user else _DUMMY_HASH, password)
        if not user or not user.is_active or not password_ok:
            logger.warning("Failed login for %s from %s", email, ip or "-")
            raise UnauthorizedError("Invalid email or password.")

        logger.info("User %s logged in (%s) from %s", user.id, user.role.value, ip or "-")
        return user, create_token(user_id=user.id, role=user.role.value)

    def demo_login(self, role: str, ip: str | None = None) -> tuple[User, str]:
        from app.demo.accounts import DEMO_ACCOUNTS

        if not settings.DEMO_MODE:
            raise NotFoundError("Resource not found")
        user = self.users.get_by_email(DEMO_ACCOUNTS[role]["email"])
        if not user or not user.is_active:
            raise NotFoundError("Demo data is not loaded yet")
        logger.info("Demo login as %s from %s", role, ip or "-")
        return user, create_token(user_id=user.id, role=user.role.value)

    def logout(self, user: User, token: str) -> None:
        payload = decode_token(token)
        expires_at = datetime.fromtimestamp(payload["exp"], tz=timezone.utc).replace(tzinfo=None)
        self.revoked.add(token, user_id=user.id, expires_at=expires_at)
        if settings.TOKEN_PRUNE_ON_LOGOUT:
            self.revoked.prune_expired()
        logger.info("User %s logged out", user.id)
