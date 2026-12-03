from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import text

from app.database.db.base import Base
from app.database.db.engine import engine
from app.database.db.session import remove_scoped_session
from app.migrate import upgrade_database


def _schema_diff():
    with engine.connect() as conn:
        return compare_metadata(MigrationContext.configure(conn), Base.metadata)


def _reset_database():
    remove_scoped_session()
    Base.metadata.drop_all(bind=engine)
    with engine.begin() as conn:
        conn.execute(text("DROP TABLE IF EXISTS alembic_version"))


def test_migrations_build_the_same_schema_as_the_models():
    _reset_database()
    upgrade_database()
    assert _schema_diff() == []
    upgrade_database()
    _reset_database()


def test_existing_database_is_adopted_without_data_loss():
    _reset_database()
    Base.metadata.create_all(bind=engine)
    with engine.begin() as conn:
        conn.execute(
            text(
                "INSERT INTO users (email, password_hash, role, is_active, created_at) "
                "VALUES ('legacy@test.com', 'x', 'OWNER', 1, CURRENT_TIMESTAMP)"
            )
        )
    upgrade_database()
    with engine.connect() as conn:
        assert conn.execute(text("SELECT version_num FROM alembic_version")).scalar() == "0001"
        assert conn.execute(text("SELECT email FROM users")).scalar() == "legacy@test.com"
    _reset_database()


def test_health_ok(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json() == {"status": "ok", "database": "ok"}


def test_prune_tokens_cli(app, client, users):
    client.post("/api/v1/users/logout", headers=users["h"]["tenant"])
    result = app.test_cli_runner().invoke(args=["prune-tokens"])
    assert result.exit_code == 0
    assert "Removed 0 expired revoked tokens." in result.output


def test_proxy_fix_uses_forwarded_ip(monkeypatch):
    from app import create_app
    from app.config import settings

    monkeypatch.setattr(settings, "PROXY_COUNT", 1)
    proxied = create_app()

    @proxied.get("/_ip")
    def _ip():
        from flask import request

        return request.remote_addr

    r = proxied.test_client().get("/_ip", headers={"X-Forwarded-For": "203.0.113.7"})
    assert r.get_data(as_text=True) == "203.0.113.7"
