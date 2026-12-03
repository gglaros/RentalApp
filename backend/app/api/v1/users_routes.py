from flask import Blueprint, jsonify, request

from app.api.http import use_schema
from app.api.schemas import profile_schema_for
from app.api.schemas.users import (
    DemoLoginSchema,
    UserCreateSchema,
    UserLoginSchema,
    UserOutSchema,
    UserUpdateSchema,
)
from app.auth.decorators import bearer_token, require_auth
from app.config import settings
from app.database.db.session import session_scope
from app.extensions import ip_and_email, limiter
from app.services.auth_service import AuthService
from app.services.users_service import UsersService

bp = Blueprint("users", __name__)


@bp.post("/")
@limiter.limit(lambda: settings.SIGNUP_RATE_LIMIT)
@use_schema(UserCreateSchema)
def sign_up(payload):
    with session_scope():
        user = UsersService().sign_up(**payload)
        return jsonify({"user": UserOutSchema().dump(user)}), 201


@bp.post("/login")
@limiter.limit(
    lambda: settings.LOGIN_RATE_LIMIT,
    key_func=ip_and_email,
    deduct_when=lambda response: response.status_code == 401,
)
@use_schema(UserLoginSchema)
def login(payload):
    user, token = AuthService().login(**payload, ip=request.remote_addr)
    user = UsersService().get_profile(user)
    return jsonify({"user": profile_schema_for(user).dump(user), "token": token}), 200


@bp.post("/demo-login")
@limiter.limit(lambda: settings.DEMO_LOGIN_RATE_LIMIT)
@use_schema(DemoLoginSchema)
def demo_login(payload):
    user, token = AuthService().demo_login(payload["role"], ip=request.remote_addr)
    user = UsersService().get_profile(user)
    return jsonify({"user": profile_schema_for(user).dump(user), "token": token}), 200


@bp.get("/me")
@require_auth()
def get_me(userAuth):
    user = UsersService().get_profile(userAuth)
    return jsonify(profile_schema_for(user).dump(user))


@bp.post("/logout")
@require_auth()
def logout(userAuth):
    with session_scope():
        AuthService().logout(userAuth, bearer_token())
        return jsonify({"message": "Token revoked successfully."}), 200


@bp.put("/edit/<int:user_id>")
@require_auth()
@use_schema(UserUpdateSchema)
def update_user(payload, user_id: int, userAuth):
    with session_scope():
        user = UsersService().update(userAuth, user_id, **payload)
        return jsonify(UserOutSchema().dump(user)), 200
