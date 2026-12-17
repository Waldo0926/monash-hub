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


def test_mamo_post_file_is_valid():
    """frontend/data/mamo-posts.json is edited by hand and by the wechat-bot; catch a bad entry in CI."""
    from app.knowledge.public_content import MAMO_POSTS_FILE, MAMO_TOPIC_LABELS, _load_mamo_posts

    posts = _load_mamo_posts()
    assert posts, f"no posts read from {MAMO_POSTS_FILE}"
    urls = [p["url"] for p in posts]
    assert len(urls) == len(set(urls))
    dates = [p["date"] for p in posts]
    assert dates == sorted(dates, reverse=True), "newest first"
    public = MAMO_POSTS_FILE.parents[1] / "public"
    for post in posts:
        assert post["url"].startswith("https://mp.weixin.qq.com/s")
        assert post["title"] and post["topic"] in MAMO_TOPIC_LABELS
        if post.get("cover"):
            assert (public / post["cover"].lstrip("/")).is_file(), post["cover"]


def test_mainland_title_drops_the_english_name():
    from app.knowledge.public_content import mainland_title

    assert mainland_title("马莫百科｜Monash常用网站") == "马莫百科｜常用网站"
    assert mainland_title("想去海外交换?Monash Malaysia国际交换") == "想去海外交换?国际交换"
