from sqlalchemy.orm import joinedload, selectinload

from app.database.models.ownerApplication import OwnerApplication
from app.database.models.property import Property
from app.database.models.tenantApplication import TenantApplication
from app.database.models.users import Role, User

PROPERTY_CARD = (selectinload(Property.images), joinedload(Property.owner))

OWNER_APPLICATION = (joinedload(OwnerApplication.property).joinedload(Property.owner),)

TENANT_APPLICATION = (
    joinedload(TenantApplication.property).joinedload(Property.owner),
    joinedload(TenantApplication.tenant),
)

_PROFILE = {
    Role.OWNER: (
        selectinload(User.properties).options(*PROPERTY_CARD),
        selectinload(User.owner_applications).options(*OWNER_APPLICATION),
        selectinload(User.tenant_applications_to_own_properties).options(*TENANT_APPLICATION),
    ),
    Role.TENANT: (selectinload(User.tenant_applications).options(*TENANT_APPLICATION),),
}


def profile_options(role: Role) -> tuple:
    return _PROFILE.get(role, ())


TENANT_WITH_APPLICATIONS = _PROFILE[Role.TENANT]
