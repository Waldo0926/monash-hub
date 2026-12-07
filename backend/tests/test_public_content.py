"""Tests for /api/v1/public/* read-only content endpoints."""
from __future__ import annotations

from app.main import _READONLY_MODULES, app
from fastapi.testclient import TestClient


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
    assert len(body["schoolPrograms"]) == 7
    assert len(body["entryHighlights"]) >= 4
    assert len(body["englishTests"]) >= 3
    assert any(row["pteOverall"] == "58" for row in body["englishTests"])
    assert any(row["pteOverall"] == "65" for row in body["englishTests"])
    assert len(body["budgetSummary"]) >= 2
    assert len(body["intakeTimeline"]) == 3
    assert len(body["scholarships"]) >= 3
    assert body["campusSafety"]["securityHotline"] == "+603 5514 6333"
    assert len(body["livingItems"]) >= 4
    assert body["costMeta"]["sstRate"] == 0.06
    assert len(body["officialLinks"]) >= 4


def test_public_tools_endpoint_returns_only_public_tools():
    client = TestClient(app)
    res = client.get("/api/v1/public/tools")
    assert res.status_code == 200
    body = res.json()
    assert body["docsSite"]["url"].startswith("https://docs.secureview.tech")
    assert len(body["tools"]) >= 4
    ids = {t["id"] for t in body["tools"]}
    assert {"study-kit", "attendance-helper", "ed-web", "wechat-bot"}.issubset(ids)
    raw = str(body).lower()
    assert "monash-study-mcp" not in raw
    assert "ed-digest" not in raw


def test_public_content_is_enabled_in_readonly_mode():
    module_names = {mod.__name__ for mod in _READONLY_MODULES}
    assert "app.api.v1.public_content" in module_names
