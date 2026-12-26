"""End-to-end checks against a real PostgreSQL.

These cover the paths the MVP acceptance list names: a unit page with its
source, an official search that hits the right seed page, the zero-AI answers,
and a community post that a second account can answer and search for.
"""
from __future__ import annotations

import pytest
from app.handbook.parser import parse_unit_page, unit_url
from app.handbook.repository import upsert_unit
from app.knowledge.cleaner import clean_page
from app.knowledge.repository import get_or_create_source, record_fetch, upsert_seed_page
from app.models.handbook import Unit, UnitOffering
from app.models.knowledge import FaqEntry


@pytest.fixture
def loaded(db, handbook_html, official_html):
    """One unit, one official page and one FAQ entry - enough to exercise search."""
    for code in ("FIT2102", "BFF2140"):
        upsert_unit(db, parse_unit_page(handbook_html(code), unit_url(code, 2026)))

    source = get_or_create_source(db, "monash-students", "Monash University",
                                  "https://www.monash.edu")
    page = upsert_seed_page(
        db,
        source=source,
        slug="special-consideration",
        url="https://www.monash.edu/students/admin/assessments/sc",
        title="Extensions and special consideration",
        category="assessment",
        tags=["special consideration", "sc"],
        refresh_tier="medium",
    )
    record_fetch(db, page, clean_page(official_html("sample-guide"), url=page.canonical_url))

    db.add(
        FaqEntry(
            slug="how-to-apply-sc",
            question="How do I apply for special consideration?",
            answer="Apply through the online form within two working days.",
            category="assessment",
            tags=["sc"],
            keywords=["sc", "special consideration"],
            official_page_id=page.id,
            official_url=page.canonical_url,
            priority=100,
        )
    )
    db.commit()
    return db


def test_health_reports_data_counts(client, loaded):
    body = client.get("/api/health").json()
    assert body["status"] == "ok"
    assert body["data"]["units"] == 2
    assert body["data"]["official_pages_ok"] == 1


def test_health_reports_the_built_commit(client, monkeypatch):
    from app.core.config import get_settings

    # Development has no commit baked in, so the field is there but empty.
    assert client.get("/api/health").json()["commit"] is None

    monkeypatch.setattr(get_settings(), "app_commit", "0123456789abcdef0123456789abcdef01234567")
    assert client.get("/api/health").json()["commit"] == "0123456789abcdef0123456789abcdef01234567"
    assert client.get("/api").json()["commit"] == "0123456789abcdef0123456789abcdef01234567"


def test_unit_detail_carries_source_and_structure(client, loaded):
    body = client.get("/api/v1/units/FIT2102").json()
    assert body["title"] == "Programming paradigms"
    assert body["has_exam"] is False
    assert len(body["assessments"]) == 4
    assert body["source_url"].endswith("/2026/units/FIT2102")
    assert body["last_checked"] is not None
    assert {o["campus"] for o in body["offerings"]} == {"Clayton", "Malaysia"}
    assert {g["role_key"] for g in body["contacts"]} == {"chief_examiner", "unit_coordinator"}
    assert body["enrolment_rules"][0]["group"] == "Enrolment Rule"
    assert body["special_notes"] == "Workshops begin in Week 1."
    assert "https://example.org/supp" in body["handbook_statement"]
    assert body["other_unit_costs"] == "Indicative textbook cost: $50."
    assert body["study_level"] == "Undergraduate"
    assert body["eftsl"] == "0.125"
    assert body["assessments"][0]["hurdle_detail"] == "Must achieve 45% across projects."
    assert body["assessments"][0]["offering_scope"] == "All offerings"
    assert body["assessments"][0]["offering_scope_raw"] == "All offerings"


def test_unknown_unit_is_a_404_not_an_empty_page(client, loaded):
    assert client.get("/api/v1/units/ZZZ9999").status_code == 404


def test_unit_search_by_code_and_keyword(client, loaded):
    by_code = client.get("/api/v1/units", params={"q": "FIT2102"}).json()
    assert by_code["results"][0]["unit_code"] == "FIT2102"

    by_word = client.get("/api/v1/units", params={"q": "finance"}).json()
    assert "BFF2140" in {r["unit_code"] for r in by_word["results"]}


def test_unit_list_by_codes_keeps_the_given_order(client, loaded):
    body = client.get("/api/v1/units?codes=bff2140,FIT2102,XYZ9999,FIT2102").json()
    assert [u["unit_code"] for u in body["results"]] == ["BFF2140", "FIT2102"]
    assert body["total"] == 2


def test_unit_filter_by_exam(client, loaded):
    body = client.get("/api/v1/units", params={"has_exam": "false"}).json()
    codes = {r["unit_code"] for r in body["results"]}
    assert "FIT2102" in codes and "BFF2140" not in codes


def test_unit_filter_by_campus(client, loaded):
    body = client.get("/api/v1/units", params={"campus": "Malaysia"}).json()
    assert "FIT2102" in {r["unit_code"] for r in body["results"]}


def test_campus_and_teaching_period_must_be_the_same_offering(client, db):
    """A unit taught at two campuses is not taught in every combination of them.

    BPS3062 runs at Malaysia over the full year *extended* and at Parkville over
    the full year, and answered a search for "Malaysia, full year" - a
    combination it is not offered in anywhere. Asked as two separate EXISTS
    clauses, any pair of offerings could satisfy the pair of filters.
    """
    unit = Unit(
        unit_code="BPS3062",
        title="Professional experience",
        academic_year=2026,
        source_url="https://handbook.monash.edu/2026/units/BPS3062",
        content_hash="bps3062-test",
        is_active=True,
        offerings=[
            UnitOffering(campus="Malaysia", teaching_period="Full year extended"),
            UnitOffering(campus="Parkville", teaching_period="Full year"),
        ],
    )
    db.add(unit)
    db.commit()

    both = client.get(
        "/api/v1/units",
        params={"campus": "Malaysia", "teaching_period": "Full year"},
    ).json()
    assert both["total"] == 0

    # Each filter on its own still finds it, and so does the pair it does run in.
    for params in (
        {"campus": "Malaysia"},
        {"teaching_period": "Full year"},
        {"campus": "Malaysia", "teaching_period": "Full year extended"},
    ):
        body = client.get("/api/v1/units", params=params).json()
        assert "BPS3062" in {r["unit_code"] for r in body["results"]}, params


def test_official_search_finds_the_seed_page(client, loaded):
    body = client.get("/api/v1/official/search", params={"q": "special consideration"}).json()
    assert body["total"] >= 1
    assert body["results"][0]["slug"] == "special-consideration"
    assert body["results"][0]["last_checked"] is not None


def test_guide_list_by_slugs_keeps_the_given_order(client, loaded):
    body = client.get("/api/v1/guides?slugs=nope,special-consideration").json()
    assert [g["slug"] for g in body["results"]] == ["special-consideration"]
    assert body["total"] == 1


def test_guides_paginate(client, loaded):
    # The sitemap walks this endpoint a page at a time, so offset has to work.
    first = client.get("/api/v1/guides", params={"limit": 1, "offset": 0}).json()
    second = client.get("/api/v1/guides", params={"limit": 1, "offset": 1}).json()
    assert first["total"] == second["total"]
    assert first["offset"] == 0 and second["offset"] == 1
    assert len(first["results"]) == 1
    assert not second["results"], "only one page is indexed in this fixture"


def test_unified_search_groups_results_by_source(client, loaded):
    body = client.get("/api/v1/search", params={"q": "special consideration"}).json()
    kinds = {g["kind"]: g for g in body["groups"]}
    assert set(kinds) == {"handbook", "degrees", "official", "faq", "community"}
    assert kinds["official"]["total"] >= 1
    assert kinds["official"]["badge"] != kinds["community"]["badge"]


def test_chinese_degree_title_is_searchable(client, loaded, db):
    """A Chinese interface is not useful to a parent who must search in English."""
    from app.models.curriculum import Course
    from app.models.translation import COURSE, MACHINE, PUBLISHED, ContentTranslation

    degree = Course(
        course_code="S2000",
        academic_year=2026,
        title="Bachelor of Science",
        abbreviated_name="BSc",
        campuses=["Malaysia"],
        source_url="https://handbook.monash.edu/2026/courses/S2000",
        content_hash="hash-s2000",
    )
    db.add(degree)
    db.add(
        ContentTranslation(
            locale="zh",
            target_type=COURSE,
            target_key="S2000",
            field="content",
            data={"strings": {"Bachelor of Science": "理学学士"}},
            source_hash="hash-s2000",
            status=PUBLISHED,
            provenance=MACHINE,
        )
    )
    db.commit()

    body = client.get(
        "/api/v1/search", params={"q": "理学学士", "locale": "zh"}
    ).json()
    degrees = next(group for group in body["groups"] if group["kind"] == "degrees")
    assert [(row["course_code"], row["title"]) for row in degrees["results"]] == [
        ("S2000", "理学学士")
    ]

    listing = client.get(
        "/api/v1/courses",
        params={"q": "理学学士", "locale": "zh", "campus": "Malaysia"},
    ).json()
    assert [row["course_code"] for row in listing["results"]] == ["S2000"]


def test_ask_assessment_question(client, loaded):
    body = client.post("/api/v1/ask", json={"query": "FIT2102 有没有考试？"}).json()
    assert body["answer_type"] == "handbook_assessment"
    assert body["unit_code"] == "FIT2102"
    assert "does not list a final examination" in body["blocks"][0]["text"]
    assert body["sources"][0]["url"].endswith("/2026/units/FIT2102")


def test_ask_requisite_question(client, loaded):
    body = client.post("/api/v1/ask", json={"query": "prerequisites for FIT2102"}).json()
    assert body["answer_type"] == "handbook_requisite"
    group = next(b for b in body["blocks"] if b["type"] == "requisite_group")
    assert group["requisite_type"] == "prerequisite"


def test_ask_offering_question_answers_the_campus_asked_about(client, loaded):
    body = client.post("/api/v1/ask", json={"query": "FIT2102 马来西亚开吗"}).json()
    assert body["answer_type"] == "handbook_offering"
    assert "Malaysia" in body["blocks"][0]["text"]


def test_ask_contacts_question_answers_ce_and_uc(client, loaded):
    body = client.post("/api/v1/ask", json={"query": "FIT2102 的 CE 和 UC 是谁"}).json()
    assert body["answer_type"] == "handbook_contacts"
    table = next(b for b in body["blocks"] if b["type"] == "table")
    names = [row["name"] for row in table["rows"]]
    assert any("Prof Synthetic Examiner" in n for n in names)
    assert any("Dr Synthetic Coordinator" in n for n in names)


def test_ask_subjective_question_does_not_invent_a_verdict(client, loaded):
    body = client.post("/api/v1/ask", json={"query": "FIT2102 难不难"}).json()
    assert body["answer_type"] == "subjective"
    assert "matter of opinion" in body["blocks"][0]["text"]


def test_ask_policy_question_returns_the_curated_answer(client, loaded):
    body = client.post("/api/v1/ask", json={"query": "怎么申请 SC"}).json()
    assert body["answer_type"] == "official_faq"
    assert body["sources"][0]["url"].endswith("/assessments/sc")


def test_curated_keywords_do_not_fire_inside_longer_words(client, loaded):
    # The FAQ carries "sc" as a keyword because students type it. It must not
    # match "scooter", "science" or "schedule".
    body = client.post("/api/v1/ask", json={"query": "is there a science building map"}).json()
    assert body["answer_type"] != "official_faq"


def test_ask_unknown_question_falls_back_to_community(client, loaded):
    body = client.post("/api/v1/ask", json={"query": "where can I park a scooter"}).json()
    assert body["answer_type"] == "community_fallback"
    assert body["fallback"]["ask_community"] is True


def test_ask_with_a_subject_instead_of_a_code_lists_the_units(client, loaded):
    # "数据结构" on the live site said "nothing answers this" while the search
    # page listed the units. A subject is a request for the units about it.
    body = client.post("/api/v1/ask", json={"query": "finance"}).json()
    assert body["answer_type"] == "name_matches"
    items = next(b for b in body["blocks"] if b["type"] == "match_list")["items"]
    assert {"kind": "unit", "code": "BFF2140", "to": "/units/BFF2140"}.items() <= next(
        i for i in items if i["code"] == "BFF2140").items()
    assert body["fallback"]["ask_community"] is True


PASSWORD = "Correct-Horse-9"


def _account(client, mailbox, email: str, nickname: str) -> str:
    """Register through the real flow: request a code, read it, then sign up."""
    sent = client.post(
        "/api/v1/auth/verification-code",
        json={"email": email, "purpose": "registration"},
    )
    assert sent.status_code == 200
    response = client.post(
        "/api/v1/auth/signup",
        json={
            "email": email,
            "nickname": nickname,
            "password": PASSWORD,
            "verification_code": mailbox.code_for(email),
        },
    )
    assert response.status_code == 201, response.text
    return response.json()["token"]


def test_community_post_answer_and_search(client, loaded, mailbox):
    asker = _account(client, mailbox, "asker@example.com", "asker")
    helper = _account(client, mailbox, "helper@example.com", "helper")

    created = client.post(
        "/api/v1/community/posts",
        json={
            "title": "FIT2102 workload in semester 2",
            "body": "How many hours a week did this actually take you?",
            "category": "units",
            "unit_code": "FIT2102",
            "tags": ["workload"],
        },
        headers={"Authorization": f"Bearer {asker}"},
    )
    assert created.status_code == 201
    post_id = created.json()["id"]

    answered = client.post(
        f"/api/v1/community/posts/{post_id}/answers",
        json={"body": "About twelve hours a week including the applied sessions."},
        headers={"Authorization": f"Bearer {helper}"},
    )
    assert answered.status_code == 201

    found = client.get("/api/v1/community/posts", params={"q": "workload"}).json()
    assert post_id in {p["id"] for p in found["results"]}

    detail = client.get(f"/api/v1/community/posts/{post_id}").json()
    assert detail["answer_count"] == 1
    assert detail["answers"][0]["author"] == "helper"


def test_posting_requires_an_account(client, loaded):
    response = client.post(
        "/api/v1/community/posts",
        json={"title": "A question about units", "body": "Body text here", "category": "units"},
    )
    assert response.status_code == 401


def test_anonymous_can_read_everything_public(client, loaded):
    assert client.get("/api/v1/community/posts").status_code == 200
    assert client.get("/api/v1/units").status_code == 200
    assert client.get("/api/v1/guides").status_code == 200


def test_reports_can_be_filed_and_only_admins_can_read_them(client, loaded, mailbox):
    # Nothing to report yet: a report about a post that does not exist is
    # refused rather than queued for a moderator to chase.
    assert client.post(
        "/api/v1/community/reports",
        json={"target_type": "post", "target_id": 1, "reason": "spam"},
    ).status_code == 404

    token = _account(client, mailbox, "nosy@example.com", "nosy")
    auth = {"Authorization": f"Bearer {token}"}
    post = client.post("/api/v1/community/posts", headers=auth, json={
        "title": "Buy cheap essays", "body": "Visit my totally legit website", "category": "units",
    }).json()
    filed = client.post(
        "/api/v1/community/reports",
        json={"target_type": "post", "target_id": post["id"], "reason": "spam"},
    )
    assert filed.status_code == 201

    assert client.get(
        "/api/v1/community/reports", headers={"Authorization": f"Bearer {token}"}
    ).status_code == 403


def test_a_requisite_name_is_translated_as_the_handbook_wrote_it(client, db, handbook_html):
    """FIT2102 lists FIT1008 as a prohibition, calling it what it was called then.

    The Handbook's requisite records are snapshots: this one names FIT1008
    "Introduction to computer science", the 2019 title, while FIT1008's own 2026
    page says "Fundamentals of algorithms". We translate the sentence the
    Handbook wrote. Substituting today's title would be putting words in its
    mouth.
    """
    from app.models.translation import MACHINE, PUBLISHED, UNIT, ContentTranslation

    for code in ("FIT2102", "FIT1008"):
        upsert_unit(db, parse_unit_page(handbook_html(code), unit_url(code, 2026)))
    db.add(
        ContentTranslation(
            locale="zh", target_type=UNIT, target_key="FIT2102", field="content",
            provenance=MACHINE, status=PUBLISHED,
            data={"strings": {"Introduction to computer science": "计算机科学导论"}},
        )
    )
    db.commit()

    body = client.get("/api/v1/units/FIT2102", params={"locale": "zh"}).json()
    names = {
        item["code"]: item["name"]
        for group in body["requisites"]
        for item in group["items"]
    }
    assert names["FIT1008"] == "计算机科学导论"


def test_an_untranslated_requisite_keeps_its_english_name(client, db, handbook_html):
    for code in ("FIT2102", "FIT1008"):
        upsert_unit(db, parse_unit_page(handbook_html(code), unit_url(code, 2026)))
    db.commit()

    body = client.get("/api/v1/units/FIT2102", params={"locale": "zh"}).json()
    names = {
        item["code"]: item["name"]
        for group in body["requisites"]
        for item in group["items"]
    }
    assert names["FIT1008"] == "Introduction to computer science"


def test_a_guide_says_which_campus_it_is_for(client, db):
    """An Australian page shown to a Malaysian reader is the wrong country's law.

    A student pass in Malaysia is issued by the Immigration Department through
    EMGS and is not the Australian subclass 500 visa; the work rights on the
    monash.edu pages do not carry over. So the campus travels with the page,
    onto the card as well as into the detail.
    """
    source = get_or_create_source(db, "monash-my", "Monash Malaysia",
                                  "https://www.monash.edu.my")
    page = upsert_seed_page(
        db,
        source=source,
        slug="malaysia-student-pass",
        url="https://www.monash.edu.my/student-services/international-students/student-pass",
        title="Student pass (Monash Malaysia)",
        category="malaysia",
        tags=["malaysia"],
        refresh_tier="stable",
        applies_to="malaysia",
    )
    record_fetch(db, page, clean_page("<h1>Student pass</h1><p>EMGS.</p>",
                                      url=page.canonical_url))
    db.commit()

    detail = client.get("/api/v1/guides/malaysia-student-pass").json()
    assert detail["applies_to"] == "malaysia"
    listing = client.get("/api/v1/guides").json()
    row = next(g for g in listing["results"] if g["slug"] == "malaysia-student-pass")
    assert row["applies_to"] == "malaysia"


def test_a_guide_names_its_publisher_in_the_readers_language(client, db):
    """"Monash University Malaysia" sat in English over 355 Chinese guides."""
    source = get_or_create_source(db, "monash-malaysia", "Monash University Malaysia",
                                  "https://www.monash.edu.my")
    page = upsert_seed_page(
        db, source=source, slug="my-dates", url="https://www.monash.edu.my/dates",
        title="Principal dates", category="fees-dates", tags=["dates"],
        refresh_tier="medium", applies_to="malaysia",
    )
    record_fetch(db, page, clean_page("<h1>Principal dates</h1><p>Dates.</p>",
                                      url=page.canonical_url))
    db.commit()

    def name(locale=None):
        params = {"locale": locale} if locale else {}
        return client.get("/api/v1/guides/my-dates", params=params).json()["source_name"]

    assert name() == "Monash University Malaysia"
    assert name("zh") == "Monash 大学马来西亚校区"
    assert name("ko") == "Monash 대학교 말레이시아 캠퍼스"


def test_guides_narrow_to_one_campus(client, db):
    """A Malaysia reader sees Malaysia pages and the every-campus ones, never
    the Australian fees or visa page; the category counts follow the filter."""
    source = get_or_create_source(db, "monash", "Monash University", "https://www.monash.edu")
    for slug, applies_to in (("fees-au", "australia"), ("fees-my", "malaysia"),
                             ("results-all", "all")):
        page = upsert_seed_page(
            db, source=source, slug=slug, url=f"https://www.monash.edu/{slug}",
            title=f"Fees {slug}", category="fees-dates", tags=["fees"],
            refresh_tier="medium", applies_to=applies_to,
        )
        record_fetch(db, page, clean_page(f"<h1>Fees {slug}</h1><p>How to pay fees.</p>",
                                          url=page.canonical_url))
    db.commit()

    def slugs(**params):
        body = client.get("/api/v1/guides", params=params).json()
        return {g["slug"] for g in body["results"]}, body

    mine, body = slugs(campus="malaysia")
    assert mine == {"fees-my", "results-all"}
    assert {c["key"]: c["count"] for c in body["categories"]}["fees-dates"] == 2
    assert slugs(campus="australia")[0] == {"fees-au", "results-all"}
    assert slugs()[0] == {"fees-au", "fees-my", "results-all"}
    assert slugs(q="fees", campus="malaysia")[0] == {"fees-my", "results-all"}
    assert client.get("/api/v1/guides", params={"campus": "mars"}).status_code == 422


def test_a_page_with_no_campus_stated_is_treated_as_australian():
    """39 of the 40 pages in the seed list are on monash.edu, so that is the
    safe default: a page that arrives without a campus is far likelier to be
    another Australian one than a Malaysian one."""
    from crawler.official.seeds import SEEDS

    assert {s.applies_to for s in SEEDS} <= {"australia", "malaysia", "all"}
    for seed in SEEDS:
        host = "malaysia" if "monash.edu.my" in seed.url else "australia"
        allowed = {host, "all"}
        # monash.edu also carries a few pages about Malaysia itself - the
        # Malaysian graduation ceremonies - and says so in the address.
        if "malaysia" in seed.url.split("monash.edu", 1)[-1].lower():
            allowed.add("malaysia")
        # "all" is for a page that covers every campus - it says so, speaks to
        # Malaysia alongside, or is a University-wide rule. See
        # crawler/official/scope.py.
        assert seed.applies_to in allowed, seed.slug


def test_a_unit_is_found_by_part_of_its_code(client, loaded):
    """A student who half-remembers a code types the half they remember.

    "5215" is FIT5215 to them. Matching only from the start of the code answered
    "no official answer indexed for this yet" for a unit that is indexed.
    """
    body = client.get("/api/v1/units", params={"q": "2102"}).json()
    assert "FIT2102" in {r["unit_code"] for r in body["results"]}

    # The whole-site search reads the same function, so it agrees.
    search = client.get("/api/v1/search", params={"q": "2102"}).json()
    units = next(g for g in search["groups"] if g["kind"] == "handbook")
    assert "FIT2102" in {r["unit_code"] for r in units["results"]}


def test_a_code_match_outranks_a_title_that_merely_resembles_it(client, loaded):
    body = client.get("/api/v1/units", params={"q": "FIT"}).json()
    assert body["results"][0]["unit_code"].startswith("FIT")


def test_a_sentence_is_not_treated_as_a_code_fragment(client, loaded):
    """Only a short run of letters and digits is a code; a phrase is not."""
    body = client.get("/api/v1/units", params={"q": "programming paradigms"}).json()
    assert "FIT2102" in {r["unit_code"] for r in body["results"]}


def test_a_bare_unit_code_answers_with_the_way_in(client, loaded):
    """Typing a code is asking for the unit, not for an essay about it.

    This used to answer with the whole overview, which on a phone is the entire
    first screen - so a reader searching FIT2102 met a wall of prose and never
    scrolled to the unit itself. A table of facts was tried next and filled the
    screen too.
    """
    body = client.post("/api/v1/ask", json={"query": "FIT2102"}).json()
    assert [b["type"] for b in body["blocks"]] == ["link"]
    assert body["blocks"][0]["to"] == "/units/FIT2102"


def test_the_answer_title_is_in_the_readers_language(client, loaded, db):
    """It is the whole visible answer when somebody types a unit code."""
    from app.models.handbook import Unit
    from app.models.translation import HUMAN, PUBLISHED, UNIT, ContentTranslation

    unit = db.query(Unit).filter_by(unit_code="FIT2102").one()
    db.add(
        ContentTranslation(
            locale="zh", target_type=UNIT, target_key="FIT2102", field="content",
            data={"strings": {unit.title: "编程范式"}},
            source_hash=unit.content_hash, status=PUBLISHED, provenance=HUMAN,
        )
    )
    db.commit()

    body = client.post(
        "/api/v1/ask", json={"query": "FIT2102"}, params={"locale": "zh"}
    ).json()
    assert body["title"] == "FIT2102 · 编程范式"


def test_search_results_carry_the_planner_period_tags(client, loaded):
    # The add-unit dialog on /plan tags each result S1/S2 at the plan's campus.
    # FIT2102's fixture spells the period "Semester 2", which has to read as S2
    # just like "Second semester" does.
    body = client.get("/api/v1/units?q=FIT2102&campus=Malaysia").json()
    offerings = body["results"][0]["offerings"]
    assert {o["campus_raw"] for o in offerings} >= {"Malaysia"}
    assert all(o["short"] == "S2" for o in offerings)
    assert all(o["teaching_period_raw"] for o in offerings)


def _plain_unit(code, *, faculty, school=None, offerings=(), has_exam=None, level="Level 1"):
    return Unit(
        unit_code=code,
        title=f"Unit {code}",
        academic_year=2026,
        level=level,
        faculty=faculty,
        school=school,
        subject_prefix=code[:3],
        has_exam=has_exam,
        source_url=f"https://handbook.monash.edu/2026/units/{code}",
        content_hash=f"{code}-test",
        is_active=True,
        offerings=[UnitOffering(campus=c, teaching_period=p) for c, p in offerings],
    )


@pytest.fixture
def faculties(db):
    db.add_all([
        _plain_unit("FIT1001", faculty="Faculty of Information Technology",
                    school="School of Information Technology",
                    offerings=[("Malaysia", "First semester"), ("Clayton", "Second semester")],
                    has_exam=True),
        _plain_unit("FIT1002", faculty="Faculty of Information Technology",
                    school="Department of Data Science and AI",
                    offerings=[("Clayton", "First semester")], has_exam=False),
        _plain_unit("ENG1001", faculty="Faculty of Engineering",
                    school="Malaysia School of Engineering",
                    offerings=[("Malaysia", "Second semester")], has_exam=True, level="Level 2"),
    ])
    db.commit()
    return db


def test_units_filter_by_faculty_and_school(client, faculties):
    by_faculty = client.get("/api/v1/units", params={"faculty": "Faculty of Engineering"}).json()
    assert [r["unit_code"] for r in by_faculty["results"]] == ["ENG1001"]

    by_school = client.get(
        "/api/v1/units", params={"school": "Department of Data Science and AI"}
    ).json()
    assert [r["unit_code"] for r in by_school["results"]] == ["FIT1002"]


def test_units_filter_by_no_prerequisite_listed(client, faculties):
    from app.models.handbook import UnitRequisiteGroup
    from sqlalchemy import select

    db = faculties
    by_code = {u.unit_code: u for u in db.scalars(select(Unit))}
    # A parsed prerequisite, a prerequisite kept only as text, and a prohibition.
    db.add_all([
        UnitRequisiteGroup(unit_id=by_code["FIT1001"].id, requisite_type="prerequisite"),
        UnitRequisiteGroup(unit_id=by_code["ENG1001"].id, requisite_type="prohibition"),
    ])
    db.commit()

    none_listed = client.get("/api/v1/units", params={"no_prereq": "true", "sort": "code"}).json()
    # A prohibition is not a prerequisite: ENG1001 still has none listed.
    assert [r["unit_code"] for r in none_listed["results"]] == ["ENG1001", "FIT1002"]

    listed = client.get("/api/v1/units", params={"no_prereq": "false"}).json()
    assert [r["unit_code"] for r in listed["results"]] == ["FIT1001"]

    # It combines with the other filters, and the counts beside them follow it.
    both = client.get("/api/v1/units", params={"no_prereq": "true", "has_exam": "false"}).json()
    assert [r["unit_code"] for r in both["results"]] == ["FIT1002"]
    counts = client.get("/api/v1/units/facets", params={"no_prereq": "true"}).json()["counts"]
    assert counts["faculty"] == {
        "Faculty of Engineering": 1, "Faculty of Information Technology": 1}


def test_mixed_sort_takes_turns_between_faculties(client, faculties):
    # The electives page shows a dozen units. In code order they would all come
    # from the first prefix; mixed gives every faculty a turn, lowest level first.
    db = faculties
    db.add_all([
        _plain_unit("BUS2001", faculty="Faculty of Business", school="Business School",
                    offerings=[("Malaysia", "First semester")], level="Level 2"),
        _plain_unit("FIT0003", faculty="Faculty of Information Technology",
                    school="School of Information Technology",
                    offerings=[("Malaysia", "First semester")]),
    ])
    db.commit()
    body = client.get("/api/v1/units", params={"sort": "mixed"}).json()
    assert [r["unit_code"] for r in body["results"]] == [
        "ENG1001", "FIT1001", "BUS2001", "FIT1002", "FIT0003"]
    assert body["total"] == 5


def test_exam_status_on_cards_filters_and_counts(client, faculties):
    from app.models.handbook import UnitAssessment
    from sqlalchemy import select

    db = faculties
    by_code = {u.unit_code: u for u in db.scalars(select(Unit))}
    db.add_all([
        # has_exam=True, and the name says final.
        UnitAssessment(unit_id=by_code["FIT1001"].id, number=1, name="1 - Assignment", weight="40"),
        UnitAssessment(unit_id=by_code["FIT1001"].id, number=2, name="Final examination", weight="60"),
        # has_exam=False with a quiz.
        UnitAssessment(unit_id=by_code["FIT1002"].id, number=1, name="Weekly quizzes", weight="20"),
        UnitAssessment(unit_id=by_code["FIT1002"].id, number=2, name="2 - Project", weight="80"),
        # has_exam=True, "Examination" only: not called final.
        UnitAssessment(unit_id=by_code["ENG1001"].id, number=1, name="3 - Examination", weight="50"),
    ])
    db.add_all([
        _plain_unit("BUS1001", faculty="Faculty of Business", school="Business School",
                    offerings=[("Malaysia", "First semester")], has_exam=False),
        _plain_unit("BUS1002", faculty="Faculty of Business", school="Business School",
                    offerings=[("Malaysia", "First semester")], has_exam=None),
    ])
    db.commit()
    bus = db.scalar(select(Unit).where(Unit.unit_code == "BUS1001"))
    db.add(UnitAssessment(unit_id=bus.id, number=1, name="1 - Written", weight="100"))
    db.commit()

    cards = {r["unit_code"]: r for r in client.get(
        "/api/v1/units", params={"sort": "code", "limit": 10}).json()["results"]}
    assert {code: c["exam_status"] for code, c in cards.items()} == {
        "BUS1001": "none", "BUS1002": "unknown", "ENG1001": "exam",
        "FIT1001": "final", "FIT1002": "quiz"}
    assert cards["FIT1001"]["assessment_items"] == [
        {"name": "Assignment", "weight": "40"}, {"name": "Final examination", "weight": "60"}]

    def codes(**params):
        return [r["unit_code"] for r in client.get(
            "/api/v1/units", params={"sort": "code", **params}).json()["results"]]

    assert codes(exam_status="none") == ["BUS1001"]
    assert codes(exam_status="quiz") == ["FIT1002"]
    assert codes(exam_status="exam") == ["ENG1001", "FIT1001"]
    assert codes(exam_status=["none", "unknown"]) == ["BUS1001", "BUS1002"]
    counts = client.get("/api/v1/units/facets").json()["counts"]["exam_status"]
    assert counts == {"none": 1, "quiz": 1, "exam": 2, "unknown": 1}


def test_several_values_in_one_filter_mean_any_of_them(client, faculties):
    body = client.get(
        "/api/v1/units",
        params=[("campus", "Malaysia"), ("campus", "Clayton"), ("level", "Level 2")],
    ).json()
    assert [r["unit_code"] for r in body["results"]] == ["ENG1001"]

    # Still one offering: FIT1002 is not taught at Malaysia in either semester.
    body = client.get(
        "/api/v1/units",
        params=[("campus", "Malaysia"), ("teaching_period", "First semester"),
                ("teaching_period", "Second semester")],
    ).json()
    assert {r["unit_code"] for r in body["results"]} == {"FIT1001", "ENG1001"}


def test_filter_lists_put_the_biggest_value_first(client, faculties):
    body = client.get("/api/v1/units/filters", params={"year": 2026}).json()
    assert body["faculties"] == ["Faculty of Information Technology", "Faculty of Engineering"]
    assert set(body["schools"]) == {
        "School of Information Technology",
        "Department of Data Science and AI",
        "Malaysia School of Engineering",
    }
    assert body["levels"] == ["Level 1", "Level 2"]


def test_filter_labels_come_from_the_glossary_in_every_language(client, faculties):
    """The values stay English for the search; the labels are what the box shows.

    The faculty list on /units used to be labelled by a Chinese-only dictionary
    in the frontend, which knew 75 of the 120 names the Handbook uses: "School
    of Mathematics" sat in English between 管理系 and 药学与制药科学学院.
    """
    zh = client.get("/api/v1/units/filters", params={"year": 2026, "locale": "zh"}).json()
    assert zh["faculties"] == ["Faculty of Information Technology", "Faculty of Engineering"]
    assert zh["labels"]["Faculty of Engineering"] == "工程学院"
    assert zh["labels"]["Malaysia School of Engineering"] == "马来西亚校区工程学院"
    assert zh["labels"]["Malaysia"] == "马来西亚校区"
    assert zh["labels"]["First semester"] == "第一学期"
    # Not in the glossary: no label, and the page falls back to the English.
    assert "Department of Data Science and AI" not in zh["labels"]

    ja = client.get("/api/v1/units/filters", params={"year": 2026, "locale": "ja"}).json()
    assert ja["labels"]["Faculty of Engineering"] == "工学部"
    assert client.get("/api/v1/units/filters", params={"year": 2026}).json()["labels"] == {}


def test_facet_counts_leave_out_their_own_filter(client, faculties):
    counts = client.get(
        "/api/v1/units/facets", params={"year": 2026, "campus": "Malaysia"}
    ).json()["counts"]
    # Ticking Malaysia still says what Clayton would add.
    assert counts["campus"] == {"Malaysia": 2, "Clayton": 2}
    # Every other filter counts within Malaysia only.
    assert counts["faculty"] == {
        "Faculty of Information Technology": 1,
        "Faculty of Engineering": 1,
    }
    assert counts["has_exam"] == {"true": 2}


def test_facet_counts_keep_campus_and_period_on_one_offering(client, faculties):
    counts = client.get(
        "/api/v1/units/facets",
        params={"year": 2026, "teaching_period": "First semester"},
    ).json()["counts"]
    # FIT1001 is at Clayton only in second semester, so first semester at
    # Clayton is FIT1002 alone.
    assert counts["campus"] == {"Malaysia": 1, "Clayton": 1}


def test_facet_counts_follow_the_text_query(client, faculties):
    counts = client.get(
        "/api/v1/units/facets", params={"year": 2026, "q": "ENG1001"}
    ).json()["counts"]
    assert counts["faculty"] == {"Faculty of Engineering": 1}


def test_api_root_reports_the_version_constant(client):
    from app.version import __version__

    assert client.get("/api").json()["version"] == __version__
    assert client.get("/api/openapi.json").json()["info"]["version"] == __version__
