"""What the first night on the new model left behind, and why tonight's run fixes it.

Three things came out of that run: 10 sentences stayed English, ATS3147 showed
an assessment called 练习/s, and the entry requirements page named the same
degrees one way in its headings and another in its paragraphs.
"""
from __future__ import annotations

import threading

from crawler.translate.engine import Translator, stored_ok


def _translator(calls: list[str], scope: str = "handbook") -> Translator:
    engine = Translator.__new__(Translator)
    engine.locale = "zh"
    engine.workers = 1
    engine._caches = {}
    engine._renderings = {}
    engine._lock = threading.Lock()
    engine.use_scope(scope)
    engine._translate = lambda text: calls.append(text) or f"<{text}>"
    return engine


# --- "Exercise/s" ----------------------------------------------------------

def test_the_handbooks_plural_marker_does_not_reach_the_model():
    calls: list[str] = []
    engine = _translator(calls)
    # Without the marker it is the closed list value, with agreed wording.
    assert engine.text("Exercise/s") == "练习"
    assert engine.text("Exercise(s)") == "练习"
    engine.text("In class test/s")
    engine.text("Written exercise/s")
    assert not any("/s" in call or "(s)" in call for call in calls)


def test_a_rate_keeps_its_slash():
    calls: list[str] = []
    engine = _translator(calls)
    engine.text("Data moves at 10 km/s")
    engine.text("A link of 100 bits/s")
    assert any("km/s" in call for call in calls)
    assert any("bits/s" in call for call in calls)


def test_a_marker_the_model_copied_is_taken_off():
    engine = _translator([])
    engine._translate = lambda text: "书面练习/s"
    assert engine.text("Short written piece") == "书面练习"


def test_a_stored_translation_with_the_marker_is_done_again():
    assert not stored_ok("Exercise/s", "练习/s")
    assert not stored_ok("Report(s)", "报告（s）")
    assert stored_ok("Exercise/s", "练习")


def test_the_entry_page_rows_stored_last_night_are_done_again():
    heading = (
        "Doctor of Philosophy (PhD), Master of Philosophy and other "
        "Higher Degrees by Research Courses"
    )
    assert not stored_ok(heading, "哲学 (PhD)、哲学硕士及其他研究型高级学位课程博士")
    assert stored_ok(heading, "哲学博士 (PhD)、哲学硕士及其他研究型高级学位课程")
    assert not stored_ok("Postgraduate Coursework Courses", "研究生授课型课程学位课程")
    assert stored_ok("Postgraduate Coursework Courses", "研究生授课型学位课程")
    # One degree's own name still ends in its award.
    assert stored_ok("Doctor of Philosophy (Arts)", "哲学博士（文学）")


# --- the entry requirements page -------------------------------------------

def test_a_heading_that_lists_several_degrees_is_not_read_as_one():
    from app.knowledge.degrees import compose

    heading = (
        "Doctor of Philosophy (PhD), Master of Philosophy and other "
        "Higher Degrees by Research Courses"
    )
    assert compose(heading, "zh", lambda s: "哲学") is None
    # A comma inside one degree's own name is still fine.
    assert compose(
        "Bachelor of Politics, Philosophy and Economics", "zh", lambda s: "政治、哲学与经济学"
    ) == "政治、哲学与经济学学士"


def test_the_entry_page_uses_the_sites_own_degree_names():
    engine = _translator([], scope="general")
    coursework = engine.text("Postgraduate Coursework Courses") or ""
    research = engine.text("Doctor of Philosophy (PhD), Master of Philosophy and other "
                           "Higher Degrees by Research Courses") or ""
    assert "授课型学位课程" in coursework and "授课型课程学位课程" not in coursework
    # The paragraph under it says 哲学博士 (PhD), and now so does the heading.
    assert research.startswith("<哲学博士 (PhD)")


# --- sentences that stayed English -----------------------------------------

def _row(db, strings, **data):
    from app.models.translation import MACHINE, UNIT, ContentTranslation

    from crawler.translate.run import TRANSLATOR_NAME

    db.add(ContentTranslation(
        locale="zh", target_type=UNIT, target_key="ATS3147", field="content",
        provenance=MACHINE, translator=TRANSLATOR_NAME, source_hash="h",
        note="fields=all+full-handbook", data={"strings": strings, **data},
    ))
    db.commit()


def _data(db):
    from app.models.translation import UNIT, ContentTranslation
    from sqlalchemy import select

    return db.scalar(select(ContentTranslation.data).where(
        ContentTranslation.target_type == UNIT, ContentTranslation.target_key == "ATS3147"))


def test_an_up_to_date_unit_still_tries_its_missing_sentences(db):
    from app.models.translation import UNIT

    from crawler.translate.run import _to_retry

    _row(db, {"Overview.": "概述。", "Exercise/s": "练习/s"})
    wanted = ["Overview.", "Exercise/s", "A sentence the model missed."]
    assert _to_retry(db, "zh", UNIT, "ATS3147", wanted) == [
        "Exercise/s", "A sentence the model missed."]


def test_a_sentence_that_keeps_failing_is_given_up_on(db):
    from app.models.translation import UNIT

    from crawler.translate.run import MAX_RETRIES, _to_retry, store

    _row(db, {"Overview.": "概述。"})
    missing = "A sentence the model always times out on."
    for _ in range(MAX_RETRIES):
        assert _to_retry(db, "zh", UNIT, "ATS3147", [missing]) == [missing]
        store(db, locale="zh", target_type=UNIT, target_key="ATS3147", strings={},
              source_hash="h", scope="fields=all+full-handbook", attempted=[missing])
        db.commit()
    assert _to_retry(db, "zh", UNIT, "ATS3147", [missing]) == []
    assert _data(db)["strings"] == {"Overview.": "概述。"}


def test_a_retry_that_works_clears_the_count(db):
    from app.models.translation import UNIT

    from crawler.translate.run import store, string_id

    missing = "A sentence the model missed."
    _row(db, {"Overview.": "概述。"}, failed={string_id(missing): 1}, others=["x"])
    store(db, locale="zh", target_type=UNIT, target_key="ATS3147",
          strings={missing: "模型漏掉的句子。"}, source_hash="h",
          scope="fields=all+full-handbook", attempted=[missing])
    db.commit()
    data = _data(db)
    assert data["strings"][missing] == "模型漏掉的句子。"
    assert "failed" not in data
    assert data["others"] == ["x"]


def test_a_broken_translation_is_dropped_when_its_retry_fails(db):
    from app.models.translation import UNIT

    from crawler.translate.run import store

    _row(db, {"Overview.": "概述。", "Exercise/s": "练习/s"})
    store(db, locale="zh", target_type=UNIT, target_key="ATS3147", strings={},
          source_hash="h", scope="fields=all+full-handbook", attempted=["Exercise/s"])
    db.commit()
    # English is shown instead, which is what AGENTS.md asks for.
    assert _data(db)["strings"] == {"Overview.": "概述。"}


def test_a_wrong_sense_the_model_repeats_is_kept_and_given_up_on(db):
    from app.models.translation import UNIT

    from crawler.translate.run import MAX_RETRIES, _to_retry, store

    source = "Interpret the results of data analysis"
    _row(db, {source: "解释数据分析的成绩"})
    for _ in range(MAX_RETRIES):
        assert _to_retry(db, "zh", UNIT, "ATS3147", [source]) == [source]
        store(db, locale="zh", target_type=UNIT, target_key="ATS3147",
              strings={source: "解读数据分析的成绩"}, source_hash="h",
              scope="fields=all+full-handbook", attempted=[source])
        db.commit()
    assert _to_retry(db, "zh", UNIT, "ATS3147", [source]) == []
    assert _data(db)["strings"] == {source: "解读数据分析的成绩"}
