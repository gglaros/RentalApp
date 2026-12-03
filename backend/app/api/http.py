from functools import wraps

from flask import request
from marshmallow import Schema

from app.common.exceptions import BadRequestError

DEFAULT_PAGE_SIZE = 50
MAX_PAGE_SIZE = 100


def _non_negative_int(name: str, default: int) -> int:
    raw = request.args.get(name)
    if raw in (None, ""):
        return default
    try:
        value = int(raw)
    except ValueError:
        raise BadRequestError(f"Query parameter '{name}' must be an integer")
    if value < 0:
        raise BadRequestError(f"Query parameter '{name}' must be >= 0")
    return value


def page_args() -> dict:
    limit = _non_negative_int("limit", DEFAULT_PAGE_SIZE)
    if not 1 <= limit <= MAX_PAGE_SIZE:
        raise BadRequestError(f"Query parameter 'limit' must be between 1 and {MAX_PAGE_SIZE}")
    return {"limit": limit, "offset": _non_negative_int("offset", 0)}


def use_schema(schema_class: type[Schema]):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            content_type = request.content_type or ""

            if content_type.startswith("multipart/form-data"):
                data = request.form.to_dict()
            else:
                data = request.get_json(silent=True) or {}
            payload = schema_class().load(data)
            return f(*args, payload=payload, **kwargs)

        return wrapper

    return decorator
