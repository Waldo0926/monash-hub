"""Tests for /api/v1/public/* read-only content endpoints."""
from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import _READONLY_MODULES, app


def test_public_mamo_endpoint_returns_posts_and_account():
    client = TestClient(app)
    res = client.get("/api/v1/public/mamo")
    assert res.status_code == 200
    body = res.json()
    assert body["account"]["name"] == "马莫百科"
    assert len(body["posts"]) >= 5
    assert all("title" in p and "topic" in p and "date" in p for p in body["posts"])
    assert "max-age=" in res.headers.get("cache-control", "")


def test_public_parents_endpoint_returns_structured_sections():
    client = TestClient(app)
    res = client.get("/api/v1/public/parents")
    assert res.status_code == 200
    body = res.json()
    assert len(body["aboutFacts"]) >= 4
    assert len(body["rankings"]) >= 4
    assert len(body["entryHighlights"]) >= 4
    assert len(body["livingItems"]) >= 4
    assert body["costMeta"]["sstRate"] == 0.06
    assert len(body["officialLinks"]) >= 4


def test_public_content_is_enabled_in_readonly_mode():
    module_names = {mod.__name__ for mod in _READONLY_MODULES}
    assert "app.api.v1.public_content" in module_names
