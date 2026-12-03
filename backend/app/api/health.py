import logging

from flask import Blueprint, jsonify
from sqlalchemy import text

from app.config import settings
from app.database.db.session import get_session

logger = logging.getLogger(__name__)

bp = Blueprint("health", __name__)


@bp.get("/health")
def health():
    try:
        get_session().execute(text("SELECT 1"))
    except Exception:
        logger.exception("Health check failed: database unreachable")
        return jsonify({"status": "error", "database": "unreachable"}), 503
    return jsonify({"status": "ok", "database": "ok"}), 200


@bp.get("/api/v1/meta")
def meta():
    return jsonify({"demo_mode": settings.DEMO_MODE}), 200
