"""Unit tests for key-dates question detection and formatting in /ask."""
from __future__ import annotations

import pytest
from app.search import date_intent

SAMPLE_COLLECTED = {
    "campus": "malaysia",
    "today": "2027-01-02",
    "items": [
        {
            "date": "2027-02-22",
            "end": "2027-02-26",
            "kind": "orientation",
            "period": "S1-01",
            "name": None,
            "time": None,
            "source": "malaysia-principal-dates-for-monash-university-malay",
        },
        {
            "date": "2027-03-01",
            "end": None,
            "kind": "teaching_start",
            "period": "S1-01",
            "name": None,
            "time": None,
            "source": "census-dates",
        },
        {
            "date": "2027-03-31",
            "end": None,
            "kind": "census",
            "period": "S1-01",
            "name": None,
            "time": None,
            "source": "census-dates",
        },
        {
            "date": "2027-04-05",
            "end": "2027-04-09",
            "kind": "mid_break",
            "period": "S1-01",
            "name": None,
            "time": None,
            "source": "malaysia-principal-dates-for-monash-university-malay",
        },
        {
            "date": "2027-05-01",
            "end": None,
            "kind": "holiday",
            "period": None,
            "name": "Labour Day",
            "time": None,
            "source": "malaysia-principal-dates-for-monash-university-malay",
        },
        {
            "date": "2027-06-07",
            "end": "2027-06-25",
            "kind": "exams",
            "period": "S1-01",
            "name": None,
            "time": None,
            "source": "final-assessment-dates",
        },
        {
            "date": "2027-07-26",
            "end": None,
            "kind": "teaching_start",
            "period": "S2-01",
            "name": None,
            "time": None,
            "source": "census-dates",
        },
    ],
    "sources": {
        "census-dates": {
            "title": "Census dates",
            "url": "https://www.monash.edu/students/admin/enrolments/dates/census",
            "last_checked": "2027-01-01T00:00:00+00:00",
        },
        "final-assessment-dates": {
            "title": "Final assessment dates",
            "url": "https://www.monash.edu/students/admin/assessments/dates-timetables",
            "last_checked": "2027-01-01T00:00:00+00:00",
        },
        "malaysia-principal-dates-for-monash-university-malay": {
            "title": "Principal dates for Monash University Malaysia",
            "url": "https://www.monash.edu.my/student-services/student-admin/principal-dates",
            "last_checked": "2027-01-01T00:00:00+00:00",
        },
    },
}


@pytest.mark.parametrize(
    ("query", "expected_kind", "expected_period", "expected_year"),
    [
        ("什么时候放假", "holiday", None, None),
        ("什么时候开学", "teaching_start", None, None),
        ("期末考试时间", "exams", None, None),
        ("27S1 开学时间", "teaching_start", "S1-01", 2027),
        ("census date 什么时候", "census", None, None),
        ("when are the holidays", "holiday", None, None),
        ("when does semester start", "teaching_start", None, None),
        ("final exam dates", "exams", None, None),
        ("27S1 start date", "teaching_start", "S1-01", 2027),
        ("when is census date", "census", None, None),
        ("这学期有哪些截止日期", "census", None, None),
        ("key deadlines", "census", None, None),
        ("When do results come out?", "results", None, None),
        ("想知道什么时候开学", "teaching_start", None, None),
        ("我想问什么时候放假", "holiday", None, None),
        ("开斋节放几天假", "holiday", None, None),
        ("when is the last day of exams", "exams", None, None),
    ],
)
def test_detect_date_query_recognises_zh_and_en_calendar_questions(
    query: str,
    expected_kind: str,
    expected_period: str | None,
    expected_year: int | None,
):
    dq = date_intent.detect_date_query(query)
    assert dq is not None
    assert expected_kind in dq.kinds
    assert dq.campus == "malaysia"
    assert dq.period == expected_period
    assert dq.year == expected_year


@pytest.mark.parametrize(
    "query",
    [
        # Unit-code questions must stay on Handbook routing.
        "FIT2102 什么时候考试",
        "when is FIT2102 exam",
        "FIT2102 exam",
        # Deadlines for non-calendar processes (including unseen topics).
        "special consideration deadline",
        "特殊考虑截止日期",
        "scholarship deadline",
        "奖学金截止日期",
        "student pass renewal deadline",
        "assignment extension deadline",
        "延期提交截止日期",
        "housing application deadline",
        "宿舍申请截止日期",
        # External exams.
        "IELTS exam date",
        "雅思考试时间",
        "TOEFL exam date",
        # Rules, costs, refunds, or durations.
        "can I withdraw after the census date",
        "census date 之后还能退课吗",
        "census date之后退课要交钱吗",
        "退课截止后还能退吗",
        "when can I withdraw without penalty",
        "fees due how much",
        "学费什么时候退",
        "考试时间多长",
        # Appeals.
        "exam results appeal deadline",
        "成绩什么时候可以申诉",
        # Definitions, procedures, clashes, and unrelated queries.
        "census date 是什么",
        "what is census date",
        "how do I withdraw from a unit",
        "怎么退课",
        "延期考试",
        "假期打工",
        "can I work during holidays",
        "选课时间冲突",
        "year 2026 fees",
        "学费",
        "健身房",
    ],
)
def test_detect_date_query_ignores_unit_policy_and_non_date_questions(query: str):
    assert date_intent.detect_date_query(query) is None


def test_detect_date_query_recognises_named_holiday_duration():
    dq = date_intent.detect_date_query("开斋节放几天假")
    assert dq is not None
    assert dq.kinds == ("holiday",)
    assert dq.holidays == ("aidilfitri",)
    assert dq.campus == "malaysia"


def test_faq_seeds_are_not_intercepted_except_results_release():
    from app.knowledge.faq_seed import FAQ_SEEDS

    intercepted = [
        entry.slug
        for entry in FAQ_SEEDS
        if date_intent.detect_date_query(entry.question) is not None
    ]
    assert intercepted == ["when-do-results-come-out"]


def test_detect_date_query_respects_campus_override():
    dq_au = date_intent.detect_date_query("澳洲什么时候开学")
    assert dq_au is not None and dq_au.campus == "australia"

    dq_en_au = date_intent.detect_date_query("Clayton final exam dates")
    assert dq_en_au is not None and dq_en_au.campus == "australia"

    dq_default = date_intent.detect_date_query("什么时候开学")
    assert dq_default is not None and dq_default.campus == "malaysia"


@pytest.mark.parametrize(
    ("query", "locale", "expected_snippet"),
    [
        ("什么时候放假", "zh", "2027年4月5日"),
        ("什么时候开学", "zh", "2027年2月22日"),
        ("期末考试时间", "zh", "2027年6月7日"),
        ("27S1 开学时间", "zh", "2027年3月1日"),
        ("when are the holidays", "en", "5 Apr 2027"),
        ("when does semester start", "en", "22 Feb 2027"),
        ("final exam dates", "en", "7 Jun 2027"),
        ("27S1 start date", "en", "1 Mar 2027"),
    ],
)
def test_build_key_dates_answer_formats_table_sources_and_calendar_link(
    query: str, locale: str, expected_snippet: str
):
    dq = date_intent.detect_date_query(query)
    assert dq is not None
    payload = date_intent.build_key_dates_answer(
        SAMPLE_COLLECTED, dq, locale=locale, official_caveat="Check official page."
    )
    assert payload is not None
    assert payload["answer_type"] == "key_dates"
    assert payload["applies_to"] == "malaysia"
    assert payload["title_key"].startswith("answer.")
    assert payload["sources"]

    verdict = payload["blocks"][0]
    table = payload["blocks"][1]
    link = payload["blocks"][2]
    assert verdict["type"] == "verdict"
    assert verdict["key"].startswith("answer.")
    assert table["type"] == "table"
    assert len(table["column_keys"]) == len(table["columns"])
    assert any(expected_snippet in row["date"] for row in table["rows"])
    assert link == {
        "type": "link",
        "to": "/dates",
        "label": "View full key dates",
        "label_key": "answer.openDates",
    }


def test_build_key_dates_answer_returns_none_when_no_data_matches():
    dq = date_intent.detect_date_query("27S1 开学时间")
    assert dq is not None
    empty = {"campus": "malaysia", "today": "2027-01-02", "items": [], "sources": {}}
    assert (
        date_intent.build_key_dates_answer(
            empty, dq, locale="zh", official_caveat="Check official page."
        )
        is None
    )
