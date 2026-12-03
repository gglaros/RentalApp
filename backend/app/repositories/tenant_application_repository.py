from sqlalchemy import select

from app.database.models.property import Property
from app.database.models.tenantApplication import ApplicationStatus, TenantApplication
from app.repositories.loading import TENANT_APPLICATION


class TenantApplicationRepository:
    def __init__(self, session):
        self.session = session

    def create(self, tenant_app: TenantApplication) -> TenantApplication:
        self.session.add(tenant_app)
        self.session.flush()
        return tenant_app

    def get(self, app_id: int) -> TenantApplication | None:
        return self.session.get(TenantApplication, app_id)

    def get_by_tenant_and_property(self, tenant_id: int, prop_id: int) -> TenantApplication | None:
        stmt = select(TenantApplication).where(
            TenantApplication.tenant_id == tenant_id,
            TenantApplication.property_id == prop_id,
        )
        return self.session.scalar(stmt)

    def list_all(self, limit=50, offset=0) -> list[TenantApplication]:
        stmt = (
            select(TenantApplication)
            .options(*TENANT_APPLICATION)
            .order_by(TenantApplication.id.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(self.session.scalars(stmt))

    def list_for_owner(self, owner_id: int, limit=50, offset=0) -> list[TenantApplication]:
        stmt = (
            select(TenantApplication)
            .join(Property)
            .where(Property.owner_id == owner_id)
            .options(*TENANT_APPLICATION)
            .order_by(TenantApplication.id.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(self.session.scalars(stmt))

    def list_by_tenant(self, tenant_id: int, limit=50, offset=0) -> list[TenantApplication]:
        stmt = (
            select(TenantApplication)
            .where(TenantApplication.tenant_id == tenant_id)
            .options(*TENANT_APPLICATION)
            .order_by(TenantApplication.id.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(self.session.scalars(stmt))

    def update_status(self, tenant_app: TenantApplication, status) -> TenantApplication:
        tenant_app.status = ApplicationStatus(status)
        self.session.flush()
        return tenant_app

    def delete(self, tenant_app: TenantApplication) -> None:
        self.session.delete(tenant_app)
        self.session.flush()
