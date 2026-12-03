from flask import Blueprint, jsonify

from app.api.http import page_args
from app.api.schemas.tenant_application import TenantApplicationOutSchema
from app.api.schemas.tenant_schema import TenantSchema
from app.auth.decorators import require_auth
from app.database.db.session import session_scope
from app.database.models.users import Role
from app.services.tenant_service import TenantService
from app.services.users_service import UsersService

bp = Blueprint("tenants", __name__)


@bp.get("/all")
@require_auth(Role.ADMIN)
def get_all_tenants():
    return jsonify(TenantSchema(many=True).dump(UsersService().list_by_role(Role.TENANT, **page_args()))), 200


@bp.post("/create/app/prop/<int:prop_id>")
@require_auth(Role.TENANT)
def create_tenant_application(prop_id: int, userAuth):
    with session_scope():
        tenant_app = TenantService().apply(userAuth, prop_id)
        return jsonify(TenantApplicationOutSchema().dump(tenant_app)), 201


@bp.get("/my/applications")
@require_auth(Role.TENANT)
def get_my_tenant_applications(userAuth):
    tenant_apps = TenantService().my_applications(userAuth, **page_args())
    return jsonify(TenantApplicationOutSchema(many=True).dump(tenant_apps)), 200


@bp.delete("/applications/<int:app_id>")
@require_auth(Role.TENANT, Role.ADMIN)
def cancel_tenant_application(app_id: int, userAuth):
    with session_scope():
        TenantService().cancel(app_id, userAuth)
        return jsonify({"tenant_application_deleted": True, "application_id": app_id}), 200
