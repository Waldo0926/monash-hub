"""Detect calendar/date questions in /ask and format answers from key_dates.collect().

Only questions whose entire wording asks for Monash academic calendar dates
(topic + optional scope + date/question words, with no leftover subject words)
are handled here. Questions about rules, fees, durations, appeals, or
deadlines for non-calendar processes (such as special consideration,
scholarships, extensions, or external exams) return ``None`` so existing FAQ
and official-page routing answers them.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from typing import Any

from app.search.keywords import extract_unit_codes

AUSTRALIA_WORDS = (
    "澳洲", "澳大利亚", "澳莫", "australia", "clayton", "caulfield", "peninsula", "parkville",
)
MALAYSIA_WORDS = ("马来西亚", "马莫", "马校", "大马", "malaysia")

# Definition asks ("what is census date", "census date 是什么") use only words
# from the allowlist below, so guard them explicitly.
_DEFINITION_RE = re.compile(
    r"是(?:什么|啥)(?!时|日)|什么意思|(?<![a-z0-9])what\s+(?:is|does)(?![a-z0-9])",
    re.I,
)

# Words that explicitly ask *when* something happens.
DATE_WHEN = (
    "什么时候", "啥时候", "几号", "几月", "哪天", "哪几天", "日期", "什么时间", "时间表", "时间",
    "选课时间", "排课时间", "考试时间", "开学时间", "放假时间", "缴费时间", "交费时间", "毕业时间",
    "截止日期", "截止日", "截止", "开始", "开放", "关闭", "结束",
    "公布", "发布", "还有多久", "还有几天",
    "when", "date", "dates", "deadline", "deadlines", "schedule", "calendar", "last day",
    "start", "starts", "starting", "begin", "begins", "end", "ends", "open", "opens",
    "close", "closes", "due", "release", "released", "come out", "comes out",
    "period", "upcoming", "next",
)

DATE_ALL = (
    "重要日期", "重要的日期", "重要日子", "重要的日子", "校历", "学校日历",
    "key dates", "academic calendar", "principal dates",
)

# Topics that unambiguously ask for calendar dates even without an extra "when" word.
# Policy-heavy nouns (such as bare "census date", "withdraw", "results", "graduation",
# "fees") are intentionally excluded so bare queries stay with FAQs/official guides.
BARE_TOPICS = (
    "放假", "假期", "公共假期", "公共假", "公假", "节假日", "假日", "休息日",
    "holiday", "holidays", "public holiday", "public holidays",
    "寒假", "暑假", "winter break", "summer break",
    "期中假", "期中假期", "期中休",
    "mid-semester break", "mid semester break", "mid-semester", "mid semester",
    "mid break", "mid sem break", "mid sem", "sem break", "semester break",
    "开学", "迎新", "迎新周", "orientation week", "orientation", "o-week", "o week", "oweek",
    "复习周", "swot vac", "swotvac", "swot",
    "考试周", "期末考试周", "期末考试时间", "exam period", "final exam dates",
    "final assessment dates", "考表", "考试时间表", "exam timetable",
    "出成绩", "出分",
)

SCHOOL_BREAK = ("寒假", "暑假", "winter break", "summer break")

DATE_TOPICS: tuple[tuple[tuple[str, ...], tuple[str, ...]], ...] = (
    (("allocate+", "allocate", "排课", "调课", "课表", "选时间", "抢课"),
     (
         "allocate_pref_open", "allocate_pref_close",
         "allocate_adjust_open", "allocate_adjust_close",
     )),
    (("wes", "续注册", "注册课", "re-enrol", "reenrol", "re-enrolment"),
     ("wes_open", "reenrol", "reenrol_late")),
    (("选课", "enrol", "enrolment"),
     ("wes_open", "reenrol", "reenrol_late", "allocate_pref_open", "allocate_pref_close")),
    (("加课", "补选", "add unit", "add units"), ("add_unit",)),
    (("census date", "census dates", "census", "学籍统计日"), ("census",)),
    (("退课", "withdraw", "withdrawal"), ("census", "withdraw", "teaching_end")),
    (("语言班", "monash english"), ("me_apply_close", "me_visa_close", "me_start")),
    (("开学", "开课", "迎新周", "迎新", "新生报到", "orientation week", "orientation",
      "o-week", "o week", "oweek", "semester start", "teaching start", "classes start",
      "start date"),
     ("orientation", "teaching_start")),
    (("考完什么时候放假", "考完多久放假", "期末假", "学期结束", "学期什么时候结束",
      "考完", "考试结束", "semester end", "teaching end"), ("exams", "teaching_end")),
    (("期中假期", "期中假", "期中休", "mid-semester break", "mid semester break",
      "mid-semester", "mid semester", "mid break", "mid sem break", "mid sem",
      "sem break", "semester break"), ("mid_break",)),
    (("补考", "延考", "延期考", "重考", "deferred", "supplementary"),
     ("deferred_timetable", "deferred_exams", "deferred_results", "rescheduled_exams")),
    (("考表", "考试时间表", "exam timetable"), ("exam_timetable", "deferred_timetable")),
    (("复习周", "swot vac", "swotvac", "swot"), ("swot_vac",)),
    (("期末考试周", "期末考试", "期末考", "期末考核", "考试周", "考试",
      "final assessments", "final assessment", "final exams", "final exam",
      "exam period", "exams", "exam"),
     ("exam_timetable", "swot_vac", "exams")),
    (("出成绩", "公布成绩", "成绩公布", "成绩什么时候", "出分", "成绩", "results"), ("results",)),
    (("学费", "缴费", "交学费", "交费", "fees due", "fee payment", "tuition due", "fees"),
     ("fees_due",)),
    (("转澳", "转澳洲", "跨校区转", "转校区", "internal transfer"),
     ("transfer_open", "transfer_close")),
    (("毕业典礼", "毕业申请", "毕业季", "graduation"),
     ("graduation_apply_open", "graduation_apply_close", "graduation_ceremony")),
    (("寒假", "暑假", "winter break", "summer break"), ("exams", "teaching_start")),
    (("放假", "假期", "公共假期", "公共假", "公假", "节假日", "假日", "休息日",
      "什么假", "哪些假", "几个假",
      "public holiday", "public holidays", "holiday", "holidays", "break"), ("holiday",)),
)

HOLIDAYS_ZH: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    ("silver jubilee", "雪兰莪苏丹登基银禧", ("登基银禧", "silver jubilee")),
    ("birthday of the sultan", "雪兰莪苏丹诞辰", ("苏丹诞辰", "苏丹生日", "sultan")),
    ("deepavali", "屠妖节 Deepavali", ("屠妖节", "排灯节", "deepavali", "diwali")),
    ("christmas", "圣诞节", ("圣诞节", "圣诞", "christmas", "xmas")),
    ("boxing day", "节礼日", ("节礼日", "boxing day")),
    ("new year's day", "元旦", ("元旦", "new year's day", "new year day")),
    (
        "chinese new year",
        "农历新年",
        ("农历新年", "春节", "过年", "华人新年", "chinese new year", "cny"),
    ),
    ("thaipusam", "大宝森节", ("大宝森节", "大宝森", "thaipusam")),
    ("nuzul", "古兰经降示日", ("古兰经降示日", "古兰经降示", "nuzul")),
    ("aidilfitri", "开斋节", ("开斋节", "aidilfitri", "hari raya puasa")),
    ("hari raya haji", "哈芝节", ("哈芝节", "宰牲节", "hari raya haji", "aidiladha")),
    ("labour day", "劳动节", ("劳动节", "五一", "labour day")),
    ("wesak", "卫塞节", ("卫塞节", "卫塞", "wesak")),
    ("king's birthday", "最高元首诞辰", ("元首诞辰", "元首生日", "king's birthday")),
    ("awal muharram", "回历新年", ("回历新年", "伊斯兰新年", "awal muharram")),
    ("prophet muhammad", "先知穆罕默德诞辰", ("先知穆罕默德诞辰", "先知", "maulidur")),
    ("national day", "国庆日", ("国庆日", "独立日", "merdeka", "national day")),
    ("malaysia day", "马来西亚日", ("马来西亚日", "malaysia day")),
    ("good friday", "耶稣受难日", ("耶稣受难日", "耶稣受难", "good friday")),
    ("easter", "复活节", ("复活节", "easter")),
    ("anzac", "Anzac Day", ("anzac day", "anzac")),
    ("grand final", "AFL 总决赛前一天", ("grand final", "总决赛")),
)

HOLIDAY_OFF = (
    "放假", "放几天假", "休息", "关门", "开门", "上课", "有课", "上学", "几天假",
    "closed", "day off",
)

DEADLINES = (
    "census", "add_unit", "fees_due", "withdraw", "allocate_pref_close",
    "allocate_adjust_close", "transfer_close", "graduation_apply_close",
    "reenrol", "reenrol_late",
)

KEY_DATE_LABELS: dict[str, dict[str, str]] = {
    "en": {
        "orientation": "Orientation week",
        "teaching_start": "Teaching starts",
        "mid_break": "Mid-semester break",
        "census": "Census date",
        "add_unit": "Last day to add on-campus units",
        "fees_due": "Fees payment due",
        "withdraw": "Last day a withdrawal shows as Withdrawn, then Withdrawn Fail",
        "teaching_end": "Teaching ends, last day to withdraw",
        "exam_timetable": "Final assessment timetable published",
        "swot_vac": "Swot vac",
        "exams": "Final assessments",
        "results": "Results released",
        "deferred_timetable": "Deferred & supplementary timetable published",
        "deferred_exams": "Deferred & supplementary assessments",
        "deferred_results": "Deferred & supplementary results released",
        "rescheduled_exams": "Rescheduled deferred assessments",
        "transfer_open": "Internal transfer to Australia opens",
        "transfer_close": "Internal transfer to Australia closes",
        "graduation_apply_open": "Graduation applications open",
        "graduation_apply_close": "Graduation applications close",
        "graduation_ceremony": "Graduation ceremonies",
        "me_apply_close": "Monash English international application deadline",
        "me_visa_close": "Monash English student visa application deadline",
        "me_start": "Monash English orientation & classes start",
        "holiday": "University closed",
        "allocate_pref_open": "Allocate+ preference entry opens",
        "allocate_pref_close": "Allocate+ preference entry closes",
        "allocate_adjust_open": "Allocate+ timetable adjustment opens",
        "allocate_adjust_close": "Allocate+ timetable adjustment closes",
        "wes_open": "WES opens for first enrolment",
        "reenrol": "WES re-enrolment for next year",
        "reenrol_late": "Late WES re-enrolment (late fee applies)",
    },
    "zh": {
        "orientation": "迎新周 / 新生报到",
        "teaching_start": "新学期开学",
        "mid_break": "期中假期（Mid-semester break）",
        "census": "Census date（学籍统计日）",
        "add_unit": "最后加课截止日",
        "fees_due": "学费缴纳截止日",
        "withdraw": "退课记Withdrawn的最后一天，之后记Withdrawn Fail",
        "teaching_end": "教学结束，最后退课日",
        "exam_timetable": "期末考表发布",
        "swot_vac": "复习周 Swot vac",
        "exams": "期末考核",
        "results": "公布成绩",
        "deferred_timetable": "补考与延期考考表发布",
        "deferred_exams": "补考与延期考试周",
        "deferred_results": "补考与延期考公布成绩",
        "rescheduled_exams": "二次延期考试周",
        "transfer_open": "转澳洲校区申请开放",
        "transfer_close": "转澳洲校区申请截止",
        "graduation_apply_open": "毕业申请开放",
        "graduation_apply_close": "毕业申请截止",
        "graduation_ceremony": "毕业典礼",
        "me_apply_close": "语言班（ME）国际生申请截止",
        "me_visa_close": "语言班（ME）学生签证申请截止",
        "me_start": "语言班（ME）迎新与开学",
        "holiday": "学校休息",
        "allocate_pref_open": "Allocate+ 开始填上课时间偏好",
        "allocate_pref_close": "Allocate+ 填时间偏好截止",
        "allocate_adjust_open": "Allocate+ 开放调整课表",
        "allocate_adjust_close": "Allocate+ 调整课表截止",
        "wes_open": "WES 开放选课（新生首次选课）",
        "reenrol": "WES 续注册（选下一学年的课）",
        "reenrol_late": "WES 逾期续注册（要交逾期费）",
    },
}

PERIOD_LABELS: dict[str, dict[str, str]] = {
    "en": {
        "S1-01": "Semester 1",
        "S2-01": "Semester 2",
        "OCT-MY-01": "October intake",
        "ME": "Monash English",
    },
    "zh": {
        "S1-01": "第一学期",
        "S2-01": "第二学期",
        "OCT-MY-01": "十月入学",
        "ME": "Monash English语言班",
    },
}

ITEM_NAME_ZH = {
    "April": "4月毕业季",
    "November": "11月毕业季",
    "May": "5月毕业季",
    "Sep/Oct": "9至10月毕业季",
    "20-week Feb": "20周·2月班",
    "20-week Aug": "20周·8月班",
    "10-week May": "10周·5月班",
    "10-week Oct": "10周·10月班",
}

MONTHS_EN = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")

_END = r"(?![0-9a-z])"
_DATE_PERIODS = (
    (
        re.compile(
            rf"(?<![a-z])s1(?:-01)?{_END}|第一学期|第1学期|semester\s*(?:one|1){_END}", re.I
        ),
        "S1-01",
    ),
    (
        re.compile(
            rf"(?<![a-z])s2(?:-01)?{_END}|第二学期|第2学期|semester\s*(?:two|2){_END}", re.I
        ),
        "S2-01",
    ),
    (
        re.compile(r"oct(?:-my-01|(?:ober)?\s*intake)|(?:十|10)月(?:份)?(?:入学|intake)", re.I),
        "OCT-MY-01",
    ),
)
_DATE_YEAR = re.compile(
    rf"(?<![0-9])(?:20([0-9]{{2}})(?![0-9])|(2[0-9])(?=\s*(?:年|s[12]{_END})))", re.I
)

# Strict residual-free allowlist for only_asks_date().
# Only calendar topics, year/semester/campus scope, and neutral "when/date" words
# are accepted; any leftover word (an unfamiliar topic, rule, fee, duration,
# appeal, or external exam) causes fullmatch to fail and returns None.
_ZH_SCOPE_AND_FILLERS = (
    "请问", "我想问", "我想知道", "想知道", "想问", "问下", "问一下", "一下", "帮我", "查", "看看",
    "马莫", "莫纳什", "马来西亚", "马来", "马校", "大马", "澳洲", "澳大利亚", "澳莫",
    "校区", "学校", "大学", "我们",
    "今年", "明年", "后年", "这学期", "本学期", "下学期", "下个学期", "新学期", "这学年",
    "第一学期", "第1学期", "第二学期", "第2学期", "十月入学", "10月入学", "学期",
    "什么时候", "啥时候", "什么时间", "什么", "啥", "哪些", "哪几天", "哪天",
    "几号", "几月", "几个", "几天", "还有多久", "还有几天",
    "时间表", "时间", "日期", "安排", "日历", "关键日期", "截止日期", "截止日",
    "接下来", "下一个", "下一次", "下次", "下个", "最近", "近期", "具体", "大概", "到底",
    "开始", "截止", "结束", "开放", "关闭", "公布", "发布", "出来",
    "期末", "期中", "缴纳", "交", "缴", "出", "有", "是",
    "的", "了", "吗", "嘛", "呢", "啊", "呀", "吧",
)

_EN_SCOPE_AND_FILLERS = (
    "monash", "malaysia", "australia", "clayton", "caulfield", "peninsula", "parkville",
    "campus", "university",
    "semester", "semesters", "term", "terms", "teaching", "classes", "class",
    "intake", "october", "one", "two",
    "this", "next", "upcoming", "current", "new", "year",
    "when", "what", "which", "date", "dates", "time", "times", "schedule", "calendar",
    "deadline", "deadlines", "key", "important", "all", "full",
    "start", "starts", "starting", "begin", "begins", "end", "ends",
    "open", "opens", "close", "closes", "come", "comes", "out",
    "release", "released", "due", "period", "periods",
    "final", "mid", "public", "last day", "day", "off", "closed",
    "is", "are", "do", "does", "will", "the", "a", "an", "for", "of", "in", "at", "on", "to",
    "my", "our", "please",
)

_SCOPE_PATTERNS = (
    r"20\d{2}\s*年?",
    r"(?<![0-9a-z])2\d\s*s[12](?![0-9a-z])",
    r"2\d\s*年",
    r"(?<![0-9a-z])s[12](?:-01)?(?![0-9a-z])",
    r"(?<![0-9a-z])oct(?:-my-01|\s*intake)(?![0-9a-z])",
    r"(?:1[0-2]|[1-9]|十[一二]|[一二三四五六七八九十])月(?:份)?(?:\d{1,2}[日号])?",
    r"(?<![0-9a-z])semester\s*(?:one|two|1|2)(?![0-9a-z])",
)


def _build_date_only_regex() -> re.Pattern[str]:
    all_tokens = [
        *(w for words, _ in DATE_TOPICS for w in words),
        *DATE_ALL,
        *BARE_TOPICS,
        *(w for _, _, words in HOLIDAYS_ZH for w in words),
        *HOLIDAY_OFF,
        *_ZH_SCOPE_AND_FILLERS,
        *_EN_SCOPE_AND_FILLERS,
    ]
    ascii_tokens: list[str] = []
    non_ascii_tokens: list[str] = []
    for tok in dict.fromkeys(all_tokens):
        if tok.isascii():
            ascii_tokens.append(tok)
        else:
            non_ascii_tokens.append(tok)

    ascii_tokens.sort(key=len, reverse=True)
    non_ascii_tokens.sort(key=len, reverse=True)

    parts: list[str] = list(_SCOPE_PATTERNS)
    if ascii_tokens:
        # Word-boundary guards stop short English tokens from matching inside
        # unrelated words such as "appeal", "ielts", or "scholarship".
        ascii_alt = "|".join(re.escape(t) for t in ascii_tokens)
        parts.append(rf"(?<![a-z0-9])(?:{ascii_alt})(?![a-z0-9])")
    if non_ascii_tokens:
        parts.append("|".join(re.escape(t) for t in non_ascii_tokens))
    parts.append(r"[\s,，.。?？!！:：;；·/()（）\-–—]+")
    return re.compile(rf"(?:{'|'.join(parts)})+", re.I)


_DATE_ONLY = _build_date_only_regex()


def only_asks_date(question: str) -> bool:
    """Return True only when the whole question asks for calendar dates and nothing else."""
    text = (question or "").strip()
    if not text or _DEFINITION_RE.search(text):
        return False
    return bool(_DATE_ONLY.fullmatch(text))


@dataclass(frozen=True)
class DateQuery:
    kinds: tuple[str, ...]
    campus: str
    period: str | None = None
    year: int | None = None
    holidays: tuple[str, ...] = ()
    school_break: bool = False


def _has_phrase(low: str, phrase: str) -> bool:
    if phrase.isascii():
        return bool(re.search(rf"(?<![a-z0-9]){re.escape(phrase)}(?![a-z0-9])", low))
    return phrase in low


def holidays_named(question: str) -> tuple[str, ...]:
    low = (question or "").lower()
    return tuple(
        en for en, _, words in HOLIDAYS_ZH
        if any(_has_phrase(low, w) for w in words)
    )


def date_scope(question: str) -> tuple[str | None, int | None]:
    period = next((code for pat, code in _DATE_PERIODS if pat.search(question)), None)
    match = _DATE_YEAR.search(question)
    year = (2000 + int(match[1] or match[2])) if match else None
    return period, year


def resolve_campus(question: str, default_campus: str | None = None) -> str:
    low = (question or "").lower()
    if any(_has_phrase(low, w) for w in AUSTRALIA_WORDS):
        return "australia"
    if any(_has_phrase(low, w) for w in MALAYSIA_WORDS):
        return "malaysia"
    if default_campus in ("malaysia", "australia"):
        return default_campus
    return "malaysia"


def detect_date_query(question: str, *, default_campus: str | None = None) -> DateQuery | None:
    """Return a DateQuery when the question asks only for official calendar dates, else None."""
    text = (question or "").strip()
    if not text or extract_unit_codes(text):
        return None
    if not only_asks_date(text):
        return None

    low = text.lower()
    campus = resolve_campus(text, default_campus)
    period, year = date_scope(text)
    named = holidays_named(text)
    school_break = any(_has_phrase(low, w) for w in SCHOOL_BREAK)

    if any(_has_phrase(low, w) for w in DATE_ALL):
        return DateQuery(
            kinds=tuple(KEY_DATE_LABELS["en"].keys()),
            campus=campus,
            period=period,
            year=year,
        )

    kinds: list[str] = []
    for words, topic_kinds in DATE_TOPICS:
        if any(_has_phrase(low, w) for w in words):
            kinds.extend(k for k in topic_kinds if k not in kinds)

    if "me_start" in kinds and not any(
        w in low for w in ("本科", "硕士", "正课", "第一学期", "第二学期")
    ):
        kinds = [k for k in kinds if k not in ("orientation", "teaching_start")]
    if "deferred_exams" in kinds:
        kinds = [k for k in kinds if k not in ("exam_timetable", "swot_vac", "exams", "results")]

    stripped_census = low.replace("census date", "")
    when = any(
        _has_phrase(stripped_census if w == "date" else low, w)
        for w in DATE_WHEN
    )
    bare = any(_has_phrase(low, w) for w in BARE_TOPICS)
    has_scope = period is not None or year is not None

    if not kinds and not named:
        # Whole sentence is asking for general calendar deadlines (e.g.
        # "这学期有哪些截止日期" or "key deadlines") with no extra topic words.
        if any(_has_phrase(low, w) for w in ("截止日期", "截止日", "deadline", "deadlines")):
            return DateQuery(kinds=DEADLINES, campus=campus, period=period, year=year)
        if when and (period is not None or "学期" in low or _has_phrase(low, "semester")):
            return DateQuery(
                kinds=("orientation", "teaching_start", "exams", "teaching_end"),
                campus=campus,
                period=period,
                year=year,
            )
        return None

    asks = when or bare or (named and any(_has_phrase(low, w) for w in HOLIDAY_OFF)) or (
        has_scope and ("census" in kinds or "teaching_start" in kinds or "exams" in kinds)
    )
    if not asks:
        return None

    if "holiday" in kinds and not named:
        public_words = ("公共假期", "公共假", "公假", "public holiday", "public holidays", "节假日")
        if any(_has_phrase(low, w) for w in public_words):
            pass
        elif any(k in kinds for k in ("mid_break", "exams")):
            kinds.remove("holiday")
        else:
            kinds.insert(0, "mid_break")
    if named and "holiday" not in kinds:
        kinds.append("holiday")

    return DateQuery(
        kinds=tuple(kinds),
        campus=campus,
        period=period,
        year=year,
        holidays=named,
        school_break=school_break,
    )


def _academic_year(item: dict[str, Any]) -> int:
    year, month, _ = (int(part) for part in item["date"].split("-"))
    return year - 1 if item.get("period") == "OCT-MY-01" and month <= 6 else year


def filter_key_dates(collected: dict[str, Any], dq: DateQuery) -> list[dict[str, Any]]:
    items = [
        item for item in (collected.get("items") or [])
        if item.get("kind") in dq.kinds and item.get("kind") in KEY_DATE_LABELS["en"]
    ]
    if dq.period:
        items = [item for item in items if item.get("period") == dq.period]
    if dq.year is not None:
        items = [item for item in items if _academic_year(item) == dq.year]
    if dq.holidays:
        items = [
            item for item in items
            if item.get("kind") != "holiday"
            or any(h in (item.get("name") or "").lower() for h in dq.holidays)
        ]
    return items


def _format_day(iso: str, lang: str) -> str:
    d = date.fromisoformat(iso)
    if lang == "zh":
        return f"{d.year}年{d.month}月{d.day}日"
    return f"{d.day} {MONTHS_EN[d.month - 1]} {d.year}"


def _format_range(item: dict[str, Any], lang: str) -> str:
    start = _format_day(item["date"], lang)
    end = item.get("end")
    text = f"{start}至{_format_day(end, lang)}" if (end and lang == "zh") else (
        f"{start} to {_format_day(end, lang)}" if end else start
    )
    if item.get("time"):
        text = f"{text} {item['time']}"
    return text


def _holiday_label(name: str, lang: str) -> str:
    if lang != "zh":
        return name
    low = name.lower()
    zh = next((label for en, label, _ in HOLIDAYS_ZH if en in low), None)
    if not zh or low in zh.lower():
        return zh or name
    return f"{zh} ({name})"


def _event_label(item: dict[str, Any], lang: str) -> str:
    kind = item["kind"]
    if kind == "holiday" and item.get("name"):
        closed = KEY_DATE_LABELS[lang]["holiday"]
        name = _holiday_label(item["name"], lang)
        return f"{name}（{closed}）" if lang == "zh" else f"{name} ({closed})"
    return KEY_DATE_LABELS[lang].get(kind, kind)


def _period_label(item: dict[str, Any], lang: str) -> str:
    period = PERIOD_LABELS[lang].get(item.get("period") or "", item.get("period") or "")
    extra = ""
    if item.get("kind") != "holiday" and item.get("name"):
        extra = ITEM_NAME_ZH.get(item["name"], item["name"]) if lang == "zh" else item["name"]
    parts = [p for p in (period, extra) if p]
    return " · ".join(parts) if parts else ""


def build_key_dates_answer(
    collected: dict[str, Any],
    dq: DateQuery,
    *,
    locale: str | None,
    official_caveat: str,
    limit: int = 6,
) -> dict[str, Any] | None:
    """Turn filtered key dates into a structured /ask payload, or None when empty."""
    matched = filter_key_dates(collected, dq)
    if not matched:
        return None

    lang = "zh" if locale == "zh" else "en"
    shown = matched[:limit]
    first = shown[0]
    first_period = _period_label(first, lang)
    first_range = _format_range(first, lang)
    first_event = _event_label(first, lang)
    if lang == "zh":
        headline = f"{first_range}：{first_event}" + (f"（{first_period}）" if first_period else "")
    else:
        headline = f"{first_range}: {first_event}" + (f" ({first_period})" if first_period else "")

    rows = [
        {
            "date": _format_range(item, lang),
            "event": _event_label(item, lang),
            "period": _period_label(item, lang),
        }
        for item in shown
    ]

    extra = len(matched) - len(shown)
    caption = None
    caption_key = None
    caption_params: dict[str, Any] | None = None
    if dq.school_break:
        caption_key = "answer.keyDates.schoolBreak"
        caption = (
            "Monash does not list winter or summer holidays separately. "
            "The break runs between final assessments and the next semester start."
        )
    elif extra > 0:
        caption_key = "answer.keyDates.more"
        caption = f"{extra} more matching dates are listed on the full calendar."
        caption_params = {"extra": extra}

    table_block: dict[str, Any] = {
        "type": "table",
        "columns": ["Date", "Event", "Teaching period"],
        "column_keys": ["answer.col.date", "answer.col.event", "answer.col.period"],
        "keys": ["date", "event", "period"],
        "rows": rows,
        "caption": caption,
        "caption_key": caption_key,
        "caption_params": caption_params,
    }

    blocks: list[dict[str, Any]] = [
        {
            "type": "verdict",
            "key": "answer.keyDates.summary",
            "params": {"summary": headline},
            "text": headline,
        },
        table_block,
        {
            "type": "link",
            "to": "/dates",
            "label": "View full key dates",
            "label_key": "answer.openDates",
        },
    ]

    used_slugs = list(dict.fromkeys(item["source"] for item in shown if item.get("source")))
    raw_sources = collected.get("sources") or {}
    sources = [
        {
            "kind": "official",
            "label": raw_sources[slug]["title"],
            "url": raw_sources[slug]["url"],
            "last_checked": raw_sources[slug].get("last_checked"),
        }
        for slug in used_slugs
        if slug in raw_sources and raw_sources[slug].get("url")
    ]

    title_key = (
        "answer.keyDates.titleAustralia" if dq.campus == "australia"
        else "answer.keyDates.titleMalaysia"
    )
    title = (
        "Key dates · Australia" if dq.campus == "australia"
        else "Key dates · Malaysia"
    )

    suggestions = (
        ["什么时候开学", "期末考试时间", "什么时候放假", "Census date什么时候"]
        if lang == "zh"
        else [
            "When does semester start?",
            "Final exam dates",
            "When are the holidays?",
            "When is census date?",
        ]
    )

    return {
        "answer_type": "key_dates",
        "applies_to": dq.campus,
        "title": title,
        "title_key": title_key,
        "title_params": {},
        "blocks": blocks,
        "sources": sources,
        "caveat": official_caveat,
        "caveat_key": "answer.caveat.official",
        "suggestions": suggestions[:3],
    }
