from datetime import date

from marshmallow import ValidationError, fields, pre_load, validate

PHONE = validate.Regexp(r"^\+?[0-9][0-9 \-]{5,18}[0-9]$", error="Invalid phone number.")
PASSWORD = validate.Length(min=8, max=128, error="Password must be 8-128 characters.")
NAME = validate.Length(max=100)


def year_built(value: int) -> None:
    if not 1800 <= value <= date.today().year:
        raise ValidationError("Year must be between 1800 and the current year.")


class NormalizedEmail(fields.Email):
    def __init__(self, **kwargs):
        kwargs.setdefault("validate", validate.Length(max=255))
        super().__init__(**kwargs)

    def _deserialize(self, value, attr, data, **kwargs):
        if isinstance(value, str):
            value = value.strip().lower()
        return super()._deserialize(value, attr, data, **kwargs)


class BlankToNoneMixin:
    @pre_load
    def blank_to_none(self, data, **kwargs):
        if not isinstance(data, dict):
            return data
        return {k: (None if isinstance(v, str) and not v.strip() else v) for k, v in data.items()}
