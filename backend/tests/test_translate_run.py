"""Which units a translation pass actually touches, and what it sends to the model.

No database or model here - just the selection logic that used to force every
`--fields all` run to walk the whole catalogue even when only one Handbook
page, like FIT1008's mid-year republish, needed re-translating.
"""
from __future__ import annotations

import threading

import pytest

from crawler.translate.engine import Translator
from crawler.translate.run import _select_codes, years_marker

CATALOGUE = ["FIT1008", "FIT1045", "FIT1055", "FIT2102"]


def test_no_units_filter_returns_everything():
    assert _select_codes(CATALOGUE, None, limit=0) == CATALOGUE


def test_limit_only_applies_without_a_units_filter():
    assert _select_codes(CATALOGUE, None, limit=2) == ["FIT1008", "FIT1045"]


def test_units_filter_scopes_to_the_given_codes():
    assert _select_codes(CATALOGUE, ["FIT1008"], limit=0) == ["FIT1008"]


def test_units_filter_is_case_insensitive_and_trims_whitespace():
    assert _select_codes(CATALOGUE, [" fit1008 ", "fit1055"], limit=0) == [
        "FIT1008", "FIT1055",
    ]


def test_units_filter_ignores_limit():
    """--limit is a full-catalogue safety valve; a --units list is already
    exactly what was asked for, so it is not silently truncated."""
    assert _select_codes(CATALOGUE, ["FIT1008", "FIT1055"], limit=1) == [
        "FIT1008", "FIT1055",
    ]


def test_an_unknown_unit_code_fails_loudly():
    with pytest.raises(ValueError, match="FIT9999"):
        _select_codes(CATALOGUE, ["FIT1008", "FIT9999"], limit=0)


# --- every Handbook year's English is translated -----------------------------



def test_one_year_is_stamped_with_its_own_hash():
    assert years_marker(["abc"]) == "abc"


def test_adding_a_year_changes_the_stamp():
    two = years_marker(["h2027", "h2026"])
    three = years_marker(["h2027", "h2026", "h2025"])
    assert len(two) == 64 and two != "h2027"
    assert three != two


def _translator(calls: list[str]) -> Translator:
    engine = Translator.__new__(Translator)
    engine.locale = "zh"
    engine.workers = 1
    engine._caches = {}
    engine._renderings = {}
    engine._lock = threading.Lock()
    engine.use_scope("handbook")
    engine._translate = lambda text: calls.append(text) or f"<{text}>"
    return engine


def test_primed_strings_are_not_sent_to_the_model_again():
    calls: list[str] = []
    engine = _translator(calls)
    engine.prime({"Students learn to model data.": "学生学习数据建模。"})
    out = engine.many(["Students learn to model data.", "A sentence new in 2025."])
    assert out["Students learn to model data."] == "学生学习数据建模。"
    assert calls == ["A sentence new in 2025."]


def test_a_reviewed_label_is_not_overridden_by_a_stored_machine_string():
    from app.knowledge.structure_zh import STRUCTURE_ZH

    label, reviewed = next(iter(STRUCTURE_ZH.items()))
    engine = _translator([])
    engine.prime({label: "旧的机器译文"})
    assert engine.text(label) == reviewed


def test_the_campus_in_a_title_is_never_the_models_to_translate():
    from crawler.translate.run import _campus_title_ok, translate_title

    calls: list[str] = []
    engine = _translator(calls)
    engine._translate = lambda text: calls.append(text) or "新国际学生常见问题"
    title = "FAQs for new international students (Monash Malaysia)"
    assert translate_title(engine, title, "zh") == "新国际学生常见问题（马来西亚校区）"
    assert calls and not any("Malaysia" in call for call in calls)
    # What the model once returned is recognised as needing another go.
    assert not _campus_title_ok(title, "常见问题解答（新国际学生（Monash Malaysia（马来西亚校区））学生）", "zh")
    assert _campus_title_ok(title, "新国际学生常见问题（马来西亚校区）", "zh")
    assert _campus_title_ok("Results", "成绩", "zh")


def test_reading_list_notes_are_translated_and_citations_are_not():
    from app.knowledge.reading_list import is_note, notes

    for note in (
        "There are required texts for this unit. Required texts are usually available "
        "for purchase through the University Bookstore (https://example.com)",
        "This unit requires access to a laptop that meets minimum specifications",
        "Readings will be provided via Moodle.",
        "Pre-class materials, such as recorded videos and lecture notes.",
        "This can be purchased as an eText - refer to http://www.example.com",
        "A faculty-approved calculator",
        "• Closed toe shoes",
        "You may use the 7th, 6th or 5th edition.",
    ):
        assert is_note(note), note
    for title in (
        "Cormen, T. (2009). Introduction to Algorithms. MIT Press.",
        "The Python Tutorial https://docs.python.org/3/tutorial/",
        "Callister, Materials Science and Engineering (2nd Edition)",
        "Stewart, Calculus: Early Transcendentals (any edition is fine)",
        "Journal of small business management",
        "students/study-resources/qmanual.pdf",
    ):
        assert not is_note(title), title

    assert notes("Lab coat\nSafety glasses for the laboratory") == [
        "Lab coat\nSafety glasses for the laboratory"]
    assert notes("Keith, D.A. (2017) Australian vegetation.\n\nClass copies will be available.") == [
        "Class copies will be available."]
    assert notes("Keith, D.A. (2017) Australian vegetation.") == []


def test_up_to_date_checks_translator_for_resumable_upgrade(db):
    from app.models.translation import MACHINE, UNIT, ContentTranslation

    from crawler.translate.run import _up_to_date

    db.add(ContentTranslation(
        locale="zh",
        target_type=UNIT,
        target_key="FIT2102",
        field="content",
        provenance=MACHINE,
        translator="machine:llm:glm-4.5-flash+glossary",
        source_hash="hash-2026",
        note="fields=all+resources",
        data={"strings": {"a": "甲"}},
    ))
    db.commit()

    assert _up_to_date(db, "zh", UNIT, "FIT2102", "hash-2026", "fields=all+resources")
    assert not _up_to_date(
        db, "zh", UNIT, "FIT2102", "hash-2026", "fields=all+resources",
        translator="machine:llm:gemma4:26b+glossary",
    )
    assert _up_to_date(
        db, "zh", UNIT, "FIT2102", "hash-2026", "fields=all+resources",
        translator="machine:llm:glm-4.5-flash+glossary",
    )


def test_units_named_in_nested_rules_are_sent_for_translation():
    from app.models.handbook import Unit, UnitRequisiteGroup, UnitRequisiteItem

    from crawler.translate.run import unit_strings

    inner = UnitRequisiteGroup(requisite_type="prerequisite", items=[
        UnitRequisiteItem(item_code="MKF1120", item_name="Marketing theory and practice")])
    middle = UnitRequisiteGroup(requisite_type="prerequisite", items=[
        UnitRequisiteItem(item_code="MKC1200", item_name="Principles of marketing")],
        children=[inner])
    outer = UnitRequisiteGroup(requisite_type="prerequisite", children=[middle])
    unit = Unit(unit_code="MKF3200", title="Marketing", requisite_groups=[outer])
    strings = unit_strings(unit, long_prose=False)
    assert "Principles of marketing" in strings
    assert "Marketing theory and practice" in strings
