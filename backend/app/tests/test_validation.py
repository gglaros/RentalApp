from datetime import date

import pytest


def _signup(client, **overrides):
    body = {"email": "v@test.com", "password": "password123", "role": "TENANT", **overrides}
    return client.post("/api/v1/users/", json=body)


@pytest.mark.parametrize(
    "overrides",
    [
        {"password": "short"},
        {"password": "x" * 129},
        {"first_name": "a" * 101},
        {"phone": "call me maybe"},
        {"email": "not-an-email"},
        {"email": "a" * 250 + "@x.com"},
    ],
)
def test_signup_rejects_bad_input(client, overrides):
    r = _signup(client, **overrides)
    assert r.status_code == 400
    assert "errors" in r.get_json()


def test_signup_accepts_blank_optional_fields(client):
    assert _signup(client, phone="", first_name="", last_name="").status_code == 201


def test_email_is_normalized(client, login):
    assert _signup(client, email="  Mixed.Case@Test.COM ").status_code == 201
    assert _signup(client, email="mixed.case@test.com").status_code == 409
    r = client.post("/api/v1/users/login", json={"email": "MIXED.case@test.com", "password": "password123"})
    assert r.status_code == 200
    assert r.get_json()["user"]["email"] == "mixed.case@test.com"


def test_profile_password_must_be_strong(client, users):
    uid = users["ids"]["owner"]
    h = users["h"]["owner"]
    assert client.put(f"/api/v1/users/edit/{uid}", json={"password": "123"}, headers=h).status_code == 400
    assert (
        client.put(f"/api/v1/users/edit/{uid}", json={"password": "", "phone": ""}, headers=h).status_code
        == 200
    )


@pytest.mark.parametrize(
    "field,value",
    [
        ("year_built", "1700"),
        ("year_built", str(date.today().year + 1)),
        ("price", "0"),
        ("price", "1000001"),
        ("square_feet", "10001"),
    ],
)
def test_property_ranges(client, users, field, value):
    data = {
        "address": "Ermou 1",
        "price": "500",
        "description": "d",
        "unit_number": "A",
        "square_feet": "50",
        "year_built": "2000",
        field: value,
    }
    r = client.post(
        "/api/v1/properties/", data=data, headers=users["h"]["owner"], content_type="multipart/form-data"
    )
    assert r.status_code == 400


def test_search_params_are_validated(client):
    assert client.get("/api/v1/properties/approved?sort=drop_table").status_code == 400
    assert client.get("/api/v1/properties/approved?q=" + "a" * 101).status_code == 400
    assert client.get("/api/v1/properties/approved?sort=price_asc&q=ermou").status_code == 200
