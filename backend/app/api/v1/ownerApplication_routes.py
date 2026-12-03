from flask import Blueprint, jsonify

from app.api.schemas.owner_application import OwnerApplicationOutSchema
from app.auth.decorators import require_auth
from app.database.db.session import session_scope
from app.database.models.users import Role
from app.services.owner_service import OwnerService

bp = Blueprint("ownerApps", __name__)


@bp.post("/create/<int:prop_id>")
@require_auth(Role.OWNER)
def create_owner_application(prop_id: int, userAuth):
    with session_scope():
        owner_app = OwnerService().create_owner_application(userAuth, prop_id)
        return jsonify(OwnerApplicationOutSchema().dump(owner_app)), 201


@bp.delete("/delete/<int:app_id>")
@require_auth(Role.OWNER, Role.ADMIN)
def delete_owner_application(app_id: int, userAuth):
    with session_scope():
        owner_app = OwnerService().delete_owner_application(app_id, userAuth)
        return (
            jsonify(
                {
                    "owner_application_deleted": True,
                    "owner_id": owner_app.owner_id,
                    "application_id": owner_app.id,
                }
            ),
            202,
        )
