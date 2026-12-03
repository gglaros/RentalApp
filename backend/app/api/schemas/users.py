from marshmallow import Schema, fields, validate

from app.api.schemas.fields import NAME, PASSWORD, PHONE, BlankToNoneMixin, NormalizedEmail


class UserCreateSchema(BlankToNoneMixin, Schema):
    email = NormalizedEmail(required=True)
    password = fields.String(required=True, validate=PASSWORD)
    role = fields.String(required=True, validate=validate.OneOf(["OWNER", "TENANT"]))
    first_name = fields.String(load_default=None, allow_none=True, validate=NAME)
    last_name = fields.String(load_default=None, allow_none=True, validate=NAME)
    phone = fields.String(load_default=None, allow_none=True, validate=PHONE)


class UserOutSchema(Schema):
    id = fields.Int()
    email = fields.Email()
    role = fields.Function(lambda obj: obj.role.value)
    first_name = fields.String(allow_none=True)
    last_name = fields.String(allow_none=True)
    phone = fields.String(allow_none=True)


class UserUpdateSchema(BlankToNoneMixin, Schema):
    email = NormalizedEmail(load_default=None, allow_none=True)
    first_name = fields.String(load_default=None, allow_none=True, validate=NAME)
    last_name = fields.String(load_default=None, allow_none=True, validate=NAME)
    phone = fields.String(load_default=None, allow_none=True, validate=PHONE)
    password = fields.String(load_default=None, allow_none=True, validate=PASSWORD)


class UserLoginSchema(Schema):
    email = NormalizedEmail(required=True)
    password = fields.String(required=True, validate=validate.Length(min=1, max=128))


class DemoLoginSchema(Schema):
    role = fields.String(required=True, validate=validate.OneOf(["OWNER", "TENANT", "ADMIN"]))
