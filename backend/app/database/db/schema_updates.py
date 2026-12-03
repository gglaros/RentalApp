import logging

from sqlalchemy import inspect, text

logger = logging.getLogger(__name__)

_TENANT_UNIQUE = "uq_tenant_property_application"


def apply_schema_updates(engine) -> None:
    inspector = inspect(engine)
    tables = set(inspector.get_table_names())

    if "property_images" in tables:
        _ensure_image_status(engine, inspector)
    if "tenant_applications" in tables:
        _ensure_unique_tenant_applications(engine, inspector)
        _run(
            engine,
            "CREATE INDEX IF NOT EXISTS ix_tenant_apps_tenant_property "
            "ON tenant_applications (tenant_id, property_id)",
        )


def _run(engine, *statements) -> bool:
    try:
        with engine.begin() as conn:
            for statement in statements:
                conn.execute(text(statement))
        return True
    except Exception:
        logger.warning("Schema update failed: %s", statements[0], exc_info=True)
        return False


def _ensure_image_status(engine, inspector) -> None:
    columns = {c["name"] for c in inspector.get_columns("property_images")}
    if "status" in columns:
        return
    if _run(
        engine,
        "ALTER TABLE property_images ADD COLUMN status VARCHAR(20) NOT NULL DEFAULT 'APPROVED'",
        "CREATE INDEX IF NOT EXISTS ix_property_images_status ON property_images (status)",
    ):
        logger.warning("Added column property_images.status (existing photos marked APPROVED)")


def _ensure_unique_tenant_applications(engine, inspector) -> None:
    constraints = {c["name"] for c in inspector.get_unique_constraints("tenant_applications")}
    if _TENANT_UNIQUE in constraints:
        return

    if engine.dialect.name == "sqlite":
        _run(
            engine,
            f"CREATE UNIQUE INDEX IF NOT EXISTS {_TENANT_UNIQUE} "
            "ON tenant_applications (tenant_id, property_id)",
        )
        return

    _run(
        engine,
        f"DROP INDEX IF EXISTS {_TENANT_UNIQUE}",
        f"ALTER TABLE tenant_applications ADD CONSTRAINT {_TENANT_UNIQUE} UNIQUE (tenant_id, property_id)",
    )
