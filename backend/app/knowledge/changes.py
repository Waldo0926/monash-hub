"""What changed on the official pages that curated answers cite.

The crawler keeps every version of a page (OfficialPageVersion), but the FAQ
answers and the WeChat bot's answers are written by hand, so a change on
monash.edu reached the page text and nobody noticed that an answer built on it
was now out of date. On 2026-12-17 Monash announced free graduation ceremonies
on the graduations page and both answers still said nothing about it.

This module lists the pages that changed since a given time, with the
sentences that were added and removed, and the FAQ entries that cite each page.
The bot polls it and tells the owner (see wechat-bot ``wxbot/watch.py``).
"""
from __future__ import annotations

import difflib
import re
from datetime import datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.knowledge.faq_seed import FAQ_SEEDS
from app.knowledge.key_dates import PRINCIPAL, principal_calendar_rows
from app.models.knowledge import FaqEntry, OfficialPage, OfficialPageVersion

#: A change is cut to this many added and this many removed sentences: the
#: point is to show the owner what moved, and the page is one tap away.
MAX_LINES = 8
MAX_LINE_CHARS = 300
MAX_PAGES = 50

_SENTENCE_END = re.compile(r"(?<=[。！？])\s*|(?<=[.!?])\s+|\n+")


def sentences(text: str | None) -> list[str]:
    """The sentences and lines of a page's clean text, whitespace squeezed."""
    out = []
    for part in _SENTENCE_END.split(text or ""):
        line = " ".join(part.split())
        if line:
            out.append(line)
    return out


def _clip(line: str) -> str:
    return line if len(line) <= MAX_LINE_CHARS else line[: MAX_LINE_CHARS - 1] + "…"


def sentence_diff(old: str | None, new: str | None) -> dict[str, Any]:
    """Sentences added and removed between two versions of a page.

    Sentence level, not character level: a reworded deadline should show as the
    old sentence and the new one, which is what a person checks an answer against.
    """
    before, after = sentences(old), sentences(new)
    added: list[str] = []
    removed: list[str] = []
    matcher = difflib.SequenceMatcher(a=before, b=after, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag in ("replace", "delete"):
            removed.extend(before[i1:i2])
        if tag in ("replace", "insert"):
            added.extend(after[j1:j2])
    # A sentence that only moved is not a change.
    moved = set(added) & set(removed)
    added = [s for s in added if s not in moved]
    removed = [s for s in removed if s not in moved]
    return {
        "added": [_clip(s) for s in added[:MAX_LINES]],
        "removed": [_clip(s) for s in removed[:MAX_LINES]],
        "more_added": max(0, len(added) - MAX_LINES),
        "more_removed": max(0, len(removed) - MAX_LINES),
    }


_CALENDAR_EVENT = re.compile(
    r"census date|last day to withdraw|mid.semester break|swot vac|"
    r"final assessments?(?: period)?[: ]+(?:start|end|begin)",
    re.IGNORECASE,
)


def calendar_diff(old: list[dict], new: list[dict], around: int) -> dict[str, Any]:
    before = principal_calendar_rows(old, around)
    after = principal_calendar_rows(new, around)
    result: dict[str, Any] = {}
    for side, entries in (("added", after - before), ("removed", before - after)):
        events = [(day, text) for day, text in sorted(entries) if _CALENDAR_EVENT.search(text)]
        result[side] = [_clip(f"{day.isoformat()} · {text}") for day, text in events[:MAX_LINES]]
        result[f"more_{side}"] = max(0, len(events) - MAX_LINES)
    return result


def _faq_citations(db: Session) -> dict[int, list[dict[str, str]]]:
    """page id -> the FAQ entries citing it, as the main source or a Malaysia source."""
    by_slug = {
        page.slug: page.id
        for page in db.scalars(select(OfficialPage))
    }
    cited: dict[int, list[dict[str, str]]] = {}
    for entry in db.scalars(select(FaqEntry).order_by(FaqEntry.slug)):
        if entry.official_page_id is not None:
            cited.setdefault(entry.official_page_id, []).append(
                {"slug": entry.slug, "question": entry.question})
    questions = {entry.slug: entry.question for entry in db.scalars(select(FaqEntry))}
    for seed in FAQ_SEEDS:
        for slug in seed.malaysia_pages:
            page_id = by_slug.get(slug)
            if page_id is None or seed.slug not in questions:
                continue
            refs = cited.setdefault(page_id, [])
            if all(ref["slug"] != seed.slug for ref in refs):
                refs.append({"slug": seed.slug, "question": questions[seed.slug]})
    return cited


def changes_since(db: Session, since: datetime, *, cited_only: bool = False) -> list[dict]:
    """Pages whose text changed after ``since``, oldest change first.

    Each page is compared with the last version captured at or before
    ``since``, so several changes inside the window read as one. A page first
    read inside the window has nothing to compare with and is left out.
    """
    pages = db.scalars(
        select(OfficialPage)
        .where(OfficialPage.last_changed > since, OfficialPage.status == "ok")
        .order_by(OfficialPage.last_changed)
        .limit(MAX_PAGES * 4)
    ).all()
    cited = _faq_citations(db)
    out: list[dict] = []
    for page in pages:
        faqs = cited.get(page.id, [])
        if cited_only and not faqs:
            continue
        base = db.scalar(
            select(OfficialPageVersion)
            .where(OfficialPageVersion.page_id == page.id,
                   OfficialPageVersion.captured_at <= since)
            .order_by(OfficialPageVersion.captured_at.desc(), OfficialPageVersion.id.desc())
            .limit(1)
        )
        if base is None:
            continue
        diff = sentence_diff(base.clean_text, page.clean_text)
        if not (diff["added"] or diff["removed"]):
            # Only markup or whitespace moved.
            continue
        if page.slug == PRINCIPAL["malaysia"] and base.blocks and page.blocks:
            diff["calendar"] = calendar_diff(base.blocks, page.blocks, since.year)
        out.append({
            "slug": page.slug,
            "title": page.title,
            "url": page.canonical_url,
            "applies_to": page.applies_to,
            "changed_at": page.last_changed.isoformat() if page.last_changed else None,
            "faqs": faqs,
            **diff,
        })
        if len(out) >= MAX_PAGES:
            break
    return out
