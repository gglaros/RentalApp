import os

import pytest

from app.config import settings
from app.database.db.session import get_session
from app.database.models.property import Property
from app.database.models.propertyImage import PropertyImage
from app.database.models.users import User
from app.demo.accounts import DEMO_ACCOUNTS
from app.demo.seed import seed


@pytest.fixture
def demo_mode(monkeypatch):
    monkeypatch.setattr(settings, "DEMO_MODE", True)


@pytest.fixture
def seeded(app, demo_mode):
    with app.app_context():
        return seed(settings.UPLOAD_FOLDER, settings.DEMO_PASSWORD)


def _demo_login(client, role):
    return client.post("/api/v1/users/demo-login", json={"role": role})


def test_meta_reports_demo_mode(client, demo_mode):
    assert client.get("/api/v1/meta").get_json() == {"demo_mode": True}


def test_meta_without_demo_mode(client):
    assert client.get("/api/v1/meta").get_json() == {"demo_mode": False}


def test_seed_creates_demo_data(seeded):
    session = get_session()
    assert session.query(User).count() == seeded["users"] == 5
    assert session.query(Property).count() == 8
    assert session.query(PropertyImage).count() == len(os.listdir(settings.UPLOAD_FOLDER)) == 24
    assert session.query(PropertyImage).filter_by(status="PENDING").count() > 0
    assert session.query(Property).filter_by(status="PENDING").count() == 2


def test_seed_is_repeatable_and_removes_old_files(app, seeded):
    first_files = set(os.listdir(settings.UPLOAD_FOLDER))
    with app.app_context():
        seed(settings.UPLOAD_FOLDER, settings.DEMO_PASSWORD)
    second_files = set(os.listdir(settings.UPLOAD_FOLDER))
    assert len(second_files) == 24
    assert first_files.isdisjoint(second_files)
    assert get_session().query(User).count() == 5


@pytest.mark.parametrize("role", ["OWNER", "TENANT", "ADMIN"])
def test_demo_login_each_role(client, seeded, role):
    r = _demo_login(client, role)
    assert r.status_code == 200
    body = r.get_json()
    assert body["user"]["role"] == role
    me = client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {body['token']}"})
    assert me.status_code == 200


def test_demo_login_disabled_outside_demo_mode(client):
    assert _demo_login(client, "OWNER").status_code == 404


def test_demo_login_rejects_unknown_role(client, demo_mode):
    assert _demo_login(client, "ROOT").status_code == 400


def test_demo_login_before_seeding(client, demo_mode):
    r = _demo_login(client, "ADMIN")
    assert r.status_code == 404
    assert "not loaded" in r.get_json()["error"]


def test_demo_owner_sees_profile_data(client, seeded):
    token = _demo_login(client, "OWNER").get_json()["token"]
    me = client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {token}"}).get_json()
    assert len(me["properties"]) == 4
    assert len(me["tenant_applications_to_own_properties"]) == 3


def test_demo_accounts_are_protected(client, seeded):
    token = _demo_login(client, "TENANT").get_json()["token"]
    h = {"Authorization": f"Bearer {token}"}
    uid = client.get("/api/v1/users/me", headers=h).get_json()["id"]

    assert (
        client.put(f"/api/v1/users/edit/{uid}", json={"password": "newpassword1"}, headers=h).status_code
        == 403
    )
    assert client.put(f"/api/v1/users/edit/{uid}", json={"email": "x@y.com"}, headers=h).status_code == 403
    assert client.put(f"/api/v1/users/edit/{uid}", json={"first_name": "Nick"}, headers=h).status_code == 200

    admin = {"Authorization": f"Bearer {_demo_login(client, 'ADMIN').get_json()['token']}"}
    assert client.delete(f"/api/v1/admin/user/delete/{uid}", headers=admin).status_code == 403


def test_seed_cli_refuses_without_demo_mode(app):
    result = app.test_cli_runner().invoke(args=["seed-demo", "--yes"])
    assert result.exit_code != 0
    assert "DEMO_MODE is off" in result.output


def test_seed_cli(app, demo_mode):
    result = app.test_cli_runner().invoke(args=["seed-demo", "--yes"])
    assert result.exit_code == 0, result.output
    assert "Demo data loaded: 5 users, 8 properties" in result.output
    assert get_session().query(User).filter_by(email=DEMO_ACCOUNTS["ADMIN"]["email"]).count() == 1
