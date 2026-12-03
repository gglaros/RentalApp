from sqlalchemy import select

from app.database.models.ownerApplication import ApplicationStatus, OwnerApplication
from app.repositories.loading import OWNER_APPLICATION


class OwnerApplicationRepository:
    def __init__(self, session):
        self.session = session

    def create(self, owner_application: OwnerApplication) -> OwnerApplication:
        self.session.add(owner_application)
        self.session.flush()
        return owner_application

    def get(self, app_id: int) -> OwnerApplication | None:
        return self.session.get(OwnerApplication, app_id)

    def get_by_owner_and_property(self, owner_id: int, property_id: int) -> OwnerApplication | None:
        stmt = select(OwnerApplication).where(
            OwnerApplication.owner_id == owner_id,
            OwnerApplication.property_id == property_id,
        )
        return self.session.scalar(stmt)

    def list_all(self, limit=50, offset=0) -> list[OwnerApplication]:
        stmt = (
            select(OwnerApplication)
            .options(*OWNER_APPLICATION)
            .order_by(OwnerApplication.id.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(self.session.scalars(stmt))

    def update_status(self, owner_app: OwnerApplication, status) -> OwnerApplication:
        owner_app.status = ApplicationStatus(status)
        self.session.flush()
        return owner_app

    def delete(self, owner_app: OwnerApplication) -> None:
        self.session.delete(owner_app)
        self.session.flush()
