"""Sentences the checks turned down although their translation was right.

After the night of 2026-12-29, 26 sentences were still English and 18 page
summaries had never been sent, while 124 good degree names were sent again
every night. The replies below are what the model really wrote.
"""
from __future__ import annotations

import threading
from types import SimpleNamespace

import pytest
from app.knowledge.degrees import read_as_one_wrongly
from app.knowledge.glossary import fact_lost, facts_kept, refused
from app.models.translation import MACHINE, UNIT, ContentTranslation
from sqlalchemy import select

from crawler.translate import llm
from crawler.translate.engine import Translator, english_left, has_words, stored_ok
from crawler.translate.run import (
    CHECKS_VERSION,
    MAX_RETRIES,
    TRANSLATOR_NAME,
    _to_retry,
    page_strings,
    store,
    string_id,
    translate_strings,
)

MAKE_UP = "Opportunities to make up missed scheduled CLEs may not be available."
MAKE_UP_ZH = "可能无法提供补修错过的预定 CLE 的机会。"


def _translator(reply) -> Translator:
    """The chat model engine, with ``reply`` in place of the model."""
    engine = Translator.__new__(Translator)
    engine.locale = "zh"
    engine.engine = "llm"
    engine.workers = 1
    engine._caches = {}
    engine._renderings = {}
    engine._lock = threading.Lock()
    engine.use_scope("handbook")
    engine._translate = lambda text: reply(text.rsplit("TEXT:\n", 1)[-1])
    return engine


# --- double degrees --------------------------------------------------------

@pytest.mark.parametrize("source, translated", [
    ("Bachelor of Business and Commerce and Bachelor of Computer Science",
     "商务与商业学士和计算机科学学士"),
    ("Bachelor of Commerce / Bachelor of Politics, Philosophy and Economics",
     "商学学士 / 政治、哲学与经济学学士"),
    ("Master of Global Business / Master of Management", "全球商务硕士 / 管理学硕士"),
    ("Bachelor of Laws (Honours) and Bachelor of Science", "法学荣誉学士和理学学士"),
])
def test_a_double_degree_named_right_is_kept(source, translated):
    assert not read_as_one_wrongly(source, translated)
    assert stored_ok(source, translated)


@pytest.mark.parametrize("source, translated", [
    ("Doctor of Philosophy (PhD), Master of Philosophy and other Higher Degrees by "
     "Research Courses", "哲学 (PhD)、哲学硕士及其他研究型高级学位课程博士"),
    ("Bachelor of Business and Commerce and Bachelor of Computer Science",
     "商务与商业和计算机科学学士"),
    ("Bachelor of Laws (Honours) and Bachelor of Science", "法学（荣誉）和理学学士"),
])
def test_two_degrees_read_as_one_are_still_caught(source, translated):
    assert read_as_one_wrongly(source, translated)


# --- "not available" is not the model declining ----------------------------

@pytest.mark.parametrize("source, translated", [
    (MAKE_UP, MAKE_UP_ZH),
    ("They often fail to deliver efficient outcomes.", "它们往往无法提供高效的结果。"),
])
def test_what_is_not_available_may_be_said_to_be_so(source, translated):
    assert not refused(source, translated)
    assert facts_kept(source, translated)


@pytest.mark.parametrize("source, translated", [
    ("Meeting link", "无法提供该会议的链接。"),
    ("Do not share the meeting link", "我无法提供该会议的链接。"),
    ("Do not share the meeting link", "很抱歉，无法处理。"),
])
def test_a_refusal_is_still_a_refusal(source, translated):
    assert fact_lost(source, translated) == "refusal"


def test_an_abbreviation_glued_to_a_word_of_the_source_is_not_invented():
    source = "Evaluate research. TRUEDesign and justify an ethical study."
    assert llm.acceptable_reply(source, "评估研究。TRUE设计并论证一项合乎伦理的研究。")
    assert llm.acceptable_reply("Please see theEOI-MADA site (6CP).", "请看 EOI-MADA 网站（6 CP）。")
    assert llm.unacceptable("Submit the LKM form.", "提交 LLM 表格。") == "abbreviation"


# --- footnotes -------------------------------------------------------------

def test_a_footnote_is_kept_with_its_mark():
    engine = _translator(lambda text: {"The elective can be taken as a sequence.":
                                       "选修课可以按系列修读。"}[text])
    joined = "* The elective can be taken as a sequence."
    out = translate_strings(engine, [joined], {
        joined: ("*", "The elective can be taken as a sequence.")})
    assert out == {joined: "* 选修课可以按系列修读。"}


def test_the_number_of_a_note_survives_a_model_that_drops_it():
    engine = _translator({"Scores may change.": "分数可能变化。",
                          "TOEFL is not accepted.": "不接受托福。"}.__getitem__)
    assert engine.text("1 Scores may change.\n4 TOEFL is not accepted.") == (
        "1 分数可能变化。\n4 不接受托福。")


def test_a_school_may_be_named_the_chinese_way_round():
    engine = _translator(lambda text: "可在信息技术学院内修读。")
    assert engine.text("Taken within the School of Information Technology.") == (
        "可在信息技术学院内修读。")


# --- summaries cut at a space ----------------------------------------------

def test_a_summary_that_ends_in_a_space_is_sent_and_stored():
    page = SimpleNamespace(title="Dates", summary="Census date | Last day to ", blocks=[])
    wanted = page_strings(page)
    assert wanted == ["Dates", "Census date | Last day to"]
    engine = _translator(lambda text: "已翻译")
    assert set(translate_strings(engine, wanted, {})) == set(wanted)


# --- what was turned down, and why -----------------------------------------

def _row(db, **data):
    db.add(ContentTranslation(
        locale="zh", target_type=UNIT, target_key="NUR2226", field="content",
        provenance=MACHINE, translator=TRANSLATOR_NAME, source_hash="h",
        note="fields=all+full-handbook", data={"strings": {"Overview.": "概述。"}, **data}))
    db.commit()


def _data(db) -> dict:
    return db.scalar(select(ContentTranslation.data).where(
        ContentTranslation.target_key == "NUR2226"))


def _store(db, engine, wanted):
    store(db, locale="zh", target_type=UNIT, target_key="NUR2226", strings=engine.many(wanted),
          source_hash="h", scope="fields=all+full-handbook", attempted=wanted,
          rejections=engine.rejections)
    db.commit()


def test_the_check_and_the_reply_are_kept_until_a_retry_works(db):
    from crawler.translate.rejected import rejected

    _row(db)
    source = "Bring the letter with you."
    _store(db, _translator(lambda text: "很抱歉，我无法提供链接。"), [source])
    found = list(rejected(db, check="refusal"))
    assert [(row["target_key"], row["source"], row["checks"], row["tries"]) for row in found] == [
        ("NUR2226", source, ["refusal"], 1)]
    assert "无法提供" in found[0]["reply"]
    assert not list(rejected(db, check="currency"))

    _store(db, _translator(lambda text: "请带上信件。"), [source])
    assert "rejected" not in _data(db) and "failed" not in _data(db)


def test_the_line_that_stayed_english_inside_a_translation_is_kept(db):
    _row(db)
    bad = "Bring the letter with you."
    source = f"Wear warm clothes.\n{bad}"
    _store(db, _translator(
        lambda text: "穿暖和些。" if "warm" in text else "很抱歉，我无法提供链接。"), [source])
    data = _data(db)
    assert data["strings"][source] == f"穿暖和些。\n{bad}"
    assert data["rejected"][string_id(source)]["source"] == bad
    assert data["failed"] == {string_id(source): 1}


def test_an_english_line_inside_a_translation_is_tried_again_up_to_the_limit(db):
    bad = "You will explore how modern computing is built."
    source = f"Welcome.\n{bad}"
    _row(db, strings={source: f"欢迎。\n{bad}"})
    for _ in range(MAX_RETRIES):
        assert _to_retry(db, "zh", UNIT, "NUR2226", [source]) == [source]
        _store(db, _translator(lambda text: "欢迎。" if "Welcome" in text else text), [source])
        # The Chinese it does have stays on the page in the meantime.
        assert _data(db)["strings"][source] == f"欢迎。\n{bad}"
    assert _to_retry(db, "zh", UNIT, "NUR2226", [source]) == []


def test_the_english_line_goes_when_the_retry_works(db):
    bad = "You will explore how modern computing is built."
    source = f"Welcome.\n{bad}"
    _row(db, strings={source: f"欢迎。\n{bad}"})
    engine = _translator(lambda text: "欢迎。" if "Welcome" in text else "你将探索现代计算的构成。")
    engine.prime(_data(db)["strings"])
    _store(db, engine, [source])
    assert _data(db)["strings"][source] == "欢迎。\n你将探索现代计算的构成。"
    assert "failed" not in _data(db)


@pytest.mark.parametrize("source, target, left", [
    ("Read it.\nYou will explore how it is built.", "阅读。\nYou will explore how it is built.", True),
    ("One. Please see the site for more details.", "一。Please see the site for more details.", True),
    ("Go to https://monash.edu/a-long-path-with-many-words",
     "前往 https://monash.edu/a-long-path-with-many-words", False),
    ("See Monash Abroad.\nMonash Abroad", "见 Monash Abroad。\nMonash Abroad", False),
])
def test_only_whole_english_sentences_count_as_left(source, target, left):
    assert english_left(source, target) is left


def test_economics_101_may_be_called_an_introduction():
    assert facts_kept("MMD1690 Economics 101", "MMD1690 经济学入门")
    assert not facts_kept("Room 101", "房间")


def test_sentences_older_checks_gave_up_on_are_tried_again(db):
    _row(db, failed={string_id(MAKE_UP): MAX_RETRIES})
    assert _to_retry(db, "zh", UNIT, "NUR2226", [MAKE_UP]) == [MAKE_UP]


def test_counts_made_by_these_checks_still_stop_a_retry(db):
    _row(db, failed={string_id(MAKE_UP): MAX_RETRIES}, checks=CHECKS_VERSION)
    assert _to_retry(db, "zh", UNIT, "NUR2226", [MAKE_UP]) == []


@pytest.mark.parametrize("source, words", [
    ("MGX5890", False), ("SSA-02 - 30", False), ("SS-S1-01", False),
    ("• EDF5610 https://handbook.monash.edu/current/units/EDF5610", False),
    ("ATTENDANCE", True), ("FIT1008 or FIT2085", True), ("Semester 2 (S2-01)", True),
])
def test_a_list_entry_that_is_only_codes_is_not_a_missed_sentence(source, words):
    assert has_words(source) is words


def test_exclusion_is_expulsion_only_where_the_sentence_says_so():
    from app.knowledge.glossary import HANDBOOK, TERMS, protect, terms_in

    expelled = TERMS["exclusion"]["zh"]

    def pinned(text: str) -> bool:
        found = expelled in [agreed for _written, agreed in terms_in(text, "zh")]
        # Both engines have to agree: one is given the terms, one the masks.
        assert found == (expelled in protect(text, "zh")[1])
        return found

    for text in (
        "Exclusion",
        "Exclusion: Implications for international students",
        "Cheating could result in suspension or exclusion from the University.",
        "the date of your exclusion",
        "exclusion due to unsatisfactory academic progress",
        "provide advice about appeals against exclusion.",
    ):
        assert pinned(text), text
        assert stored_ok(text, expelled), text
    for text in (
        "While some are welcomed, others encounter racisms and exclusion.",
        "the principle of inclusion-exclusion, Mobius inversion",
        "may result in exclusion from the laboratory class.",
        "you may have a three-year exclusion period imposed",
        "Eligibility criteria and exclusions",
        "You can appeal the result. The unit covers poverty and exclusion.",
    ):
        assert not pinned(text), text
        # Stored before the rule: translated again on the next run.
        assert not stored_ok(text, f"某某{expelled}"), text
        assert stored_ok(text, "某某排斥"), text

    assert ("discipline", "学科") in terms_in(
        "exclusion in the discipline", "zh", scope=HANDBOOK)
