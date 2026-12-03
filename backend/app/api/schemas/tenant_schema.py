from marshmallow import Schema, fields

from app.api.schemas.tenant_application import TenantApplicationOutSchema


class TenantSchema(Schema):
    class Meta:
        ordered = True

    id = fields.Int()
    first_name = fields.String(allow_none=True)
    last_name = fields.String(allow_none=True)
    email = fields.Email()
    phone = fields.String(allow_none=True)
    role = fields.Function(lambda obj: obj.role.value)
    tenant_applications = fields.List(fields.Nested(TenantApplicationOutSchema))


class TenantMiniSchema(Schema):
    first_name = fields.String(allow_none=True)
    last_name = fields.String(allow_none=True)
    email = fields.Email()
    phone = fields.String(allow_none=True)
