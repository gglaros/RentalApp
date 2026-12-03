import logging

from app.common.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.database.db.session import get_session
from app.database.models.enums import PropertyStatus
from app.database.models.tenantApplication import TenantApplication
from app.database.models.users import Role, User
from app.repositories.properties_repository import PropertiesRepository
from app.repositories.tenant_application_repository import TenantApplicationRepository

logger = logging.getLogger(__name__)


class TenantService:
    def __init__(self):
        session = get_session()
        self.props = PropertiesRepository(session)
        self.tenant_apps = TenantApplicationRepository(session)

    def my_applications(self, tenant: User, limit=50, offset=0) -> list[TenantApplication]:
        if tenant.role != Role.TENANT:
            raise ForbiddenError("Only tenants have applications")
        return self.tenant_apps.list_by_tenant(tenant.id, limit=limit, offset=offset)

    def apply(self, tenant: User, prop_id: int) -> TenantApplication:
        if tenant.role != Role.TENANT:
            raise ForbiddenError("Only tenants can apply for a property")

        prop = self.props.get(prop_id)
        if not prop or prop.status != PropertyStatus.APPROVED:
            raise NotFoundError(f"Property {prop_id} not found")

        if self.tenant_apps.get_by_tenant_and_property(tenant.id, prop_id):
            raise ConflictError("You have already applied for this property")

        tenant_app = self.tenant_apps.create(TenantApplication(property_id=prop_id, tenant_id=tenant.id))
        logger.info("Tenant %s applied for property %s", tenant.id, prop_id)
        return tenant_app

    def cancel(self, app_id: int, user: User) -> TenantApplication:
        tenant_app = self.tenant_apps.get(app_id)
        if not tenant_app:
            raise NotFoundError("Tenant application not found")
        if tenant_app.tenant_id != user.id and user.role != Role.ADMIN:
            raise ForbiddenError("This is not your application")

        self.tenant_apps.delete(tenant_app)
        return tenant_app
