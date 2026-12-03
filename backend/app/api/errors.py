import logging

from flask import jsonify
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import HTTPException, RequestEntityTooLarge

from app.common.exceptions import (
    BadRequestError,
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnauthorizedError,
)
from app.common.integrity import translate_integrity_error

logger = logging.getLogger(__name__)

_DOMAIN_ERRORS = {
    BadRequestError: 400,
    UnauthorizedError: 401,
    ForbiddenError: 403,
    NotFoundError: 404,
    ConflictError: 409,
}

_HTTP_MESSAGES = {
    400: "Invalid request – check your parameters",
    404: "Resource not found",
    405: "Method not allowed for this endpoint",
}


def _error(message: str, status: int):
    return jsonify({"error": message}), status


def register_error_handlers(app):
    for exc_class, status in _DOMAIN_ERRORS.items():
        app.register_error_handler(exc_class, lambda e, s=status: _error(str(e), s))

    @app.errorhandler(ValidationError)
    def handle_validation(e):
        return jsonify({"errors": e.messages}), 400

    @app.errorhandler(IntegrityError)
    def handle_integrity(e):
        logger.debug("IntegrityError: %r", e)
        domain = translate_integrity_error(e)
        return _error(str(domain), _DOMAIN_ERRORS.get(type(domain), 409))

    @app.errorhandler(RequestEntityTooLarge)
    def handle_too_large(e):
        limit_mb = app.config["MAX_CONTENT_LENGTH"] // (1024 * 1024)
        return _error(f"Upload too large (max {limit_mb}MB per request)", 413)

    @app.errorhandler(HTTPException)
    def handle_http(e):
        return _error(_HTTP_MESSAGES.get(e.code, e.description), e.code)

    @app.errorhandler(Exception)
    def handle_unexpected(e):
        logger.exception("Unhandled error")
        return _error("Internal server error", 500)
