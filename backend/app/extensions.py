import logging

from flask import jsonify, request
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from app.config import settings

logger = logging.getLogger("app.security")


def _log_breach(limit) -> None:
    logger.warning(
        "Rate limit hit: %s -> %s %s (%s)",
        get_remote_address(),
        request.method,
        request.path,
        limit.limit,
    )


def ip_and_email() -> str:
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    return f"{get_remote_address()}|{email}"


limiter = Limiter(
    key_func=get_remote_address,
    storage_uri=settings.RATELIMIT_STORAGE_URI,
    headers_enabled=True,
    on_breach=_log_breach,
)


def init_limiter(app) -> None:
    limiter.init_app(app)

    @app.errorhandler(429)
    def handle_rate_limited(e):
        return jsonify({"error": "Too many attempts, please try again later."}), 429
