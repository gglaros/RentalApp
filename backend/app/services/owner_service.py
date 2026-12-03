import logging

from app.common.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.database.db.session import get_session
from app.database.models.ownerApplication import OwnerApplication
from app.database.models.tenantApplication import TenantApplication
from app.database.models.users import Role, User
from app.repositories.owner_application_repository import OwnerApplicationRepository
from app.repositories.properties_repository import PropertiesRepository
from app.repositories.tenant_application_repository import TenantApplicationRepository

logger = logging.getLogger(__name__)


class OwnerService:
    def __init__(self):
        session = get_session()
        self.props = PropertiesRepository(session)
        self.owner_apps = OwnerApplicationRepository(session)
        self.tenant_apps = TenantApplicationRepository(session)

    def create_owner_application(self, owner: User, prop_id: int) -> OwnerApplication:
        if owner.role != Role.OWNER:
            raise ForbiddenError("Only owners can submit property applications")

        prop = self.props.get(prop_id)
        if not prop:
            raise NotFoundError("Property not found")
        if prop.owner_id != owner.id:
            raise ForbiddenError("This property does not belong to you")

        existing = self.owner_apps.get_by_owner_and_property(owner.id, prop_id)
        if existing:
            raise ConflictError(
                f"You have already applied for this property (status: {existing.status.value})"
            )

        owner_app = self.owner_apps.create(OwnerApplication(property_id=prop_id, owner_id=owner.id))
        logger.info("Owner %s applied for property %s", owner.id, prop_id)
        return owner_app

    def list_owner_applications(self, limit=50, offset=0) -> list[OwnerApplication]:
        return self.owner_apps.list_all(limit=limit, offset=offset)

    def review_owner_application(self, app_id: int, status: str, admin: User) -> OwnerApplication:
        owner_app = self.owner_apps.get(app_id)
        if not owner_app:
            raise NotFoundError("Owner application not found")

        self.owner_apps.update_status(owner_app, status)
        self.props.update(owner_app.property, status=owner_app.status.value)
        logger.info("Admin %s set owner application %s -> %s", admin.id, app_id, status)
        return owner_app

    def delete_owner_application(self, app_id: int, user: User) -> OwnerApplication:
        owner_app = self.owner_apps.get(app_id)
        if not owner_app:
            raise NotFoundError("Owner application not found")
        if owner_app.owner_id != user.id and user.role != Role.ADMIN:
            raise ForbiddenError("This is not your application")

        self.owner_apps.delete(owner_app)
        return owner_app

    def list_requests(self, user: User, limit=50, offset=0) -> list[TenantApplication]:
        if user.role == Role.ADMIN:
            return self.tenant_apps.list_all(limit=limit, offset=offset)
        return self.tenant_apps.list_for_owner(user.id, limit=limit, offset=offset)

    def review_request(self, app_id: int, status: str, user: User) -> TenantApplication:
        tenant_app = self._owned_request(app_id, user)
        self.tenant_apps.update_status(tenant_app, status)
        logger.info("User %s set tenant application %s -> %s", user.id, app_id, status)
        return tenant_app

    def delete_request(self, app_id: int, user: User) -> TenantApplication:
        tenant_app = self._owned_request(app_id, user)
        self.tenant_apps.delete(tenant_app)
        return tenant_app

    def _owned_request(self, app_id: int, user: User) -> TenantApplication:
        tenant_app = self.tenant_apps.get(app_id)
        if not tenant_app:
            raise NotFoundError("Request not found")
        if tenant_app.property.owner_id != user.id and user.role != Role.ADMIN:
            raise ForbiddenError("This request is not for one of your properties")
        return tenant_app
