"""Translations of source content.

What is being pinned here is mostly what the feature refuses to do: guess at a
string it has no translation for, and keep quiet when the English it was
translated from has moved on.
"""
from __future__ import annotations

import pytest
from app.knowledge import translations
from app.knowledge.cleaner import clean_page
from app.models.translation import GLOBAL, OFFICIAL_PAGE, PUBLISHED, ContentTranslation


def _store(db, **kwargs):
    row = ContentTranslation(locale="zh", status=PUBLISHED, **kwargs)
    db.add(row)
    db.commit()
    return row


# --- lookup ---------------------------------------------------------------

def test_english_never_looks_anything_up(db):
    _store(db, target_type=OFFICIAL_PAGE, target_key="gpa", field="title", text="平均绩点")
    assert not translations.load(db, "en", OFFICIAL_PAGE, "gpa")
    assert not translations.load(db, None, OFFICIAL_PAGE, "gpa")


def test_an_untranslated_string_stays_in_english(db):
    _store(
        db, target_type=OFFICIAL_PAGE, target_key="gpa", field="body",
        data={"strings": {"Grade": "成绩等级"}},
    )
    tr = translations.load(db, "zh", OFFICIAL_PAGE, "gpa")
    assert tr.string("Grade") == "成绩等级"
    assert tr.string("Withdrawn fail") == "Withdrawn fail"


def test_a_closed_list_value_uses_the_glossary_over_a_machine_row():
    """The machine row was written before the name was in the glossary.

    Passes prime themselves from what is stored, so without this the agreed
    name would never reach a unit that had already been translated once.
    """
    tr = translations.Translation("zh")
    tr.strings = {"School of Mathematics": "数学系学校", "Faculty of Law": "法学院："}
    assert tr.value("School of Mathematics") == "数学学院"
    assert tr.value("Faculty of Law") == "法学院"
    # Page text is not a closed list: "Malaysia" in a fee table is the country.
    assert tr.string("School of Mathematics") == "数学系学校"
    assert tr.value("Something only one unit says") == "Something only one unit says"


def test_a_persons_wording_beats_the_glossary():
    tr = translations.Translation("zh")
    tr.strings = {"Psychology": "心理学（人工）"}
    tr.human_strings = {"Psychology"}
    assert tr.value("Psychology") == "心理学（人工）"


def test_japanese_and_korean_get_closed_list_values_with_no_rows_at_all():
    assert translations.Translation("ja").value("Department of Accounting") == "会計学科"
    assert translations.Translation("ko").value("First semester") == "1학기"
    assert translations.Translation("").value("First semester") == "First semester"


def test_a_stored_part_heading_is_read_with_a_colon(db):
    _store(
        db, target_type=OFFICIAL_PAGE, target_key="c2001", field="body",
        data={"strings": {
            "Part B. Core studies": "B 部分。核心课程",
            "Part 2. Discipline studies": "第 2 部分。学科课程",
            "Results": "成绩公布。",
        }},
    )
    tr = translations.load(db, "zh", OFFICIAL_PAGE, "c2001")
    assert tr.string("Part B. Core studies") == "B 部分：核心课程"
    assert tr.string("Part 2. Discipline studies") == "第 2 部分：学科课程"
    assert tr.string("Results") == "成绩公布。"


@pytest.mark.parametrize(
    ("stored", "shown"),
    [
        ("B 部分。核心课程", "B 部分：核心课程"),
        ("A 部分。核心课程与 B 部分。通识课程", "A 部分：核心课程与 B 部分：通识课程"),
        ("C 部分：应用课程", "C 部分：应用课程"),
        ("请完成第 2 部分。", "请完成第 2 部分。"),
        ("这是学位的一部分。", "这是学位的一部分。"),
    ],
)
def test_only_a_leading_part_heading_changes(stored, shown):
    assert translations._part_colon(stored) == shown


def test_a_page_overrides_the_shared_boilerplate(db):
    _store(
        db, target_type=GLOBAL, target_key="handbook", field="strings",
        data={"strings": {"Results": "成绩"}},
    )
    _store(
        db, target_type=OFFICIAL_PAGE, target_key="results", field="body",
        data={"strings": {"Results": "成绩公布"}},
    )
    tr = translations.load(db, "zh", OFFICIAL_PAGE, "results")
    assert tr.string("Results") == "成绩公布"


def test_prose_is_translated_paragraph_by_paragraph(db):
    """The Handbook's stock paragraphs repeat; the unit's own do not."""
    _store(
        db, target_type=GLOBAL, target_key="handbook", field="strings",
        data={"strings": {"Active learning - stock paragraph.": "主动学习 —— 固定段落。"}},
    )
    tr = translations.load(db, "zh", "unit", "FIT1008")
    source = "Active learning - stock paragraph.\n\nSomething written for this unit."
    assert tr.field("teaching_approach", source) == (
        "主动学习 —— 固定段落。\n\nSomething written for this unit."
    )


def test_a_title_a_person_wrote_beats_the_same_sentence_in_the_body(db):
    """The body's string map translated "Discontinue your course" as 退课 -
    dropping a unit - and it won over the title written for the page."""
    from app.models.translation import HUMAN, MACHINE

    _store(db, target_type=OFFICIAL_PAGE, target_key="discontinue-course", field="title",
           text="退出所修课程", provenance=HUMAN)
    _store(db, target_type=OFFICIAL_PAGE, target_key="discontinue-course", field="body",
           data={"strings": {"Discontinue your course": "退课"}}, provenance=HUMAN)
    tr = translations.load(db, "zh", OFFICIAL_PAGE, "discontinue-course")
    assert tr.field("title", "Discontinue your course") == "退出所修课程"

    # A machine title still yields to a sentence somebody checked.
    _store(db, target_type=OFFICIAL_PAGE, target_key="wam", field="title",
           text="机器标题", provenance=MACHINE)
    _store(db, target_type=OFFICIAL_PAGE, target_key="wam", field="body",
           data={"strings": {"Weighted average mark": "加权平均分"}}, provenance=HUMAN)
    tr = translations.load(db, "zh", OFFICIAL_PAGE, "wam")
    assert tr.field("title", "Weighted average mark") == "加权平均分"


def test_load_many_is_one_query_for_many_targets(db):
    _store(db, target_type=OFFICIAL_PAGE, target_key="gpa", field="title", text="平均绩点")
    _store(db, target_type=OFFICIAL_PAGE, target_key="wam", field="title", text="加权平均分")

    found = translations.load_many(db, "zh", OFFICIAL_PAGE, ["gpa", "wam", "fees"])
    assert found["gpa"].field("title", "GPA") == "平均绩点"
    assert found["wam"].field("title", "WAM") == "加权平均分"
    # A target with nothing stored still gets an entry, so callers never KeyError.
    assert found["fees"].field("title", "Fees") == "Fees"


# --- staleness ------------------------------------------------------------

def test_a_string_map_written_against_older_english_is_not_flagged(db):
    """A changed sentence stops matching; it does not silently mistranslate.

    Whole-field translations do go quietly out of date, so those are still
    flagged - see the test below. Warning on string maps as well put a "may be
    out of date" banner on every page the extractor had ever touched.
    """
    from app.models.translation import OFFICIAL_PAGE, PUBLISHED, ContentTranslation

    db.add(
        ContentTranslation(
            locale="zh", target_type=OFFICIAL_PAGE, target_key="fees", field="content",
            status=PUBLISHED, source_hash="hash-when-translated",
            data={"strings": {"Fees": "学费"}},
        )
    )
    db.commit()

    tr = translations.load(db, "zh", OFFICIAL_PAGE, "fees", source_hash="a-different-hash")
    assert tr.stale is False
    assert tr.string("Fees") == "学费"


def test_a_translation_of_text_that_has_changed_is_flagged(db):
    _store(
        db, target_type=OFFICIAL_PAGE, target_key="gpa", field="title",
        text="平均绩点", source_hash="hash-when-translated",
    )

    current = translations.load(db, "zh", OFFICIAL_PAGE, "gpa", source_hash="hash-when-translated")
    assert current.stale is False
    meta = current.meta()
    # When the page's own translation last changed, for whoever keeps a copy.
    assert meta.pop("updated")
    assert meta == {
        "locale": "zh",
        "stale": False,
        "unofficial": True,
        "machine": False,
        "reviewed": True,
    }

    moved_on = translations.load(db, "zh", OFFICIAL_PAGE, "gpa", source_hash="monash-edited-it")
    # Still shown - a slightly old translation beats nothing - but not silently.
    assert moved_on.field("title", "GPA") == "平均绩点"
    assert moved_on.stale is True


def test_the_shared_boilerplate_never_goes_stale(db):
    """It has no upstream page to drift from, so flagging it would be noise."""
    _store(
        db, target_type=GLOBAL, target_key="handbook", field="strings",
        data={"strings": {"Grade": "成绩等级"}},
    )
    tr = translations.load(db, "zh", OFFICIAL_PAGE, "gpa", source_hash="anything")
    assert tr.stale is False


# --- applying to blocks ---------------------------------------------------

@pytest.fixture
def gpa_blocks(official_html):
    return clean_page(official_html("gpa-tabbed"), url="u")["blocks"]


def _paragraphs(blocks):
    return [
        "".join(s["text"] for s in b["spans"]) for b in blocks if b["type"] == "paragraph"
    ]


def test_a_table_is_translated_cell_by_cell(gpa_blocks):
    tr = translations.Translation("zh")
    tr.strings = {
        "Grades and their GPA grade value": "各成绩等级对应的 GPA 数值",
        "Grade": "成绩等级",
        "GPA grade value": "GPA 数值",
        "High distinction": "High distinction（最高优等）",
    }
    table = next(
        b for b in translations.translate_blocks(gpa_blocks, tr)
        if b["type"] == "table" and b["columns"][0] == "成绩等级"
    )
    assert table["caption"] == "各成绩等级对应的 GPA 数值"
    assert table["columns"] == ["成绩等级", "GPA 数值"]
    assert table["rows"][0] == ["High distinction（最高优等）", "4.0"]
    # No entry for "Credit", so it is left alone rather than approximated.
    assert table["rows"][1] == ["Credit", "2.0"]


def test_a_paragraph_is_translated_as_one_sentence_not_span_by_span(gpa_blocks):
    """The English breaks mid-sentence at every <strong>; Chinese does not."""
    english = next(p for p in _paragraphs(gpa_blocks) if p.startswith("For example"))
    tr = translations.Translation("zh")
    tr.strings = {english: "举例来说……"}

    assert "举例来说……" in _paragraphs(translations.translate_blocks(gpa_blocks, tr))


def _one_list(spans):
    return [{"type": "list", "ordered": False, "items": [spans]}]


def _translated_item(spans, strings):
    tr = translations.Translation("zh")
    tr.strings = strings
    blocks = translations.translate_blocks(_one_list(spans), tr)
    return blocks[0]["items"][0]


def test_a_run_that_is_all_link_keeps_it():
    item = _translated_item(
        [{"text": "Check your census date", "url": "https://monash.edu/census"}],
        {"Check your census date": "查看你的 census date（学籍统计日）"},
    )
    assert item == [
        {"text": "查看你的 census date（学籍统计日）", "url": "https://monash.edu/census"}
    ]


def test_a_link_on_a_few_words_does_not_swallow_the_paragraph():
    """The reported bug: a paragraph blue from end to end, opening a mail client.

    A single mailto on an address inside a long paragraph was being carried by
    the whole translated paragraph, so clicking anywhere in it sent mail.
    """
    english = (
        "If the module freezes, you need to email servicedesk@monash.edu "
        "with the subject line CUP merge required."
    )
    item = _translated_item(
        [
            {"text": "If the module freezes, you need to email "},
            {"text": "servicedesk@monash.edu", "url": "mailto:servicedesk@monash.edu"},
            {"text": " with the subject line CUP merge required."},
        ],
        {english: "如果模块卡住，请发邮件到 servicedesk@monash.edu，主题写 CUP merge required。"},
    )
    linked = [s for s in item if s.get("url")]
    assert [s["text"] for s in linked] == ["servicedesk@monash.edu"]
    assert "".join(s["text"] for s in item).startswith("如果模块卡住")


def test_an_anchor_is_found_past_its_trailing_punctuation():
    """The English anchor ends in a colon; the Chinese sentence uses a full-width one."""
    english = "If the module freezes, you need to email servicedesk@monash.edu:"
    item = _translated_item(
        [
            {"text": "If the module freezes, you need to email "},
            {"text": "servicedesk@monash.edu:", "url": "mailto:servicedesk@monash.edu"},
        ],
        {english: "如果模块卡住，请发邮件到 servicedesk@monash.edu："},
    )
    assert [s["text"] for s in item if s.get("url")] == ["servicedesk@monash.edu"]


def test_a_link_whose_words_cannot_be_found_is_dropped_not_moved():
    """A link on the wrong words is worse than no link.

    The anchor here is a third of the sentence and its Chinese is nowhere in the
    translation, so there is no honest place to put it.
    """
    english = "You can view your latest GPA in the Web Enrolment System (WES) at any time."
    item = _translated_item(
        [
            {"text": "You can view your latest GPA in the "},
            {"text": "Web Enrolment System (WES)", "url": "https://my.monash.edu"},
            {"text": " at any time."},
        ],
        {english: "你随时可以在选课系统里查看最新的 GPA。"},
    )
    assert item == [{"text": "你随时可以在选课系统里查看最新的 GPA。"}]


PDF = "https://www.monash.edu.my/__data/assets/pdf_file/0010/2896039/First-Time-Login.pdf"


def _translated_paragraph(spans, strings, locale="zh"):
    tr = translations.Translation(locale)
    tr.strings = strings
    blocks = translations.translate_blocks([{"type": "paragraph", "spans": spans}], tr)
    return blocks[0]["spans"]


def test_click_here_at_the_end_keeps_its_link():
    """The printing page: "click here" has no translation of its own."""
    spans = _translated_paragraph(
        [
            {"text": "To read more about self register, "},
            {"text": "click here", "url": PDF},
            {"text": "."},
        ],
        {"To read more about self register, click here.": "要了解更多关于自我注册的信息，请点击此处。"},
    )
    assert spans == [
        {"text": "要了解更多关于自我注册的信息，请"},
        {"text": "点击此处", "url": PDF},
        {"text": "。"},
    ]


def test_click_here_at_the_start_keeps_its_link():
    english = "Click here for the complete guide on scanning to email."
    spans = _translated_paragraph(
        [{"text": "Click here", "url": PDF}, {"text": " for the complete guide on scanning to email."}],
        {english: "点击此处获取扫描至电子邮件的完整指南。"},
    )
    assert [s["text"] for s in spans if s.get("url")] == ["点击此处"]
    assert "".join(s["text"] for s in spans) == "点击此处获取扫描至电子邮件的完整指南。"


def test_click_here_with_its_full_stop_inside_the_link():
    english = "To read more about how to login to the printer, click here."
    spans = _translated_paragraph(
        [{"text": "To read more about how to login to the printer, "}, {"text": "click here.", "url": PDF}],
        {english: "要了解如何登录打印机，请点击这里。"},
    )
    assert [s["text"] for s in spans if s.get("url")] == ["点击这里"]


def test_click_here_in_japanese_and_korean():
    spans = [{"text": "Click here", "url": PDF}, {"text": " for the complete guide on printing credit top-up"}]
    english = "Click here for the complete guide on printing credit top-up"
    ja = _translated_paragraph(spans, {english: "印刷クレジットのチャージ方法はこちらをクリックしてください"}, "ja")
    ko = _translated_paragraph(spans, {english: "인쇄 크레딧 충전 가이드는 여기를 클릭하세요"}, "ko")
    assert [s["text"] for s in ja if s.get("url")] == ["こちらをクリック"]
    assert [s["text"] for s in ko if s.get("url")] == ["여기를 클릭"]


def test_click_here_is_still_dropped_when_the_translation_never_says_it():
    english = "Click here for the complete guide on scanning to email."
    spans = _translated_paragraph(
        [{"text": "Click here", "url": PDF}, {"text": " for the complete guide on scanning to email."}],
        {english: "扫描至电子邮件的完整指南见附件。"},
    )
    assert spans == [{"text": "扫描至电子邮件的完整指南见附件。"}]


def test_the_outline_and_the_headings_cannot_disagree(gpa_blocks):
    tr = translations.Translation("zh")
    tr.strings = {"Methodology": "计算方法"}
    blocks = translations.translate_blocks(gpa_blocks, tr)
    outline = translations.translated_headings(blocks)

    assert "计算方法" in [h["text"] for h in outline]
    assert [h["text"] for h in outline] == [b["text"] for b in blocks if b["type"] == "heading"]


def test_nothing_is_touched_when_there_are_no_strings(gpa_blocks):
    assert translations.translate_blocks(gpa_blocks, translations.Translation("zh")) is gpa_blocks


# --- machine and human side by side ----------------------------------------

def test_a_checked_translation_wins_over_a_machine_one(db):
    """Both can exist for one target. The one a person wrote is what shows."""
    from app.knowledge import translations
    from app.models.translation import HUMAN, MACHINE, OFFICIAL_PAGE, PUBLISHED, ContentTranslation

    for provenance, text in ((MACHINE, "人口普查日期"), (HUMAN, "课程退选截止日")):
        db.add(
            ContentTranslation(
                locale="zh",
                target_type=OFFICIAL_PAGE,
                target_key="census-dates",
                field="content",
                provenance=provenance,
                status=PUBLISHED,
                data={"strings": {"census date": text}},
            )
        )
    db.commit()

    tr = translations.load(db, "zh", OFFICIAL_PAGE, "census-dates")
    assert tr.string("census date") == "课程退选截止日"
    # And the page says both things happened to it.
    meta = tr.meta()
    assert meta.pop("updated")
    assert meta == {
        "locale": "zh",
        "stale": False,
        "unofficial": True,
        "machine": True,
        "reviewed": True,
    }


def test_a_machine_only_page_says_so(db):
    from app.knowledge import translations
    from app.models.translation import MACHINE, OFFICIAL_PAGE, PUBLISHED, ContentTranslation

    db.add(
        ContentTranslation(
            locale="zh",
            target_type=OFFICIAL_PAGE,
            target_key="fees",
            field="content",
            provenance=MACHINE,
            status=PUBLISHED,
            data={"strings": {"Fees": "学费"}},
        )
    )
    db.commit()

    meta = translations.load(db, "zh", OFFICIAL_PAGE, "fees").meta()
    assert meta["machine"] is True
    assert meta["reviewed"] is False


def test_machine_strings_fill_the_gaps_a_person_left(db):
    """The mixed case: a few paragraphs checked, the rest translated."""
    from app.knowledge import translations
    from app.models.translation import HUMAN, MACHINE, OFFICIAL_PAGE, PUBLISHED, ContentTranslation

    db.add(
        ContentTranslation(
            locale="zh", target_type=OFFICIAL_PAGE, target_key="wam", field="content",
            provenance=MACHINE, status=PUBLISHED,
            data={"strings": {"What is WAM?": "什么是 WAM？", "How it is used": "机器译文"}},
        )
    )
    db.add(
        ContentTranslation(
            locale="zh", target_type=OFFICIAL_PAGE, target_key="wam", field="content",
            provenance=HUMAN, status=PUBLISHED,
            data={"strings": {"How it is used": "人工校对过的译文"}},
        )
    )
    db.commit()

    tr = translations.load(db, "zh", OFFICIAL_PAGE, "wam")
    assert tr.string("How it is used") == "人工校对过的译文"
    assert tr.string("What is WAM?") == "什么是 WAM？"


def test_hand_written_unit_titles_reach_the_reader():
    """A title seed is looked up by its English source, not by a field name.

    ``Translation.field('title', source)`` falls through to ``strings``, so the
    seed has to be keyed on the exact Handbook title. A typo there fails
    silently - the machine title just stays - which is why this asserts the
    lookup rather than the table.
    """
    from app.knowledge.translations import Translation
    from app.knowledge.translations_seed import UNIT_TITLES

    for code, (english, chinese) in UNIT_TITLES.items():
        tr = Translation("zh")
        tr.strings = {english: chinese}
        assert tr.field("title", english) == chinese, code


def test_no_unit_title_seed_is_still_english():
    """The point of the list is the Chinese; an unedited row would be invisible."""
    from app.knowledge.translations_seed import UNIT_TITLES

    unchanged = {
        code for code, (english, chinese) in UNIT_TITLES.items() if english == chinese
    }
    assert unchanged == set()


def test_exam_rules_table_uses_permission_language_and_correct_item_names():
    """Short table cells need context; generic machine wording was misleading."""
    from app.knowledge.translations_seed import GUIDE_BODIES

    strings = GUIDE_BODIES["malaysia-exam-rules"]
    assert strings["Yes"] == "允许"
    assert strings["No"] == "不允许"
    assert strings["Notes"] == "笔记"
    assert strings["Pencil cases"] == "笔袋"
    assert strings["Bag"] == "包袋"
    assert strings["Face masks"] == "口罩"
    assert strings["Headphones"] == "耳机或耳麦"


def test_exam_rules_reviewed_sentences_retain_the_safety_qualifications():
    """Do not shorten rules in ways that remove conditions or consequences."""
    from app.knowledge.translations_seed import GUIDE_BODIES

    strings = GUIDE_BODIES["malaysia-exam-rules"]
    cancel = next(value for key, value in strings.items() if key.startswith(
        "You can’t cancel or reschedule your eExam."
    ))
    supervision = next(value for key, value in strings.items() if key.startswith(
        "If your eExam is supervised, you must stay in sight"
    ))
    identity = next(value for key, value in strings.items() if key.startswith(
        "You must have your M-Pass"
    ))
    headphones = next(value for key, value in strings.items() if key.startswith(
        "On-campus eExams"
    ))
    permitted = next(value for key, value in strings.items() if key.startswith(
        "Your lecturer will tell you if there are any specifically permitted items"
    ))

    assert "不再符合延期考核的申请条件" in cancel
    assert "仍会继续录制" in supervision
    assert "你将无法参加" in identity
    assert "不得听音乐或音频文件" in headphones
    assert "一张预先写好笔记的 A4 纸" in permitted


def test_all_guide_audit_overrides_reach_the_seeded_page_maps():
    """The full-guide audit must affect the rows the seeder actually writes."""
    from app.knowledge.translations_seed import GUIDE_AUDIT_OVERRIDES, GUIDE_BODIES

    for slug, overrides in GUIDE_AUDIT_OVERRIDES.items():
        for english, chinese in overrides.items():
            assert GUIDE_BODIES[slug][english] == chinese


def test_student_pass_table_uses_document_and_permission_language():
    from app.knowledge.translations_seed import GUIDE_BODIES

    strings = GUIDE_BODIES["malaysia-student-pass"]
    assert strings["Documents"] == "文件"
    assert strings["Yes"] == "允许"
    assert strings["No"] == "不允许"


def test_results_legend_uses_academic_not_literal_word_senses():
    from app.knowledge.translations_seed import GUIDE_BODIES

    strings = GUIDE_BODIES["results-legend"]
    expected = {
        "First Class Honours": "一等荣誉",
        "Faculty Pass": "学院评定及格",
        "Hurdle Fail": "未达到及格门槛",
        "Non Assessed": "未评定",
        "Not Examinable": "无需参加考试",
        "Pass Division I": "一等及格",
        "Withheld": "暂缓公布",
        "Withdrawn Fail": "退课不及格",
    }
    assert {key: strings[key] for key in expected} == expected


def test_principal_date_cells_keep_weekdays_and_months_intact():
    from app.knowledge.translations_seed import GUIDE_BODIES

    strings = GUIDE_BODIES["principal-dates"]
    assert strings["Sat 01"] == "周六 01"
    assert strings["Wed 28"] == "周三 28"
    assert strings["February"] == "2 月"
    assert strings["October"] == "10 月"


def test_gpa_and_wam_status_codes_have_the_same_reviewed_meaning():
    from app.knowledge.translations_seed import GUIDE_BODIES

    for slug in ("gpa", "wam"):
        strings = GUIDE_BODIES[slug]
        assert strings["NE (not examinable)"] == "NE（无需参加考试）"
        assert strings["NAS (not assessed)"] == "NAS（未评定）"
        assert strings["WN (withdrawn fail)"] == "WN（退课不及格）"


def test_cleaned_accordion_headings_keep_reviewed_chinese_without_toggle_words():
    """Extractor v6 removes View/Close; translations must use the new keys too."""
    from app.knowledge.translations_seed import GUIDE_BODIES

    expected = {
        ("defer-final-assessment", "Before you apply"): "申请之前",
        ("course-advice", "Course planning tools"): "课程规划工具",
        ("academic-transcripts", "Your privacy"): "你的隐私",
        ("supporting-documents", "Medical condition"): "健康问题",
        ("census-dates", "2026 Census dates for all teaching periods (sorted by census date)"):
            "2026 年全部开课学期的 census dates（学籍统计日）（按学籍统计日排序）",
    }
    for (slug, english), chinese in expected.items():
        assert GUIDE_BODIES[slug][english] == chinese
        assert not chinese.endswith(("查看", "收起"))


def test_human_boilerplate_outranks_a_machine_page_string(db):
    """ENG1090 kept saying 最大分数为课程45 after that sentence was hand-written.

    The shared boilerplate was applied first and the unit's own machine row
    overwrote it. Specific-beats-general is right, but only within one
    provenance: a sentence somebody checked must not be replaced by one nobody
    did, whether it was written for this page or for the thousand that share it.
    """
    from app.knowledge.translations import HANDBOOK_GLOBAL, load
    from app.models.translation import (
        GLOBAL,
        HUMAN,
        MACHINE,
        PUBLISHED,
        UNIT,
        ContentTranslation,
    )

    english = "The consequence of not achieving a competency hurdle is a fail grade."
    db.add(
        ContentTranslation(
            locale="zh", target_type=GLOBAL, target_key=HANDBOOK_GLOBAL, field="strings",
            data={"strings": {english: "未达到能力门槛的后果是本课程不及格。"}},
            status=PUBLISHED, provenance=HUMAN,
        )
    )
    db.add(
        ContentTranslation(
            locale="zh", target_type=UNIT, target_key="ENG1090", field="strings",
            data={"strings": {english: "未实现能力门槛的后果是不及格成绩。"}},
            status=PUBLISHED, provenance=MACHINE,
        )
    )
    db.commit()

    tr = load(db, "zh", UNIT, "ENG1090")
    assert tr.string(english) == "未达到能力门槛的后果是本课程不及格。"


def test_a_human_page_string_still_beats_human_boilerplate(db):
    """Specific over general, once both were written by a person."""
    from app.knowledge.translations import HANDBOOK_GLOBAL, load
    from app.models.translation import GLOBAL, HUMAN, PUBLISHED, UNIT, ContentTranslation

    english = "Assessment details may change."
    for target_type, target_key, chinese in (
        (GLOBAL, HANDBOOK_GLOBAL, "通用说法"),
        (UNIT, "FIT1045", "这门课自己的说法"),
    ):
        db.add(
            ContentTranslation(
                locale="zh", target_type=target_type, target_key=target_key, field="strings",
                data={"strings": {english: chinese}},
                status=PUBLISHED, provenance=HUMAN,
            )
        )
    db.commit()

    assert load(db, "zh", UNIT, "FIT1045").string(english) == "这门课自己的说法"


def test_a_hand_written_paragraph_beats_a_machine_whole_field(db):
    """The reason ENG1090's hurdle sentence stayed wrong for a day.

    The machine translates a unit's assessment summary as one string *and*
    keeps the paragraphs it was split from. ``field`` matched the whole blob
    first and returned it, so the paragraph a person had written out was never
    looked up. Every one of those hand-written sentences was dead on arrival.
    """
    from app.knowledge.translations import HANDBOOK_GLOBAL, load
    from app.models.translation import (
        GLOBAL,
        HUMAN,
        MACHINE,
        PUBLISHED,
        UNIT,
        ContentTranslation,
    )

    first = "Continuous assessment: 50%"
    second = "The consequence of not achieving a hurdle is a fail grade."
    whole = f"{first}\n\n{second}"

    db.add(
        ContentTranslation(
            locale="zh", target_type=UNIT, target_key="ENG1090", field="content",
            data={"strings": {
                whole: "机器整段：连续考核 50%。未实现门槛的后果是不及格。",
                first: "机器：连续考核 50%",
                second: "机器：未实现门槛的后果是不及格。",
            }},
            status=PUBLISHED, provenance=MACHINE,
        )
    )
    db.add(
        ContentTranslation(
            locale="zh", target_type=GLOBAL, target_key=HANDBOOK_GLOBAL, field="strings",
            data={"strings": {second: "未达到及格门槛的后果是本课程不及格。"}},
            status=PUBLISHED, provenance=HUMAN,
        )
    )
    db.commit()

    rendered = load(db, "zh", UNIT, "ENG1090").field("assessment_summary", whole)
    assert rendered == "机器：连续考核 50%\n\n未达到及格门槛的后果是本课程不及格。"


def test_a_whole_field_machine_translation_still_wins_when_nobody_wrote_one(db):
    """It is the better rendering when there is no hand-written alternative."""
    from app.knowledge.translations import load
    from app.models.translation import MACHINE, PUBLISHED, UNIT, ContentTranslation

    whole = "One paragraph.\n\nAnd another."
    db.add(
        ContentTranslation(
            locale="zh", target_type=UNIT, target_key="FIT1045", field="content",
            data={"strings": {whole: "机器整段译文。"}},
            status=PUBLISHED, provenance=MACHINE,
        )
    )
    db.commit()
    assert load(db, "zh", UNIT, "FIT1045").field("overview", whole) == "机器整段译文。"


def test_a_narrower_pass_does_not_delete_what_a_wider_one_wrote(db):
    """`--fields short` after `--fields all` blanked every overview.

    The row was replaced rather than merged, so a pass that only covers titles
    and enumerable values took the long prose with it, and thousands of unit
    pages silently went back to English behind a banner promising Chinese.
    """
    from app.models.translation import MACHINE, UNIT, ContentTranslation

    from crawler.translate.run import store

    store(db, locale="zh", target_type=UNIT, target_key="FIT1047",
          strings={"Overview text": "简介译文", "FIT1047": "计算机系统导论"},
          source_hash="hash-1", scope="fields=all")
    db.commit()

    store(db, locale="zh", target_type=UNIT, target_key="FIT1047",
          strings={"FIT1047": "计算机系统导论"},
          source_hash="hash-1", scope="fields=short")
    db.commit()

    row = db.query(ContentTranslation).filter_by(
        target_type=UNIT, target_key="FIT1047", provenance=MACHINE
    ).one()
    assert row.data["strings"]["Overview text"] == "简介译文"
    # and the row still knows it has been through the wider pass
    assert row.note == "fields=all"

    # A pass with the learning resources is wider still, and a later
    # `short` keeps it.
    store(db, locale="zh", target_type=UNIT, target_key="FIT1047",
          strings={"FIT1047": "计算机系统导论"},
          source_hash="hash-1", scope="fields=all+resources")
    store(db, locale="zh", target_type=UNIT, target_key="FIT1047",
          strings={"FIT1047": "计算机系统导论"},
          source_hash="hash-1", scope="fields=short")
    db.commit()
    db.refresh(row)
    assert row.note == "fields=all+resources"


def test_graduations_conferral_notice_is_translated_by_hand():
    """Monash's 2026 conferral notice, in the shape the live page ships it.

    The box uses curly apostrophes where the rest of the page does not, and a
    key with a straight one would leave the notice to the machine.
    """
    from app.knowledge.translations_seed import GUIDE_BODIES

    html = (
        "<html><body><main><h1>Graduations</h1>"
        '<div class="blue-box" role="alert"><h3><i class="fa fa-info-circle"></i> '
        "Upcoming changes to the conferral process</h3>"
        "<p>From December 2026, conferral of awards will be automatic and you won’t "
        "need to apply to graduate. This means:</p><ul>"
        "<li>once your faculty confirms you’ve completed your course, you’ll be "
        "conferred in a monthly cycle</li>"
        "<li>you’ll receive your testamur shortly after completing your studies</li>"
        "<li>you’ll be conferred first, then invited to attend an upcoming ceremony "
        "(graduating in absentia will no longer apply).</li></ul>"
        "<p>This website reflects the current graduation process for students who have "
        "already applied to graduate this year. Full details on the new process will be "
        "published in December.</p></div></main></body></html>"
    )
    blocks = clean_page(html, url="https://www.monash.edu/students/admin/graduations")["blocks"]
    tr = translations.Translation("zh")
    tr.strings.update(GUIDE_BODIES["graduations"])
    out = translations.translate_blocks(blocks, tr)

    texts = []
    for block in out:
        if block["type"] == "heading":
            texts.append(block["text"])
        elif block["type"] == "paragraph":
            texts.append("".join(s["text"] for s in block["spans"]))
        elif block["type"] == "list":
            texts += ["".join(s["text"] for s in item) for item in block["items"]]
    notice = [t for t in texts if t != "Graduations"]
    assert len(notice) == 6
    assert all(any("一" <= ch <= "鿿" for ch in t) for t in notice)


def test_a_reading_list_line_keeps_its_links_or_stays_english():
    from app.api.serializers import _resource

    source = "There are required texts (https://shop.example.com/books) for this unit."
    tr = translations.Translation("zh")
    tr.strings[source] = "本课程有指定教材（https://shop.example.com/books）。"
    assert _resource(source, tr) == "本课程有指定教材（https://shop.example.com/books）。"

    tr.strings[source] = "本课程有指定教材（书店）。"
    assert _resource(source, tr) == source
    assert _resource("Cormen (2009). Algorithms.", tr) == "Cormen (2009). Algorithms."


def test_contact_offerings_are_translated_and_the_published_ones_are_kept():
    from app.api.serializers import NO_TRANSLATION, _contacts
    from app.knowledge.structure_zh import STRUCTURE_ZH

    tr = translations.Translation("zh")
    tr.strings.update(STRUCTURE_ZH)
    labels = [
        "Second semester, Clayton, Teaching activities are on-campus (ON-CAMPUS)",
        "First semester, Malaysia, "
        "Teaching is held online, in the evening and in a block period (ONL-EV-BLK)",
        "Somewhere else",
    ]
    groups = [{"contacts": [{"name": "A", "offering_labels": labels}, {"name": "B"}]}]
    first, second = _contacts(groups, tr)[0]["contacts"]
    assert first["offering_labels"] == labels
    assert first["offering_labels_text"] == [
        "第二学期，Clayton 校区，校内授课（ON-CAMPUS）",
        "第一学期，马来西亚校区，线上晚间授课，集中在一个时段内（ONL-EV-BLK）",
        "Somewhere else",
    ]
    assert second["offering_labels_text"] == []
    english = _contacts(groups, NO_TRANSLATION)[0]["contacts"][0]
    assert english["offering_labels_text"] == labels


def test_a_card_shows_assessment_names_in_chinese():
    from app.api.serializers import _card_name

    tr = translations.Translation("zh")
    tr.strings.update({"Weekly quizzes": "每周测验", "2 - Project": "2 - 项目"})
    assert _card_name("Weekly quizzes", "Weekly quizzes", tr) == "每周测验"
    assert _card_name("Project", "2 - Project", tr) == "项目"
    assert _card_name("Essay", "1 - Essay", tr) == "Essay"


def test_the_offerings_an_activity_is_for_are_translated():
    from app.api.serializers import NO_TRANSLATION, _scope

    tr = translations.Translation("zh")
    text = ("• First semester, Clayton, Teaching activities are on-campus (ON-CAMPUS)\n"
            "• Second semester, Malaysia, Teaching activities are on-campus (ON-CAMPUS)")
    assert _scope(text, tr) == ("• 第一学期，Clayton 校区，校内授课（ON-CAMPUS）\n"
                                "• 第二学期，马来西亚校区，校内授课（ON-CAMPUS）")
    assert _scope(text, NO_TRANSLATION) == text
    # The page hides this one, and knows it by its English.
    assert _scope("• Applies to all offerings", tr) == "• Applies to all offerings"
    assert _scope(None, tr) is None


def test_the_notes_in_a_mixed_entry_are_translated_and_the_citation_is_kept():
    from app.api.serializers import _resource

    book = "Loftus, J. (2020). Financial reporting. Milton: John Wiley and Sons."
    note = "This can be purchased as an eText - refer to http://www.example.com"
    tr = translations.Translation("zh")
    tr.strings.update({note: "可购买电子教材，见 http://www.example.com", book: "洛夫特斯"})
    assert _resource(f"{book}\n\n{note}", tr) == (
        f"{book}\n\n可购买电子教材，见 http://www.example.com")
    # An older translation of the whole entry gives way to the one by line.
    tr.strings[f"{book}\n\n{note}"] = "整条旧译文 http://www.example.com"
    assert _resource(f"{book}\n\n{note}", tr).startswith(book)
    del tr.strings[f"{book}\n\n{note}"]
    # A note whose link went missing stays as published, like a whole entry.
    tr.strings[note] = "可购买电子教材"
    assert _resource(f"{book}\n\n{note}", tr) == f"{book}\n\n{note}"


def test_the_travel_guide_links_its_chinese_words():
    from app.knowledge.official_zh_gaps import OFFICIAL_ZH_GAPS

    tr = translations.Translation("zh")
    tr.strings.update(OFFICIAL_ZH_GAPS["before-leaving-travel-arrangements"])
    source = next(k for k in tr.strings if k.startswith("If you"))
    before, after = source.split("plan your arrival")
    link = {"text": "plan your arrival", "url": "https://example.com"}
    spans = translations.translate_blocks(
        [{"type": "paragraph", "spans": [{"text": before}, link, {"text": after}]}], tr)[0]["spans"]
    assert [s["text"] for s in spans if s.get("url")] == ["抵达安排"]
    assert "plan your arrival" not in "".join(s["text"] for s in spans)
