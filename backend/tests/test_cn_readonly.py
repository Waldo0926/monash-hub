"""Tests for China mainland read-only mode (CN_READONLY_MODE=true) and public consulting snapshot."""
from __future__ import annotations

import pytest
from app.core.config import get_settings
from app.core.db import get_db
from app.knowledge.public_content import COMPANY_PUBLIC_DATA, CONSULTING_PUBLIC_DATA
from app.main import create_app
from fastapi.testclient import TestClient


@pytest.fixture
def readonly_client(engine, db, monkeypatch):
    monkeypatch.setenv("CN_READONLY_MODE", "true")
    get_settings.cache_clear()
    readonly_app = create_app()
    readonly_app.dependency_overrides[get_db] = lambda: db
    try:
        with TestClient(readonly_app) as test_client:
            yield test_client
    finally:
        readonly_app.dependency_overrides.clear()
        monkeypatch.delenv("CN_READONLY_MODE", raising=False)
        get_settings.cache_clear()


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("POST", "/api/v1/auth/register"),
        ("POST", "/api/v1/auth/login"),
        ("GET", "/api/v1/auth/google/start"),
        ("GET", "/api/v1/community/posts"),
        ("POST", "/api/v1/community/posts"),
        ("GET", "/api/v1/reviews/FIT1045"),
        ("POST", "/api/v1/reviews/FIT1045"),
        ("POST", "/api/v1/ask"),
        ("GET", "/api/v1/assistant"),
        ("GET", "/api/v1/profile"),
        ("POST", "/api/v1/profile/avatar"),
        ("GET", "/api/v1/notifications"),
        ("POST", "/api/v1/search/missing"),
        ("POST", "/api/v1/upload"),
    ],
)
def test_readonly_blocks_interactive_and_ugc_endpoints(readonly_client, method: str, path: str):
    response = readonly_client.request(method, path)
    assert response.status_code == 403
    assert response.json()["detail"] == "This endpoint is disabled in read-only mode."


@pytest.mark.parametrize(
    "path",
    [
        "/api/health",
        "/api/v1/units",
        "/api/v1/courses",
        "/api/v1/guides",
        "/api/v1/fees",
        "/api/v1/key-dates",
        "/api/v1/marks/reference",
        "/api/v1/public/mamo",
        "/api/v1/public/parents",
        "/api/v1/public/tools",
        "/api/v1/public/consulting",
    ],
)
def test_readonly_allows_public_endpoints(readonly_client, path: str):
    response = readonly_client.get(path)
    assert response.status_code == 200


def test_readonly_search_omits_community_group(readonly_client):
    response = readonly_client.get("/api/v1/search", params={"q": "FIT1045"})
    assert response.status_code == 200
    kinds = [g["kind"] for g in response.json()["groups"]]
    assert "community" not in kinds
    assert {"handbook", "degrees", "official", "faq"} <= set(kinds)


def test_public_consulting_payload_and_compliance():
    app = create_app()
    with TestClient(app) as client:
        response = client.get("/api/v1/public/consulting")
    assert response.status_code == 200
    data = response.json()

    company = data["company"]
    assert company["name"] == "星创途（厦门）教育咨询有限公司"
    assert company == COMPANY_PUBLIC_DATA
    assert "非" in company["nonOfficialNotice"]
    assert "不作未经证实的官方授权招生代理宣传" in company["nonOfficialNotice"]
    assert "也是莫纳什大学马来西亚校区的授权招生代理" not in str(data)

    consulting = data["consulting"]
    assert consulting == CONSULTING_PUBLIC_DATA
    pkg_prices = {row["name"]: row["price"] for row in consulting["packages"]}
    assert pkg_prices == {
        "交换项目咨询": "¥500",
        "GIP 澳洲交换": "¥3,990",
        "国际学期交换": "¥3,990",
        "国际学期交换（含签证）": "¥4,990",
    }
    other_prices = {row["name"]: row["price"] for row in consulting["otherServices"]}
    assert other_prices == {
        "学分减免评估（初评）": "¥500",
        "学分减免申诉": "按情况评估",
        "校内转专业与转澳洲校区规划": "按情况评估",
    }
    assert len(consulting["process"]) == 5
    boundary_text = " ".join(consulting["boundary"])
    assert "营业执照" in boundary_text
    assert "独立业务渠道" in boundary_text
