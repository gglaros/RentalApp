import logging


def _login(client, email, password):
    return client.post("/api/v1/users/login", json={"email": email, "password": password})


def test_login_blocked_after_five_failures(client, users, caplog):
    with caplog.at_level(logging.WARNING):
        for _ in range(5):
            assert _login(client, "owner@test.com", "wrong-pass").status_code == 401
        r = _login(client, "owner@test.com", "password123")

    assert r.status_code == 429
    assert r.get_json()["error"].startswith("Too many attempts")
    assert "Retry-After" in r.headers
    assert "Rate limit hit: 127.0.0.1 -> POST /api/v1/users/login" in caplog.text
    assert "Failed login for owner@test.com from 127.0.0.1" in caplog.text


def test_other_accounts_are_not_blocked(client, users):
    for _ in range(5):
        _login(client, "owner@test.com", "wrong-pass")
    assert _login(client, "tenant@test.com", "password123").status_code == 200


def test_successful_logins_do_not_count(client, users):
    for _ in range(8):
        assert _login(client, "owner@test.com", "password123").status_code == 200


def test_signup_rate_limit(client):
    codes = [
        client.post(
            "/api/v1/users/", json={"email": f"s{i}@test.com", "password": "password123", "role": "TENANT"}
        ).status_code
        for i in range(11)
    ]
    assert codes[:10] == [201] * 10
    assert codes[10] == 429
