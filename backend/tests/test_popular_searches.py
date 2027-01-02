"""The home page's list of what people search for.

Counting happens inside the unified search and only when it found something;
the list is read from /v1/search/popular. Nothing about who searched is kept.
"""
from __future__ import annotations

from datetime import date, timedelta

import pytest
from app.handbook.parser import parse_unit_page, unit_url
from app.handbook.repository import upsert_unit
from app.models.search_terms import SearchTerm
from app.search import popular


def test_normalise_keeps_searches_and_drops_what_looks_personal():
    assert popular.normalise("  FIT2102 ") == "FIT2102"
    assert popular.normalise("Etw 2001") == "ETW2001"
    assert popular.normalise("etw   2001") == "ETW2001"
    assert popular.normalise("c 2001") == "C2001"
    assert popular.normalise("census   date") == "census date"
    assert popular.normalise("特殊考虑") == "特殊考虑"
    assert popular.normalise("WAM") == "WAM"
    assert popular.normalise("EMGS") == "EMGS"
    assert popular.normalise("a") is None
    assert popular.normalise("Etw") is None
    assert popular.normalise("Mg") is None
    assert popular.normalise("FIT") is None
    assert popular.normalise("mgmt") is None
    assert popular.normalise("ETW 20") is None
    assert popular.normalise("FIT21") is None
    assert popular.normalise("someone@student.monash.edu") is None
    assert popular.normalise("0123456789") is None
    assert popular.normalise("https://monash.edu/students") is None
    assert popular.normalise("how do I apply for special consideration late") is None
    assert popular.normalise("x" * 61) is None


def test_ignored_user_agent_recognises_smoke_checks():
    assert popular.is_ignored_user_agent("monash-hub-smoke") is True
    assert popular.is_ignored_user_agent("Monash-Hub-Smoke/1.0") is True
    assert popular.is_ignored_user_agent("Mozilla/5.0") is False
    assert popular.is_ignored_user_agent("") is False
    assert popular.is_ignored_user_agent(None) is False


def test_label_capitalises_codes_only():
    assert popular.label_for("fit2004") == "FIT2004"
    assert popular.label_for("c2001") == "C2001"
    assert popular.label_for("Census date") == "Census date"


@pytest.fixture
def one_unit(db, handbook_html):
    upsert_unit(db, parse_unit_page(handbook_html("FIT2102"), unit_url("FIT2102", 2026)))
    db.commit()
    popular.clear_cache()
    return db


def test_a_search_that_finds_something_is_counted_once_per_search(client, one_unit):
    client.get("/api/v1/search", params={"q": "FIT2102"})
    client.get("/api/v1/search", params={"q": "fit2102 "})
    client.get("/api/v1/search", params={"q": "ZZZ9999"})
    client.get("/api/v1/search", params={"q": ""})
    rows = one_unit.query(SearchTerm).all()
    assert sorted((r.term, r.label, r.hits, r.day) for r in rows) == [
        ("fit2102", "FIT2102", 2, date.today()),
        ("zero:zzz9999", "ZZZ9999", 1, date.today()),
    ]


def test_smoke_user_agent_is_not_counted(client, one_unit):
    headers = {"User-Agent": "monash-hub-smoke"}
    assert client.get("/api/v1/search", params={"q": "FIT2102"}, headers=headers).status_code == 200
    assert client.get("/api/v1/search", params={"q": "ZZZ9999"}, headers=headers).status_code == 200
    assert one_unit.query(SearchTerm).count() == 0


def test_popular_needs_two_days_and_caps_one_day(one_unit):
    today = date.today()
    yesterday = today - timedelta(days=1)
    # One person hammering a term on one day: capped, and not shown at all
    # until it has been searched on another day.
    one_unit.add(SearchTerm(term="enrolment", label="enrolment", day=today, hits=500))
    # A term people come back to.
    one_unit.add(SearchTerm(term="fit2102", label="FIT2102", day=today, hits=15))
    one_unit.add(SearchTerm(term="fit2102", label="FIT2102", day=yesterday, hits=15))
    one_unit.add(SearchTerm(term="census date", label="census date", day=today, hits=2))
    one_unit.add(SearchTerm(term="census date", label="census date", day=yesterday, hits=3))
    # Outside the window: ignored.
    one_unit.add(SearchTerm(term="oldterm", label="oldterm", day=today - timedelta(days=20), hits=99))
    one_unit.add(SearchTerm(term="oldterm", label="oldterm", day=today - timedelta(days=21), hits=99))
    one_unit.commit()

    found = popular.popular(one_unit, 6, today=today)
    assert found == [
        {"term": "fit2102", "label": "FIT2102", "hits": 30},
        {"term": "census date", "label": "census date", "hits": 5},
    ]

    one_unit.add(SearchTerm(term="enrolment", label="enrolment", day=yesterday, hits=1))
    one_unit.commit()
    found = popular.popular(one_unit, 6, today=today)
    # Two days now, but one day's 500 searches count as DAILY_CAP.
    assert found[0]["term"] == "fit2102"
    assert {"term": "enrolment", "label": "enrolment", "hits": popular.DAILY_CAP + 1} in found


def test_popular_merges_spaced_codes_and_hides_prefix_fragments(one_unit):
    today = date.today()
    yesterday = today - timedelta(days=1)
    # Legacy fragments already stored over multiple days stay hidden.
    one_unit.add(SearchTerm(term="etw", label="Etw", day=today, hits=10))
    one_unit.add(SearchTerm(term="etw", label="Etw", day=yesterday, hits=10))
    one_unit.add(SearchTerm(term="mg", label="Mg", day=today, hits=8))
    one_unit.add(SearchTerm(term="mg", label="Mg", day=yesterday, hits=8))
    # Spaced and unspaced unit codes collapse into one canonical code.
    one_unit.add(SearchTerm(term="etw 2001", label="Etw 2001", day=today, hits=4))
    one_unit.add(SearchTerm(term="etw2001", label="ETW2001", day=yesterday, hits=6))
    # Chinese queries continue to be shown normally.
    one_unit.add(SearchTerm(term="特殊考虑", label="特殊考虑", day=today, hits=3))
    one_unit.add(SearchTerm(term="特殊考虑", label="特殊考虑", day=yesterday, hits=2))
    one_unit.commit()

    found = popular.popular(one_unit, 6, today=today)
    assert found == [
        {"term": "etw2001", "label": "ETW2001", "hits": 10},
        {"term": "特殊考虑", "label": "特殊考虑", "hits": 5},
    ]


def test_popular_endpoint_shape_and_pruning(client, one_unit):
    today = date.today()
    one_unit.add(SearchTerm(term="fit2102", label="FIT2102", day=today, hits=3))
    one_unit.add(SearchTerm(term="fit2102", label="FIT2102", day=today - timedelta(days=1), hits=3))
    one_unit.add(SearchTerm(term="gone", label="gone", day=today - timedelta(days=popular.KEEP_DAYS + 1), hits=3))
    one_unit.commit()
    body = client.get("/api/v1/search/popular", params={"limit": 3}).json()
    assert body == {"days": popular.DAYS, "terms": [{"term": "fit2102", "label": "FIT2102", "hits": 6}]}
    assert one_unit.query(SearchTerm).filter(SearchTerm.term == "gone").count() == 0


def test_missing_search_feedback_is_opt_in_categorical_and_private(client, one_unit):
    # An ordinary miss does not add a missing:% feedback row, and personal queries add nothing.
    client.get("/api/v1/search", params={"q": "ZZZ9999"})
    client.get("/api/v1/search", params={"q": "someone@student.monash.edu"})
    assert one_unit.query(SearchTerm).filter(SearchTerm.term.like("missing:%")).count() == 0

    response = client.post("/api/v1/search/missing", json={
        "category": "units", "code": "FIT9999",
    })
    assert response.status_code == 202
    # A short but invalid identifier is accepted as feedback, with only the
    # selected category recorded. The identifier itself is never retained.
    response = client.post("/api/v1/search/missing", json={
        "category": "policies", "code": "not-a-unit",
    })
    assert response.status_code == 202

    # Oversized identifiers are rejected at the API boundary by Pydantic,
    # not silently accepted or stored (code has max_length=16).
    long_code = client.post("/api/v1/search/missing", json={
        "category": "policies", "code": "someone@student.monash.edu",
    })
    assert long_code.status_code == 422

    invalid = client.post("/api/v1/search/missing", json={
        "category": "private", "code": "FIT9999",
    })
    assert invalid.status_code == 422

    stored = {
        row.term: row.hits
        for row in one_unit.query(SearchTerm).filter(SearchTerm.term.like("missing:%")).all()
    }
    assert stored == {"missing:code:fit9999": 1, "missing:category:policies": 1}
    assert all("@" not in term and "not-a-unit" not in term for term in stored)


def test_missing_feedback_is_never_exposed_as_popular_search(one_unit):
    today = date.today()
    one_unit.add(SearchTerm(term="missing:category:fees", label="missing:category:fees", day=today, hits=10))
    one_unit.add(SearchTerm(term="missing:category:fees", label="missing:category:fees", day=today - timedelta(days=1), hits=10))
    one_unit.commit()
    assert popular.popular(one_unit, 6, today=today) == []


def test_normalise_zero_filters_sentences_questions_and_identifiers():
    assert popular.normalise_zero("ZZZ9999") == "ZZZ9999"
    assert popular.normalise_zero("maybank开户") == "maybank开户"
    assert popular.normalise_zero("moodle login") == "moodle login"
    # Drops questions, chat snippets, domains, 5+ digit numbers, >3 words, >40 chars
    assert popular.normalise_zero("how do I apply?") is None
    assert popular.normalise_zero("能问你几个银行开户的问题么[可怜]") is None
    assert popular.normalise_zero("student.monash.edu") is None
    assert popular.normalise_zero("35925") is None
    assert popular.normalise_zero("four words query here") is None
    assert popular.normalise_zero("x" * 41) is None


def test_zero_result_searches_recorded_privately_and_excluded_from_popular(client, one_unit):
    client.get("/api/v1/search", params={"q": "zzz9999"})
    client.get("/api/v1/search", params={"q": "ZZZ9999 "})
    client.get("/api/v1/search", params={"q": "can I ask something?"})
    rows = one_unit.query(SearchTerm).all()
    assert [(r.term, r.label, r.hits) for r in rows] == [("zero:zzz9999", "ZZZ9999", 2)]

    # Must never appear in popular searches even after multiple days
    yesterday = date.today() - timedelta(days=1)
    one_unit.add(SearchTerm(term="zero:zzz9999", label="ZZZ9999", day=yesterday, hits=5))
    one_unit.commit()
    popular.clear_cache()
    assert popular.popular(one_unit, 6) == []

    # Recurring multi-day misses surface in zero_results(); single-day typos do not
    one_unit.add(SearchTerm(term="zero:oneoff", label="oneoff", day=date.today(), hits=9))
    one_unit.commit()
    report = popular.zero_results(one_unit, days=30, min_days=2)
    assert report == [{"term": "zzz9999", "label": "ZZZ9999", "hits": 7, "days": 2}]


def test_zero_result_search_skipped_in_cn_readonly_mode(client, one_unit, monkeypatch):
    from app.core.config import get_settings

    monkeypatch.setenv("CN_READONLY_MODE", "true")
    get_settings.cache_clear()
    try:
        client.get("/api/v1/search", params={"q": "ZZZ8888"})
        assert one_unit.query(SearchTerm).count() == 0
    finally:
        monkeypatch.delenv("CN_READONLY_MODE", raising=False)
        get_settings.cache_clear()
