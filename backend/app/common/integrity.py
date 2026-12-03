from sqlalchemy.exc import IntegrityError

from app.common.exceptions import ConflictError, NotFoundError

_UNIQUE_MESSAGES = {
    ("users_email_key", "users.email"): "Email already in use.",
    (
        "uq_address_unit",
        "properties.address, properties.unit_number",
    ): "A property with this address and unit number already exists.",
    (
        "uq_owner_property_application",
        "owner_applications.owner_id, owner_applications.property_id",
    ): "You have already applied for this property.",
    (
        "uq_tenant_property_application",
        "tenant_applications.tenant_id, tenant_applications.property_id",
    ): "You have already applied for this property.",
}


def translate_integrity_error(err: IntegrityError) -> Exception:
    orig = getattr(err, "orig", None)
    constraint = getattr(getattr(orig, "diag", None), "constraint_name", None)
    message = str(orig) if orig else str(err)

    for (name, columns), text in _UNIQUE_MESSAGES.items():
        if constraint == name or columns in message:
            return ConflictError(text)

    if "FOREIGN KEY" in message.upper() or "foreign key" in message:
        return NotFoundError("Related entity not found.")

    return ConflictError("Integrity constraint violated.")
