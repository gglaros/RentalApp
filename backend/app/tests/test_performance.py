from contextlib import contextmanager

import pytest
from sqlalchemy import event

from app.database.db.engine import engine


@contextmanager
def count_queries():
    counter = {"n": 0}

    def _count(*_):
        counter["n"] += 1

    event.listen(engine, "before_cursor_execute", _count)
    try:
        yield counter
    finally:
        event.remove(engine, "before_cursor_execute", _count)


@pytest.fixture
def seed(client, users, create_property, approve, approve_images):
    h = users["h"]

    def _seed(count, start=0):
        for i in range(start, start + count):
            prop = create_property(h["owner"], address=f"Street {i}", images=2)
            approve(prop["id"], h["owner"], h["admin"])
            client.post(f"/api/v1/tenants/create/app/prop/{prop['id']}", headers=h["tenant"])
        approve_images(h["admin"])

    return _seed


ENDPOINTS = [
    ("/api/v1/users/me", "owner"),
    ("/api/v1/users/me", "tenant"),
    ("/api/v1/properties/approved", None),
    ("/api/v1/properties/", "admin"),
    ("/api/v1/owners/requests", "owner"),
    ("/api/v1/tenants/my/applications", "tenant"),
    ("/api/v1/admin/all/ownerApps", "admin"),
    ("/api/v1/tenants/all", "admin"),
]


@pytest.mark.parametrize("url,who", ENDPOINTS)
def test_query_count_does_not_grow_with_data(client, users, seed, url, who):
    headers = users["h"][who] if who else {}

    seed(2)
    with count_queries() as small:
        assert client.get(url, headers=headers).status_code == 200

    seed(6, start=2)
    with count_queries() as large:
        assert client.get(url, headers=headers).status_code == 200

    assert large["n"] == small["n"], f"{url}: {small['n']} -> {large['n']} queries (N+1)"


def test_pagination(client, users, seed):
    seed(5)
    page1 = client.get("/api/v1/properties/approved?limit=2").get_json()
    page2 = client.get("/api/v1/properties/approved?limit=2&offset=2").get_json()
    assert len(page1) == 2 and len(page2) == 2
    assert {p["id"] for p in page1}.isdisjoint(p["id"] for p in page2)


@pytest.mark.parametrize("query", ["limit=0", "limit=101", "limit=abc", "offset=-1"])
def test_pagination_is_validated(client, query):
    assert client.get(f"/api/v1/properties/approved?{query}").status_code == 400


def test_images_are_cached_by_browser(client, users, create_property):
    prop = create_property(users["h"]["owner"], images=1)
    path = prop["images"][0]["path"]
    r = client.get(f"/{path}")
    assert r.status_code == 200
    assert "max-age=604800" in r.headers["Cache-Control"]
