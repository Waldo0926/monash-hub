"""The change feed behind the bot's "an official page your answer cites changed" alert.

On 2026-12-17 Monash announced free graduation ceremonies on the graduations
page. The crawler would have stored the new text, but the hand-written FAQ and
bot answers kept saying nothing, and nobody was told.
"""
from __future__ import annotations

from datetime import UTC, datetime, timedelta

from app.knowledge.changes import sentence_diff, sentences
from app.knowledge.repository import get_or_create_source, record_fetch, upsert_seed_page
from app.models.knowledge import FaqEntry, OfficialPageVersion
from sqlalchemy import select

OLD = ("Once you've met your course requirements, your award will be conferred. "
       "You'll receive an email invite after conferral.")
NEW = ("Once you've met your course requirements, your award will be conferred. "
       "From 2027, we're removing the upfront graduation ceremony fee. "
       "You'll receive an email invite after conferral.")


def test_sentences_split_on_stops_and_lines():
    assert sentences("One. Two?\n\nThree 三。四") == ["One.", "Two?", "Three 三。", "四"]


def test_the_diff_names_the_new_sentence():
    diff = sentence_diff(OLD, NEW)
    assert diff["added"] == ["From 2027, we're removing the upfront graduation ceremony fee."]
    assert diff["removed"] == []


def test_a_reworded_sentence_shows_old_and_new():
    diff = sentence_diff("RSVP by 7 Feb 2027.", "RSVP by 14 Feb 2027.")
    assert diff == {"added": ["RSVP by 14 Feb 2027."], "removed": ["RSVP by 7 Feb 2027."],
                    "more_added": 0, "more_removed": 0}


def test_a_sentence_that_only_moved_is_not_a_change():
    assert sentence_diff("A. B. C.", "C. A. B.")["added"] == []


def test_a_long_change_is_cut():
    diff = sentence_diff("", " ".join(f"Line {i}." for i in range(20)))
    assert len(diff["added"]) == 8 and diff["more_added"] == 12


def _cleaned(text: str) -> dict:
    import hashlib
    return {"content_hash": hashlib.sha256(text.encode()).hexdigest(), "title": "Graduations",
            "clean_text": text, "blocks": [], "summary": text[:80], "headings": []}


def test_the_feed_lists_a_changed_page_with_the_faq_that_cites_it(client, db):
    source = get_or_create_source(db, "monash-students", "Monash University",
                                  "https://www.monash.edu")
    page = upsert_seed_page(
        db, source=source, slug="graduations-test",
        url="https://www.monash.edu/students/admin/graduations-test",
        title="Graduations", category="graduation", tags=["graduation"],
        refresh_tier="medium",
    )
    record_fetch(db, page, _cleaned(OLD))
    week_ago = datetime.now(UTC) - timedelta(days=7)
    for version in db.scalars(select(OfficialPageVersion).where(
            OfficialPageVersion.page_id == page.id)):
        version.captured_at = week_ago
    db.add(FaqEntry(slug="test-ceremony", question="Does the ceremony cost anything?",
                    answer="...", category="graduation", tags=[], keywords=[],
                    official_page_id=page.id))
    db.flush()
    record_fetch(db, page, _cleaned(NEW))
    db.flush()

    since = (datetime.now(UTC) - timedelta(days=1)).isoformat()
    body = client.get("/api/v1/official-changes", params={"since": since}).json()
    change = next(c for c in body["changes"] if c["slug"] == "graduations-test")
    assert change["added"] == ["From 2027, we're removing the upfront graduation ceremony fee."]
    assert change["faqs"] == [{"slug": "test-ceremony",
                               "question": "Does the ceremony cost anything?"}]

    # Nothing changed after now.
    later = (datetime.now(UTC) + timedelta(minutes=1)).isoformat()
    assert client.get("/api/v1/official-changes", params={"since": later}).json()["changes"] == []


def test_a_page_first_read_in_the_window_is_not_a_change(client, db):
    source = get_or_create_source(db, "monash-students", "Monash University",
                                  "https://www.monash.edu")
    page = upsert_seed_page(
        db, source=source, slug="brand-new-test",
        url="https://www.monash.edu/students/brand-new-test",
        title="New", category="graduation", tags=[], refresh_tier="medium",
    )
    record_fetch(db, page, _cleaned(NEW))
    db.flush()
    since = (datetime.now(UTC) - timedelta(days=1)).isoformat()
    slugs = [c["slug"] for c in client.get(
        "/api/v1/official-changes", params={"since": since}).json()["changes"]]
    assert "brand-new-test" not in slugs


def test_calendar_diff_reports_only_dated_student_milestones():
    from app.knowledge.changes import calendar_diff

    before = [{"type": "table", "rows": [
        ["October 2027", "", ""],
        ["Tue", "5", "Last day to withdraw with Withdrawn showing"],
        ["Wed", "6", "A late payment penalty will apply after this date"],
    ]}]
    after = [{"type": "table", "rows": [
        ["October 2027", "", ""],
        ["Mon", "4", "Last day to withdraw with Withdrawn showing"],
        ["Thu", "7", "A late payment penalty will apply after this date"],
    ]}]
    assert calendar_diff(before, after, 2026) == {
        "added": ["2027-10-04 · Last day to withdraw with Withdrawn showing"], "more_added": 0,
        "removed": ["2027-10-05 · Last day to withdraw with Withdrawn showing"], "more_removed": 0,
    }
