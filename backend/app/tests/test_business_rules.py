import logging


def test_owner_cannot_apply_for_foreign_property(client, users, create_property):
    h = users["h"]
    prop = create_property(h["owner"])
    r = client.post(f"/api/v1/ownerApps/create/{prop['id']}", headers=h["owner2"])
    assert r.status_code == 403


def test_owner_cannot_apply_twice(client, users, create_property):
    h = users["h"]
    prop = create_property(h["owner"])
    assert client.post(f"/api/v1/ownerApps/create/{prop['id']}", headers=h["owner"]).status_code == 201
    assert client.post(f"/api/v1/ownerApps/create/{prop['id']}", headers=h["owner"]).status_code == 409


def test_approving_application_publishes_property(client, users, create_property, approve):
    h = users["h"]
    prop = create_property(h["owner"])
    assert client.get(f"/api/v1/properties/public/{prop['id']}").status_code == 404
    approve(prop["id"], h["owner"], h["admin"])
    r = client.get(f"/api/v1/properties/public/{prop['id']}")
    assert r.status_code == 200
    assert r.get_json()["status"] == "APPROVED"


def test_owner_cannot_edit_foreign_property(client, users, create_property):
    h = users["h"]
    prop = create_property(h["owner"])
    r = client.put(f"/api/v1/properties/{prop['id']}", json={"price": 1}, headers=h["owner2"])
    assert r.status_code == 403


def test_owner_cannot_list_foreign_properties(client, users):
    r = client.get(f"/api/v1/properties/owner/{users['ids']['owner']}", headers=users["h"]["owner2"])
    assert r.status_code == 403


def test_admin_sees_all_requests(client, users, create_property, approve):
    h = users["h"]
    prop = create_property(h["owner"])
    approve(prop["id"], h["owner"], h["admin"])
    client.post(f"/api/v1/tenants/create/app/prop/{prop['id']}", headers=h["tenant"])

    assert len(client.get("/api/v1/owners/requests", headers=h["admin"]).get_json()) == 1
    assert len(client.get("/api/v1/owners/requests", headers=h["owner"]).get_json()) == 1
    assert client.get("/api/v1/owners/requests", headers=h["owner2"]).get_json() == []


def test_profile_update_rejects_taken_email(client, users):
    uid = users["ids"]["owner"]
    r = client.put(
        f"/api/v1/users/edit/{uid}", json={"email": "tenant@test.com"}, headers=users["h"]["owner"]
    )
    assert r.status_code == 409


def test_forbidden_is_logged_with_user(client, users, caplog):
    with caplog.at_level(logging.WARNING, logger="app.auth.decorators"):
        assert client.get("/api/v1/admin/users", headers=users["h"]["tenant"]).status_code == 403
    assert f"user {users['ids']['tenant']} (TENANT)" in caplog.text
