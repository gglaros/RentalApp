import logging
import time
from pathlib import Path

from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import inspect, text
from sqlalchemy.exc import OperationalError

from app.database.db.engine import engine
from app.database.db.schema_updates import apply_schema_updates

logger = logging.getLogger("app.migrate")

BACKEND_DIR = Path(__file__).resolve().parent.parent
BASELINE_REVISION = "0001"


def alembic_config(connection=None) -> Config:
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    if connection is not None:
        cfg.attributes["connection"] = connection
    return cfg


def _current_revision(connection) -> str | None:
    if "alembic_version" not in inspect(connection).get_table_names():
        return None
    return connection.execute(text("SELECT version_num FROM alembic_version")).scalar()


def _known_revisions(cfg: Config) -> set[str]:
    return {rev.revision for rev in ScriptDirectory.from_config(cfg).walk_revisions()}


def wait_for_database(timeout_seconds: int = 60) -> None:
    deadline = time.monotonic() + timeout_seconds
    while True:
        try:
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            return
        except OperationalError:
            if time.monotonic() > deadline:
                raise
            logger.info("Waiting for the database...")
            time.sleep(2)


def upgrade_database() -> None:
    with engine.connect() as connection:
        cfg = alembic_config(connection)
        tables = set(inspect(connection).get_table_names())
        current = _current_revision(connection)
        connection.commit()

        if "users" in tables and current not in _known_revisions(cfg):
            logger.warning(
                "Existing database without valid migration history: adopting it at %s", BASELINE_REVISION
            )
            apply_schema_updates(engine)
            command.stamp(cfg, BASELINE_REVISION, purge=True)
            connection.commit()

        command.upgrade(cfg, "head")
        connection.commit()
    logger.info("Database schema is up to date")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)-7s %(name)s: %(message)s")
    wait_for_database()
    upgrade_database()
