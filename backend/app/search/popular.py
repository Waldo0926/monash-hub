"""The searches people make, counted by day, for the home page to show.

The home page used to list six searches to try that someone had typed into
the code, under a label that made them sound like statistics. These are the
statistics. A term is counted when a search for it found something, once per
search, in a row that holds the term, the day and a count and nothing else.

What is shown is the top few terms of the last two weeks. Two guards keep one
person from putting words on the home page: a day counts for at most
DAILY_CAP searches of a term, and a term has to have been searched on two
different days. Terms that look like something personal (an address, a long
number, a sentence) are never counted at all.
"""
from __future__ import annotations

import logging
import re
import time
from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models.search_terms import SearchTerm

log = logging.getLogger(__name__)

MIN_LENGTH = 2
MAX_LENGTH = 60
MAX_WORDS = 4
# The window the home page reads, how many searches of a term one day may add,
# and on how many different days a term must have been searched to be shown.
DAYS = 14
DAILY_CAP = 20
MIN_DAYS = 2
# Rows older than this are dropped when the list is next rebuilt.
KEEP_DAYS = 60
CACHE_SECONDS = 600

_CODE = re.compile(r"^(?:[a-z]{3}\d{4}|[a-z]\d{4})$")
_SPACED_CODE = re.compile(r"^([a-z]{3}|[a-z])\s+(\d{4})$", re.I)
_PARTIAL_CODE = re.compile(r"^[a-z]{3}\s*\d{1,3}$", re.I)
_SHORT_LATIN = re.compile(r"^[a-z]{2,4}$", re.I)
_LONG_NUMBER = re.compile(r"\d{6,}")

IGNORED_USER_AGENT_TOKENS = ("monash-hub-smoke",)

# Standalone 2-4 letter acronyms and words students genuinely search for.
# Other 2-4 letter Latin strings (such as "Etw", "Mg", "Fit") are treated as
# incomplete unit-code prefixes and left out of popular searches.
KNOWN_SHORT_TERMS = frozenset({
    "ai", "cs", "ds", "it", "se",
    "wam", "gpa", "cgpa", "wes", "coe", "emgs", "eval", "oshc", "sst",
    "fee", "fees", "exam", "visa", "phd", "mba", "gip", "meb", "msu",
})

ZERO_PREFIX = "zero:"
MAX_ZERO_LENGTH = 40
MAX_ZERO_WORDS = 3
_ZERO_DISALLOWED = re.compile(
    r"[?？!！\[\]()<>\"'`/\\]|(?:\.(?:com|edu|org|net|my|au|cn)\b)|www\.", re.I
)
_FIVE_PLUS_DIGITS = re.compile(r"\d{5,}")

_cache: dict[int, tuple[float, list[dict]]] = {}


def is_ignored_user_agent(user_agent: str | None) -> bool:
    """Return True for automated smoke probes that should not skew search stats."""
    if not user_agent:
        return False
    lowered = user_agent.lower()
    return any(token in lowered for token in IGNORED_USER_AGENT_TOKENS)


def normalise(query: str) -> str | None:
    """The term to count, or None when the query is not one to keep."""
    term = " ".join(query.split())
    spaced = _SPACED_CODE.fullmatch(term)
    if spaced:
        term = f"{spaced.group(1)}{spaced.group(2)}".upper()
    if not MIN_LENGTH <= len(term) <= MAX_LENGTH:
        return None
    if len(term.split()) > MAX_WORDS:
        return None
    # An email address, a phone or student number, a pasted link: none of them
    # is a search anyone else should see, whatever it found.
    if "@" in term or "://" in term or _LONG_NUMBER.search(term):
        return None
    # Incomplete unit-code prefixes ("Etw", "Mg", "FIT21") appear when a visitor
    # pauses or submits mid-typing.
    if _PARTIAL_CODE.fullmatch(term):
        return None
    if _SHORT_LATIN.fullmatch(term) and term.lower() not in KNOWN_SHORT_TERMS:
        return None
    return term


def label_for(term: str) -> str:
    """How the term reads on the page: codes in capitals, the rest as typed."""
    return term.upper() if _CODE.match(term.lower()) else term


def record(db: Session, query: str) -> None:
    """Count one search of ``query`` today. Never raises: a count is not worth a failed search."""
    term = normalise(query)
    if term is None:
        return
    key = term.lower()
    try:
        statement = insert(SearchTerm).values(
            term=key, label=label_for(term), day=date.today(), hits=1
        )
        statement = statement.on_conflict_do_update(
            constraint="uq_search_terms_term_day", set_={"hits": SearchTerm.hits + 1}
        )
        db.execute(statement)
        db.commit()
    except Exception:
        log.warning("could not count search term", exc_info=True)
        db.rollback()


# Explicit missing-result feedback is stored as an aggregate only, in the
# existing daily term counter. No raw free-text, account, IP, or search history
# is saved. Values are limited to controlled categories or a unit/degree code.
MISSING_CATEGORIES = frozenset(("units", "degrees", "dates", "fees", "policies", "other"))
_FEEDBACK_CODE = re.compile(r"^(?:[a-z]{3}\d{4}|[a-z]\d{4})$")


def record_missing(db: Session, category: str, code: str | None = None) -> None:
    if category not in MISSING_CATEGORIES:
        raise ValueError("Unrecognised feedback category")
    term_code = (code or "").strip().lower()
    # Only a structurally valid unit/degree code can be kept. A query about
    # somebody's name, marks, visa or email never reaches persistent storage.
    token = (f"missing:code:{term_code}" if _FEEDBACK_CODE.fullmatch(term_code)
             else f"missing:category:{category}")
    stmt = insert(SearchTerm).values(term=token, label=token, day=date.today(), hits=1)
    stmt = stmt.on_conflict_do_update(
        constraint="uq_search_terms_term_day",
        set_={"hits": func.least(SearchTerm.hits + 1, DAILY_CAP)},
    )
    db.execute(stmt)
    db.commit()


def normalise_zero(query: str) -> str | None:
    """Stricter filter for zero-result queries so only short non-personal topics are kept."""
    term = normalise(query)
    if term is None or len(term) > MAX_ZERO_LENGTH or len(term.split()) > MAX_ZERO_WORDS:
        return None
    if _ZERO_DISALLOWED.search(term) or _FIVE_PLUS_DIGITS.search(term):
        return None
    return term


def record_zero_result(db: Session, query: str) -> None:
    """Count an anonymised zero-result topic query once per search, capped at DAILY_CAP."""
    term = normalise_zero(query)
    if term is None:
        return
    key = f"{ZERO_PREFIX}{term.lower()}"
    try:
        stmt = insert(SearchTerm).values(
            term=key, label=label_for(term), day=date.today(), hits=1
        )
        stmt = stmt.on_conflict_do_update(
            constraint="uq_search_terms_term_day",
            set_={"hits": func.least(SearchTerm.hits + 1, DAILY_CAP)},
        )
        db.execute(stmt)
        db.commit()
    except Exception:
        log.warning("could not count zero-result search term", exc_info=True)
        db.rollback()


def zero_results(
    db: Session,
    *,
    days: int = 30,
    min_days: int = 2,
    limit: int = 30,
    today: date | None = None,
) -> list[dict]:
    """Top recurring anonymised zero-result queries to guide official seed expansion."""
    day = today or date.today()
    since = day - timedelta(days=days - 1)
    capped = func.sum(func.least(SearchTerm.hits, DAILY_CAP))
    day_count = func.count(func.distinct(SearchTerm.day))
    rows = db.execute(
        select(
            SearchTerm.term,
            func.max(SearchTerm.label),
            capped.label("hits"),
            day_count.label("days"),
        )
        .where(SearchTerm.day >= since, SearchTerm.term.like(f"{ZERO_PREFIX}%"))
        .group_by(SearchTerm.term)
        .having(day_count >= min_days)
        .order_by(capped.desc(), day_count.desc(), SearchTerm.term)
        .limit(limit)
    ).all()
    return [
        {
            "term": term.removeprefix(ZERO_PREFIX),
            "label": label,
            "hits": int(hits),
            "days": int(days_seen),
        }
        for term, label, hits, days_seen in rows
    ]


def missing_feedback(
    db: Session,
    *,
    days: int = 30,
    limit: int = 30,
    today: date | None = None,
) -> list[dict]:
    """Aggregated opt-in missing-topic feedback counts."""
    day = today or date.today()
    since = day - timedelta(days=days - 1)
    capped = func.sum(func.least(SearchTerm.hits, DAILY_CAP))
    day_count = func.count(func.distinct(SearchTerm.day))
    rows = db.execute(
        select(SearchTerm.term, capped.label("hits"), day_count.label("days"))
        .where(SearchTerm.day >= since, SearchTerm.term.like("missing:%"))
        .group_by(SearchTerm.term)
        .order_by(capped.desc(), day_count.desc(), SearchTerm.term)
        .limit(limit)
    ).all()
    return [
        {"term": term, "hits": int(hits), "days": int(days_seen)}
        for term, hits, days_seen in rows
    ]


def popular(db: Session, limit: int = 6, *, today: date | None = None) -> list[dict]:
    """The most searched terms of the last DAYS days, most searched first."""
    now = time.monotonic()
    cached = _cache.get(limit)
    if cached and cached[0] > now and today is None:
        return cached[1]

    day = today or date.today()
    since = day - timedelta(days=DAYS - 1)
    rows = db.execute(
        select(SearchTerm.term, SearchTerm.label, SearchTerm.day, SearchTerm.hits)
        .where(
            SearchTerm.day >= since,
            ~SearchTerm.term.like("missing:%"),
            ~SearchTerm.term.like(f"{ZERO_PREFIX}%"),
        )
    ).all()

    by_day: dict[str, dict[date, int]] = {}
    labels: dict[str, str] = {}
    for raw_term, raw_label, row_day, hits in rows:
        norm = normalise(raw_term)
        if norm is None:
            continue
        key = norm.lower()
        day_hits = by_day.setdefault(key, {})
        day_hits[row_day] = day_hits.get(row_day, 0) + int(hits)
        candidate = label_for(norm) if _CODE.match(key) else raw_label
        if key not in labels or candidate > labels[key]:
            labels[key] = candidate

    aggregated: list[tuple[int, str, str]] = []
    for key, day_hits in by_day.items():
        if len(day_hits) < MIN_DAYS:
            continue
        total_hits = sum(min(h, DAILY_CAP) for h in day_hits.values())
        aggregated.append((total_hits, key, labels[key]))

    aggregated.sort(key=lambda item: (-item[0], item[1]))
    found = [
        {"term": key, "label": label, "hits": total_hits}
        for total_hits, key, label in aggregated[:limit]
    ]

    try:
        db.query(SearchTerm).filter(SearchTerm.day < day - timedelta(days=KEEP_DAYS)).delete()
        db.commit()
    except Exception:
        log.warning("could not prune search terms", exc_info=True)
        db.rollback()

    if today is None:
        _cache[limit] = (now + CACHE_SECONDS, found)
    return found


def clear_cache() -> None:
    _cache.clear()
