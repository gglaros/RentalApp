from flask import Blueprint, jsonify

from app.api.http import page_args, use_schema
from app.api.schemas import profile_schema_for
from app.api.schemas.owner_application import OwnerApplicationOutSchema, OwnerApplicationUpdateSchema
from app.api.schemas.properties import ImageReviewSchema, PendingImageSchema
from app.api.schemas.users import UserOutSchema
from app.auth.decorators import require_auth
from app.database.db.session import session_scope
from app.database.models.users import Role
from app.services.owner_service import OwnerService
from app.services.properties_service import PropertiesService
from app.services.users_service import UsersService

bp = Blueprint("admin", __name__)


@bp.get("/<int:user_id>")
@require_auth(Role.ADMIN)
def get_user(user_id: int):
    service = UsersService()
    user = service.get_profile(service.get(user_id))
    return jsonify(profile_schema_for(user).dump(user))


@bp.get("/users")
@require_auth(Role.ADMIN)
def list_users():
    return jsonify(UserOutSchema(many=True).dump(UsersService().list_all(**page_args())))


@bp.delete("/user/delete/<int:user_id>")
@require_auth(Role.ADMIN)
def delete_user(user_id: int, userAuth):
    with session_scope():
        user = UsersService().delete(userAuth, user_id)
        return jsonify({"user_deleted": True, "user_email": user.email}), 202


@bp.patch("/change/status/<int:app_id>")
@require_auth(Role.ADMIN)
@use_schema(OwnerApplicationUpdateSchema)
def update_owner_application_status(payload, app_id: int, userAuth):
    with session_scope():
        owner_app = OwnerService().review_owner_application(app_id, payload["status"], userAuth)
        return jsonify(OwnerApplicationOutSchema().dump(owner_app)), 200


@bp.get("/all/ownerApps")
@require_auth(Role.ADMIN)
def list_owner_applications():
    owner_apps = OwnerService().list_owner_applications(**page_args())
    return jsonify(OwnerApplicationOutSchema(many=True).dump(owner_apps)), 200


@bp.get("/images/pending")
@require_auth(Role.ADMIN)
def list_pending_images():
    images = PropertiesService().list_pending_images()
    return jsonify(PendingImageSchema(many=True).dump(images)), 200


@bp.patch("/images/<int:image_id>")
@require_auth(Role.ADMIN)
@use_schema(ImageReviewSchema)
def review_image(payload, image_id: int, userAuth):
    with session_scope():
        result = PropertiesService().review_image(image_id, payload["status"], userAuth)
        return jsonify(result), 200
