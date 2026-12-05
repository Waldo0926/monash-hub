"""The terms the machine is not allowed to decide.

These are the words that cost a student money or a semester when they are
wrong, so the tests are about the specific renderings, not about the mechanism
in general.
"""
from __future__ import annotations

import pytest
from app.knowledge.glossary import (
    ENUMS,
    GENERAL,
    KEEP_IN_ENGLISH,
    LOCALES,
    STRUCTURE,
    STRUCTURE_TERMS,
    TERMS,
    has_verbatim,
    is_only_placeholders,
    placeholder,
    placeholders_survived,
    protect,
    rendered_verbatim,
    restore,
    whole_value,
)


def test_every_term_covers_every_locale():
    missing = {
        term: [code for code in LOCALES if code not in translations]
        for term, translations in {**TERMS, **ENUMS}.items()
        if any(code not in translations for code in LOCALES)
    }
    assert missing == {}


def test_no_entry_translates_to_itself_by_accident():
    """A translation identical to the English is a gap wearing a costume.

    Except where it is deliberate: "Moodle" is called Moodle in every language a
    student will see it in, and translating it would make the app and the
    official site impossible to line up.
    """
    same = {
        term for term, values in TERMS.items()
        if values["zh"].strip().lower() == term.strip().lower()
    }
    assert same == set(KEEP_IN_ENGLISH)


def test_a_grade_name_is_a_whole_value_and_not_a_word_in_a_sentence():
    """*Distinction* and *Credit* are ordinary English before they are grades.

    As terms they reached inside sentences: a unit on the laws of armed conflict
    came back with 战斗人员与平民之间的 Distinction（优等）, and the grade itself
    was 信贷 - a bank's credit.
    """
    assert whole_value("Credit", "zh") == "Credit（良好）"
    assert whole_value("Distinction", "zh") == "Distinction（优等）"

    for sentence in (
        "the distinction between combatants and civilians",
        "draw a distinction between theory and practice",
        "credit risk modelling and credit scoring",
    ):
        masked, kept = protect(sentence, "zh")
        assert restore(masked, kept) == sentence


def test_the_plural_of_a_computing_term_is_still_that_term():
    """Chinese does not inflect for number, so masking the plural is right."""
    masked, kept = protect("computer architectures and paradigms", "zh")
    assert "计算机体系结构" in restore(masked, kept)


def test_architecture_is_a_building_or_a_machine_depending_on_the_unit():
    """Both readings are right somewhere in this Handbook.

    ARC1002 really is about buildings; FIT3159 is not, and was published as
    电脑建筑学 - a degree in computer buildings. Bare "architecture" is left
    alone because pinning it would break every ARC unit; the computing senses
    are pinned as whole phrases, which longest-match-first resolves.
    """
    for source, expected in (
        ("Computer architecture", "计算机体系结构"),
        ("Software architecture", "软件架构"),
        ("Network architecture", "网络架构"),
    ):
        masked, kept = protect(source, "zh")
        assert restore(masked, kept) == expected, source

    # And the building sense survives untouched.
    for source in ("Architecture design studio 4", "Renaissance art and architecture"):
        masked, kept = protect(source, "zh")
        assert "建筑" in restore(masked, kept), source


def test_the_longer_architecture_phrase_wins():
    """Otherwise "computer" and "architecture" are protected separately and the
    computing sense never fires."""
    _masked, terms = protect("Computer architecture and networks", "zh")
    assert "计算机体系结构" in terms
    assert "建筑学" not in terms


def test_an_email_address_never_reaches_the_translator():
    """servicedesk@Monash.edu was published as 服务台@Monash.edu."""
    masked, kept = protect("email servicedesk@Monash.edu with CUP merge", "zh")
    assert "servicedesk" not in masked
    assert "servicedesk@Monash.edu" in restore(masked, kept)


def test_re_enrolment_is_not_matched_as_enrolment():
    masked, kept = protect("under Enrolment/Re-enrolment in WES", "zh")
    assert "Re-" not in restore(masked, kept)


def test_placeholders_are_distinct_past_the_alphabet():
    tokens = [placeholder(i) for i in range(60)]
    assert len(set(tokens)) == 60
    assert tokens[0] == "Zqa" and tokens[25] == "Zqz" and tokens[26] == "Zqaa"


def test_placeholders_are_letters_only():
    # Digits get rewritten by the model - XX1XX came back as X22XX - so a
    # placeholder must not contain any.
    assert all(token.isalpha() for token in (placeholder(i) for i in range(40)))


@pytest.mark.parametrize(
    "source,expected",
    [
        # English first, matching the reviewed translations: a student meets
        # this term in English in WES and on every official page.
        ("census date", "census date（学籍统计日）"),
        ("credit points", "学分"),
        ("hurdle", "及格门槛"),
        ("prerequisite", "先修课程"),
        ("prohibition", "禁修课程"),
        ("intermission", "休学（intermission）"),
    ],
)
def test_the_dangerous_terms_have_agreed_wording(source, expected):
    assert TERMS[source]["zh"] == expected


def test_protect_and_restore_round_trip():
    source = "The census date is the last day you can withdraw from a unit."
    masked, terms = protect(source, "zh")
    assert "census date" not in masked
    assert "Zqa" in masked
    restored = restore(masked, terms)
    assert "census date（学籍统计日）" in restored
    assert "课程" in restored


def test_longest_term_wins():
    _masked, terms = protect("your weighted average mark matters", "zh")
    # Not "mark" on its own, which is also a term.
    assert terms[0] == "加权平均分（WAM）"
    assert len(terms) == 1


def test_restore_does_not_confuse_zqa_with_zqaa():
    replacements = [f"T{i}" for i in range(30)]
    masked = " ".join(placeholder(i) for i in range(30))
    restored = restore(masked, replacements)
    assert restored.split() == replacements


def test_a_string_of_only_terms_never_reaches_the_model():
    # Asked to translate the bare token "Zqa" the model answers 兹卡.
    masked, _ = protect("Programming paradigms", "zh")
    assert is_only_placeholders(masked)


def test_prose_still_needs_the_model():
    masked, _ = protect("This unit explores the history of the census date.", "zh")
    assert not is_only_placeholders(masked)


@pytest.mark.parametrize(
    "value,expected",
    [
        ("Exercise", "练习"),          # not 锻炼, which is physical exercise
        ("Threshold", "分数门槛"),      # not 阈值, which is a numeric threshold
        ("Level 2", "第 2 级"),
        ("First semester", "第一学期"),
        ("Quiz / Test", "小测 / 测验"),
        ("Masters by research", "研究型硕士学位"),
        ("PG Masters", "授课型硕士学位"),
        ("PG Grad Cert / Grad Dip", "研究生证书／研究生文凭"),
        ("UG diploma", "本科文凭"),
        ("Doctorate by research", "研究型博士学位"),
    ],
)
def test_closed_list_values_are_exact(value, expected):
    assert whole_value(value, "zh") == expected


def test_an_unknown_value_has_no_agreed_wording():
    assert whole_value("Some unit-specific assessment name", "zh") is None


def test_institution_names_are_left_in_english():
    # A student looking for the building needs the name on the building.
    assert whole_value("Bendigo", "zh") == "Bendigo"


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("Level 7 - Bachelor Degree / Level 7 - Bachelor Degree", "第 7 级 · 学士学位"),
        (
            "Level 8 - Bachelor Honours Degree / Level 7 - Bachelor Degree",
            "第 8 级 · 荣誉学士学位 / 第 7 级 · 学士学位",
        ),
        # Whole values that happen to contain the separator are still whole values.
        ("Quiz / Test", "小测 / 测验"),
        ("PG Grad Cert / Grad Dip", "研究生证书／研究生文凭"),
        # Half known is not known.
        ("Level 7 - Bachelor Degree / Level 11 - Something new", None),
    ],
)
def test_a_double_degree_level_is_translated_half_by_half(value, expected):
    assert whole_value(value, "zh") == expected


def test_term_and_semester_are_different_words_in_korean():
    # Both used to be N학기, so Term 1 and First semester read the same.
    assert whole_value("Term 1", "ko") != whole_value("First semester", "ko")
    assert whole_value("Teaching period 1", "ko") != whole_value("First semester", "ko")


def test_a_lost_placeholder_is_detectable():
    """The model sometimes transliterates the token instead of copying it.

    "What is Zqa?" came back as 什么是兹卡? on a live page. Restoring cannot find
    the token, so the reader was shown a nonsense word where a term should be.
    The engine checks for this and keeps the English instead.
    """
    assert placeholders_survived("学业进度审查是什么东西? Zqa", 1) is True
    assert placeholders_survived("什么是兹卡?", 1) is False
    assert placeholders_survived("Zqa 和 兹卡b", 2) is False


@pytest.mark.parametrize(
    "name",
    ["Monash", "Monash Abroad", "Monash Connect", "Monash Online", "Monash Indonesia"],
)
def test_the_universitys_own_names_keep_their_english(name):
    """Monash reads as *money* to the model.

    "Monash Abroad", the office a student goes to about exchange, was
    published as 国外货币 - foreign currency - as the heading of the study
    abroad guide, and the unit code MON1001 as 货币1001. The name never
    reaches the model, and what comes back still has the name in it.
    """
    masked, kept = protect(name, "zh")
    assert is_only_placeholders(masked)
    assert name in restore(masked, kept)


def test_a_service_says_what_it_is():
    # The name is what a student matches; the bracket is what it means.
    assert TERMS["Monash Abroad"]["zh"] == "Monash Abroad（海外学习与交换）"
    assert TERMS["Monash"]["zh"] == "Monash"


def test_a_faculty_is_named_not_described():
    # 法学院：, with the colon copied off "School of", was what the page said.
    assert TERMS["Faculty of Law"]["zh"] == "法学院"
    assert TERMS["Faculty of Information Technology"]["zh"] == "信息技术学院"


def test_a_period_inside_a_label_is_pinned_too():
    """ENUMS pins these as whole values; on the dates pages they arrive inside
    a label, where the model read Trimester 1 as 三月一日 and Semester 2 as
    学士2."""
    masked, kept = protect("Trimester 1 (Faculty of Law units only)", "zh")
    # "Faculty of Law units only" is a term of its own now, so the qualifier is
    # one agreed phrase rather than two words with an "only" left between them.
    assert kept == ["第 1 学段", "仅限法学院课程"]
    assert "Trimester" not in masked


@pytest.mark.parametrize(
    "source,expected",
    [
        ("1 Apr 2026", "2026年4月1日"),          # was 2026年4月1日（英语）.
        ("1 Aug 2024", "2024年8月1日"),          # was 2024年8月1日纽约
        ("10 Apr", "4月10日"),                   # was 4月10日，纽约
        ("1 Jul – 30 Sep 2026", "2026年7月1日至9月30日"),  # was 2026年9月30日
        ("3–7 Jun 2026", "2026年6月3日至7日"),
        ("1 Nov 2027 – 11 Feb 2028", "2027年11月1日至2028年2月11日"),
        ("11.55pm", "23:55"),
        ("12.30am", "00:30"),                    # midnight, not noon
        ("5am", "05:00"),                        # was 下午5点, twelve hours out
    ],
)
def test_a_date_or_a_time_is_arithmetic_not_translation(source, expected):
    assert rendered_verbatim(source, "zh") == expected


@pytest.mark.parametrize("code", ["MON1001", "ATS1192", "S2-01", "MO-TP1-01"])
def test_a_code_is_kept_exactly_as_it_arrived(code):
    # ATS1192 came back as 1192奥地利先令: ATS was the Austrian schilling.
    assert rendered_verbatim(code, "zh") == code
    masked, kept = protect(code, "zh")
    assert is_only_placeholders(masked) and restore(masked, kept) == code


def test_a_sentence_keeps_its_dates_out_of_the_models_reach():
    masked, kept = protect("Applications close at 11.59pm for semester two (S2-01)", "zh")
    assert "11.59pm" not in masked and "S2-01" not in masked
    assert "23:59" in kept and "S2-01" in kept and "第二学期" in kept


def test_a_month_needs_its_capital_to_be_a_date():
    # "3 may be enough" is a sentence, not the third of May.
    assert not has_verbatim("3 may be enough to pass")
    assert has_verbatim("3 May 2026")


def test_the_frontend_dictionary_agrees_with_the_glossary():
    """The filter dropdown and the unit card must not name the same thing twice.

    Facet values come back from ``/units/filters`` in English and are labelled
    by ``frontend/i18n/handbook-terms.ts``; the values on a unit card come back
    already translated, through ENUMS. Two dictionaries for one closed list, and
    they had drifted on 37 of the 66 entries they share - including a straight
    swap, where *Term 1* was 第 1 学段 in the filter and *Trimester 1* was
    第 1 学段 on the card. Term and Trimester have different census dates.
    """
    import re
    from pathlib import Path

    source = (
        Path(__file__).resolve().parents[2] / "frontend" / "i18n" / "handbook-terms.ts"
    ).read_text(encoding="utf-8")

    disagree = {}
    blocks = re.findall(r"const (zh|ja|ko)\w*: Dictionary = \{(.*?)\n\}", source, re.S)
    assert {locale for locale, _ in blocks} == {"zh", "ja", "ko"}
    for locale, body in blocks:
        for key, written in re.findall(r"\n\s*'([^']+)':\s*'([^']*)'", body):
            agreed = ENUMS.get(key, {}).get(locale)
            if agreed and agreed != written:
                disagree[(locale, key)] = (written, agreed)
    assert disagree == {}


def test_a_term_pinned_in_the_singular_is_pinned_in_the_plural():
    """BPS3072 told students to write a 封面信 - a letter for a book cover.

    "cover letter" was in the glossary and "cover letters" was not, so the
    mask skipped the only form the sentence actually used. Possessives failed
    the same way.
    """
    from app.knowledge.glossary import MASKS, protect

    for phrase, expected in (
        ("writing resumes and cover letters", "求职信"),
        ("meet all hurdle requirements", "及格门槛要求"),
        ("check the census dates", "census dates（学籍统计日）"),
        ("laboratories and field trips", "实地考察"),
        ("this unit's credit points", "学分"),
        ("the unit’s learning outcomes", "学习成果"),
    ):
        _, replacements = protect(phrase, "zh", MASKS[0])
        assert any(expected in r for r in replacements), (phrase, replacements)


def test_a_monash_name_has_no_plural():
    """The December 2026 graduations page says "Graduating from Monash connects
    you to a global alumni network". The plural rule made that "Monash Connects",
    so the sentence came back about the student services centre.
    """
    from app.knowledge.glossary import MASKS, protect

    masked, replacements = protect(
        "Graduating from Monash connects you to a global alumni network.", "zh", MASKS[0]
    )
    assert "connects" in masked
    assert not any("Monash Connect" in r for r in replacements)
    # The name itself, and its possessive, are still pinned.
    for phrase in ("Ask Monash Connect for help.", "Monash Connect's opening hours"):
        _, replacements = protect(phrase, "zh", MASKS[0])
        assert any("Monash Connect（学生服务中心）" in r for r in replacements), phrase


def test_the_plural_rules_do_not_invent_matches():
    """"unites" is not the plural of "unit", and a loose ``e?s`` said it was.

    The ambiguous plurals are the other half: "reactive intermediates" is not
    中级, so those terms stay singular-only and the model reads the plural from
    context.

    "computer architectures" used to be in this list for the same reason - the
    only term was a bare "architecture" rendering 建筑学, so masking the plural
    made it a building. Now that the computing sense is its own term the plural
    is correct to mask, and it is asserted below instead.
    """
    from app.knowledge.glossary import MASKS, protect

    for phrase, forbidden in (
        ("the unit unites two disciplines", "unites"),
        ("reactive intermediates and stereochemistry", "intermediates"),
        ("the pathologies driving it forward", "pathologies"),
        ("modern trade theory and its extensions", "extensions"),
    ):
        masked, _ = protect(phrase, "zh", MASKS[0])
        assert forbidden in masked, (phrase, masked)


# --- terms whose sense depends on the kind of page ---------------------------
#
# "major" is an academic major in the prose describing a degree and the ordinary
# adjective nearly everywhere else. Measured over the live corpus: every one of
# the ~400 uses in course and container descriptions is the noun, and in unit
# overviews it is "major research", "major themes", "major issues". Pinning it
# outright breaks the second set; leaving it breaks the first, which is how
# "complete a major or minor" reached the site as 少校或未成年人 - an army rank
# and a child.


def test_a_major_is_an_academic_major_in_a_degrees_structure():
    _, agreed = protect("You must complete the Accounting major", "zh", scope=STRUCTURE)
    assert "主修专业" in agreed


def test_a_major_is_left_to_the_model_in_a_units_overview():
    """The adjective. 主修专业 here would say a unit covers a degree major."""
    _, agreed = protect("This unit examines the major themes", "zh")
    assert "主修专业" not in agreed


def test_the_scope_a_caller_does_not_ask_for_is_the_general_one():
    assert protect("the Accounting major", "zh") == protect(
        "the Accounting major", "zh", scope=GENERAL
    )


def test_an_unknown_scope_falls_back_rather_than_raising():
    """A typo in a caller must not take the whole crawl down with a KeyError."""
    assert protect("the major", "zh", scope="nonsense") == protect("the major", "zh")


@pytest.mark.parametrize("scope", [GENERAL, STRUCTURE])
def test_a_major_or_minor_is_pinned_on_every_kind_of_page(scope):
    """The phrase is unambiguous wherever it appears, so it does not wait for
    the structure scope. This is the sentence that was reported."""
    source = (
        "You must complete 48 credit points of free electives from across the "
        "university, provided you satisfy the unit rules, including choosing to "
        "complete a major or minor from other courses."
    )
    _, agreed = protect(source, "zh", scope=scope)
    assert "主修或辅修专业" in agreed


def test_the_phrase_wins_over_the_bare_words():
    """Longest-first matching, or the structure scope would mask "major" and
    "minor" separately and lose the "or" between them."""
    _, agreed = protect("a major or minor", "zh", scope=STRUCTURE)
    assert agreed == ["主修或辅修专业"]


def test_a_partner_degree_is_the_other_half_of_a_double_degree():
    """Not a spouse. It read 伴侣学位 on every double degree page."""
    _, agreed = protect("units required for the partner degree", "zh")
    assert "另一个学位" in agreed


@pytest.mark.parametrize("locale", ["zh", "ja", "ko"])
def test_every_scoped_term_is_translated_into_every_locale(locale):
    for term, renderings in STRUCTURE_TERMS.items():
        assert renderings.get(locale), f"{term} has no {locale}"
