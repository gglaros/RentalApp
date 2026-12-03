from app.api.schemas.owner_schema import OwnerSchema
from app.api.schemas.tenant_schema import TenantSchema
from app.api.schemas.users import UserOutSchema
from app.database.models.users import Role


def profile_schema_for(user):
    if user.role == Role.OWNER:
        return OwnerSchema()
    if user.role == Role.TENANT:
        return TenantSchema()
    return UserOutSchema()
