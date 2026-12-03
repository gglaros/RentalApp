from flask import Blueprint, jsonify

from app.api.http import page_args, use_schema
from app.api.schemas.owner_requests import RequestsOutSchema
from app.api.schemas.tenant_application import TenantApplicationOutSchema, TenantApplicationUpdateSchema
from app.api.schemas.users import UserOutSchema
from app.auth.decorators import require_auth
from app.database.db.session import session_scope
from app.database.models.users import Role
from app.services.owner_service import OwnerService
from app.services.users_service import UsersService

bp = Blueprint("owners", __name__)


@bp.get("/all")
@require_auth(Role.ADMIN)
def list_owners():
    return jsonify(UserOutSchema(many=True).dump(UsersService().list_by_role(Role.OWNER, **page_args()))), 200


@bp.delete("/delete/<int:owner_id>")
@require_auth()
def delete_user(owner_id: int, userAuth):
    with session_scope():
        user = UsersService().delete(userAuth, owner_id)
        return jsonify({"user_deleted": True, "user_role": user.role.value, "user_id": user.id}), 202


@bp.get("/requests")
@require_auth(Role.OWNER, Role.ADMIN)
def get_requests(userAuth):
    return (
        jsonify(RequestsOutSchema(many=True).dump(OwnerService().list_requests(userAuth, **page_args()))),
        200,
    )


@bp.delete("/delete/request/<int:request_id>")
@require_auth(Role.OWNER, Role.ADMIN)
def delete_request(request_id: int, userAuth):
    with session_scope():
        OwnerService().delete_request(request_id, userAuth)
        return jsonify({"request_deleted": True, "application_id": request_id}), 200


@bp.patch("/change/request/status/<int:tenantApp_id>")
@require_auth(Role.OWNER, Role.ADMIN)
@use_schema(TenantApplicationUpdateSchema)
def change_status(tenantApp_id: int, payload, userAuth):
    with session_scope():
        tenant_app = OwnerService().review_request(tenantApp_id, payload["status"], userAuth)
        return jsonify(TenantApplicationOutSchema().dump(tenant_app)), 200
