"""Fill the translation table by machine.

    python -m crawler.translate.run --locale zh --targets official
    python -m crawler.translate.run --locale zh --targets units --fields short
    python -m crawler.translate.run --locale zh --targets units --fields all
    python -m crawler.translate.run --locale zh --targets units --fields all --units FIT1008
    python -m crawler.translate.run --locale zh --targets all

Everything it writes is marked ``provenance='machine'``. A human row for the
same target wins on read, so re-running this can never overwrite somebody's
work, and translating a page by hand later simply takes precedence.

``--fields short`` is titles and the enumerable values - campus, teaching
period, assessment type. That is what a reader sees on the home page, in search
results and in a unit header, and it finishes in minutes. ``all`` adds the long
prose (overviews, learning outcomes, workload) and takes about an hour for a
full year of units on eight cores.

The work is idempotent and hash-keyed: a unit whose English has not changed
since it was last translated is skipped.
"""
from __future__ import annotations

import argparse
import hashlib
import logging
import os
import time
from collections import Counter
from collections.abc import Iterable, Iterator

from app.core.db import SessionLocal
from app.knowledge.glossary import GENERAL, HANDBOOK, LOCALES, STRUCTURE
from app.knowledge.reading_list import notes as reading_notes
from app.models.curriculum import AreaOfStudy, Course, CurriculumContainer
from app.models.handbook import Unit, UnitRequisiteGroup
from app.models.knowledge import FaqEntry, OfficialPage
from app.models.translation import (
    AREA_OF_STUDY,
    COURSE,
    FAQ_ENTRY,
    MACHINE,
    OFFICIAL_PAGE,
    PUBLISHED,
    UNIT,
    ContentTranslation,
)
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from crawler.official.seeds import SEEDS
from crawler.translate.engine import (
    Translator,
    english_left,
    has_words,
    misread_sense,
    quieten,
    stored_ok,
)
from crawler.translate.errors import OutOfTime

log = logging.getLogger("crawler.translate")

OFFLINE = "machine:argos+glossary"
TRANSLATOR_NAME = OFFLINE
#: Set by --allow-downgrade.
ALLOW_DOWNGRADE = False
#: Exit status of a run that never found the local model available.
EXIT_NO_MODEL = 3
PROGRESS_EVERY = 100


# --- collecting the English ------------------------------------------------

def _all_groups(groups) -> Iterator:
    """The groups and those nested in them: "one of these six" is a child of the
    prerequisite it belongs to, and the page shows both."""
    for group in groups:
        yield group
        yield from _all_groups(group.children)


def unit_strings(unit: Unit, *, long_prose: bool) -> list[str]:
    """Every string on a unit page worth translating, longest job last."""
    strings: list[str | None] = [
        unit.title,
        unit.level,
        unit.faculty,
        unit.school,
        unit.study_level,
    ]

    for offering in unit.offerings:
        strings += [offering.campus, offering.teaching_period, offering.attendance_mode]
    for assessment in unit.assessments:
        strings += [assessment.name, assessment.assessment_type, assessment.hurdle]
    for activity in unit.activities:
        strings += [activity.activity_type, activity.name]
    for group in _all_groups(unit.requisite_groups):
        strings.append(group.description)
        # The names the Handbook gives the units it points at. Historical
        # titles, sometimes: worth translating, not worth replacing.
        strings += [item.item_name for item in group.items]

    if long_prose:
        for field in (
            unit.overview,
            unit.workload_requirements,
            unit.assessment_summary,
            unit.teaching_approach,
            unit.areas_of_study,
            unit.contact_information,
            unit.special_notes,
            unit.handbook_statement,
            unit.attendance_requirements,
            unit.fieldwork,
            unit.other_unit_costs,
            unit.quota_info,
        ):
            strings += _paragraphs(field)
        for group in unit.enrolment_rules or []:
            strings.append(group.get("group"))
            for item in group.get("items") or []:
                strings += _paragraphs(item)
        for outcome in unit.learning_outcomes:
            strings += _paragraphs(outcome.description)
        for assessment in unit.assessments:
            strings += _paragraphs(assessment.description)
            strings += _paragraphs(assessment.hurdle_detail)
            strings.append(assessment.offering_scope)
        for group in unit.learning_resources or []:
            for item in group.get("items") or []:
                strings += reading_notes(item)

    return [s for s in strings if s and s.strip()]


def _paragraphs(text: str | None) -> list[str]:
    """The whole field and, when it has several, each paragraph.

    Both, because ``Translation.field`` tries the whole string first and falls
    back to paragraphs - and because paragraphs are what repeats across units.
    """
    if not text or not text.strip():
        return []
    whole = text.strip()
    parts = [p.strip() for p in whole.split("\n\n") if p.strip()]
    return [whole, *parts] if len(parts) > 1 else [whole]


def course_strings(course: Course, containers: list[CurriculumContainer]) -> list[str]:
    """A degree's own prose, plus the name of every requirement group under it.

    The group titles are the reason this exists. A course page is mostly an
    outline, and an outline of "Part A. Foundation studies" under a Chinese
    heading is the exact failure this whole translation layer was built to
    avoid. They are short and highly repeated across degrees, so the engine's
    cache makes 503 courses cost far less than 503 pages of prose.

    What it deliberately leaves alone is the long structural prose, for the
    reason given inline below.
    """
    strings: list[str | None] = [
        course.title, course.aqf_level, course.course_type, course.faculty, course.school
    ]
    strings += course.campuses or []
    strings += _paragraphs(course.overview)
    # Not structure_text or requirements_text. They are the longest prose on a
    # course page - five thousand characters against the overview's fifteen
    # hundred - and nothing renders them yet. Translating what is not shown is
    # four fifths of this job for none of its value; when a page displays them,
    # this is one line.
    for container in containers:
        strings.append(container.title)
        strings += _paragraphs(container.description)
        strings += _paragraphs(container.footnote)
    return [s.strip() for s in strings if s and s.strip()]


def aos_strings(aos: AreaOfStudy, containers: list[CurriculumContainer]) -> list[str]:
    strings: list[str | None] = [aos.title, aos.aos_type, aos.study_level, aos.faculty, aos.school]
    strings += _paragraphs(aos.overview)
    for container in containers:
        strings.append(container.title)
        strings += _paragraphs(container.description)
        strings += _paragraphs(container.footnote)
    return [s.strip() for s in strings if s and s.strip()]


def page_strings(page: OfficialPage) -> list[str]:
    """Every string a guide page renders: title, summary, and the blocks."""
    strings: list[str | None] = [page.title, page.summary]
    for block in page.blocks or []:
        kind = block.get("type")
        if kind == "heading":
            strings.append(block.get("text"))
        elif kind == "paragraph":
            strings.append(_join(block.get("spans")))
        elif kind == "list":
            strings += [_join(item) for item in block.get("items") or []]
        elif kind == "table":
            strings.append(block.get("caption"))
            strings += [_join(link) for link in block.get("links") or []]
            strings += list(block.get("columns") or [])
            for row in ((block.get("head") or []) + (block.get("rows") or [])
                        + (block.get("foot") or [])):
                strings += list(row)
    # Stripped, because that is how translations are stored and looked up. A
    # summary cut at 400 characters can end in a space, and 18 of them were
    # never sent for it: the string to retry was not the one on the page.
    return [s.strip() for s in strings if s and s.strip()]


def _join(spans: list[dict] | None) -> str:
    return "".join(s.get("text", "") for s in spans or []).strip()


#: Longer than this, a bold opening is the start of a sentence, not a label.
_LABEL_MAX = 40


def labelled(spans: list[dict] | None) -> tuple[str, str] | None:
    """A paragraph that opens with a bold label: (label, the rest), or None.

    Monash Malaysia's study abroad pages write "<strong>How to apply</strong>
    Visit: ...". Handed over as one string the label ran into the sentence -
    如何申请访问 (how to apply to visit) - or was dropped. The rest has to
    start a sentence of its own, so a bold subject ("**All grades** must be")
    is still one sentence.
    """
    if not spans or len(spans) < 2 or not spans[0].get("bold") or spans[1].get("bold"):
        return None
    label = (spans[0].get("text") or "").strip()
    rest = _join(spans[1:])
    if not label or not rest or len(label) > _LABEL_MAX or label[-1] in ".!?":
        return None
    if not (label.endswith(":") or rest[0].isupper() or rest[0].isdigit()):
        return None
    return label.rstrip(":").strip(), rest.lstrip(":").strip()


def page_labels(page: OfficialPage) -> dict[str, tuple[str, str]]:
    """The labelled paragraphs of a page, by the string ``page_strings`` lists."""
    found: dict[str, tuple[str, str]] = {}
    for block in page.blocks or []:
        if block.get("type") == "paragraph" and (parts := labelled(block.get("spans"))):
            found[_join(block.get("spans"))] = parts
    return found


def translate_strings(translator: Translator, wanted: list[str],
                      labels: dict[str, tuple[str, str]]) -> dict[str, str]:
    """Translate a page's strings, a labelled paragraph as its two parts."""
    plain = [s for s in wanted if s not in labels]
    parts = [part for s in wanted if s in labels for part in labels[s]]
    done = translator.many(plain + parts)
    strings = {s: done[s] for s in plain if s in done}
    colon = "：" if translator.locale == "zh" else ": "
    for joined in wanted:
        if joined in labels:
            label, rest = labels[joined]
            if rest not in done:
                continue
            if label in done:
                strings[joined] = f"{done[label]}{colon}{done[rest]}"
            elif not has_words(label):
                # A bold "*" or "1" is the mark of a footnote. There is nothing
                # in it to translate, and the note was thrown away over it.
                strings[joined] = f"{label} {done[rest]}"
    return strings


# --- writing ---------------------------------------------------------------

# Widest first. "fields=all+resources" is "fields=all" with the learning
# resources added; it is a new name so units done before then are picked up
# again (with their stored strings primed, so only the new ones go out).
SCOPES = ("fields=all+full-handbook", "fields=all+resources", "fields=all", "fields=short")


def store(db, *, locale: str, target_type: str, target_key: str,
          strings: dict[str, str], source_hash: str | None, scope: str = "",
          attempted: Iterable[str] = (), rejections: dict[str, dict] | None = None) -> None:
    """Upsert the machine row for one target.

    ``attempted`` is every string sent this time. The ones that did not come
    back are counted in ``data["failed"]``, so a target whose hash has not moved
    still gets them tried again on the next run, up to ``MAX_RETRIES`` times.

    ``rejections`` is ``Translator.rejections``. What it says about these
    strings goes into ``data["rejected"]``, for ``crawler.translate.rejected``.
    """
    attempted = {key.strip() for key in attempted if key and key.strip()}
    if not strings and not attempted:
        return
    row = db.scalar(
        select(ContentTranslation).where(
            ContentTranslation.locale == locale,
            ContentTranslation.target_type == target_type,
            ContentTranslation.target_key == target_key,
            ContentTranslation.field == "content",
            ContentTranslation.provenance == MACHINE,
        )
    )
    if row is None and not strings:
        return
    if row is None:
        row = ContentTranslation(
            locale=locale,
            target_type=target_type,
            target_key=target_key,
            field="content",
            provenance=MACHINE,
        )
        db.add(row)
    # Merged, not replaced. A pass that covers fewer strings than the last one
    # is not evidence that the others are wrong: running `--fields short` after
    # `--fields all` used to overwrite every overview, outcome and workload
    # paragraph with a map that did not contain them, and the pages silently
    # went back to English.
    #
    # A key whose English has since changed is left behind rather than deleted.
    # It costs a little room and can never be read: the lookup is by the exact
    # sentence, so a sentence that no longer exists is never asked for.
    existing = ((row.data or {}).get("strings") or {}) if row.data else {}
    # The sentences kept from another engine are remembered, so that --upgrade
    # does not take them for this engine's own work next time.
    others = _from_others(row.data) if row.translator == TRANSLATOR_NAME else {
        string_id(key) for key in existing
    }
    others -= {string_id(key) for key in strings}
    failed = _failed(row.data)
    rejected = dict((row.data or {}).get("rejected") or {})
    merged = {**existing, **strings}
    for key in attempted:
        rejected.pop(string_id(key), None)
        if found := _rejection(key, strings.get(key), rejections or {}):
            rejected[string_id(key)] = found
        fresh = key in strings and not english_left(key, strings[key])
        if fresh and not misread_sense(key, strings[key]):
            failed.pop(string_id(key), None)
            continue
        failed[string_id(key)] = failed.get(string_id(key), 0) + 1
        if fresh:
            # The model chose the term's wording by itself. Kept, because one
            # wrong word reads better than English, and counted, because
            # `stored_ok` would otherwise send it back every night.
            continue
        # A stored value that is itself broken (练习/s) is worse than English,
        # and it only reaches here because a retry did not replace it.
        if key in merged and not stored_ok(key, merged[key]):
            del merged[key]
    row.data = {"strings": merged}
    if others:
        row.data["others"] = sorted(others)
    if failed:
        row.data["failed"] = dict(sorted(failed.items()))
        row.data["checks"] = CHECKS_VERSION
    if rejected:
        row.data["rejected"] = dict(sorted(rejected.items()))
    # The widest pass this row has seen, so that a later `short` does not make
    # an `all` row look as though the long prose still needs doing.
    widest = next((s for s in SCOPES if s in (row.note or "", scope)), scope)
    # The source hash is what the caller passed: a unit's own hash, or for a
    # unit in several Handbook years the digest from `years_marker`. `load_many`
    # only warns "may be out of date" for whole-field translations (`text`), so
    # a string-map row like this one is never flagged by it.
    row.source_hash = source_hash
    row.status = PUBLISHED
    row.translator = TRANSLATOR_NAME
    row.note = widest or None


def _rejection(source: str, translated: str | None, rejections: dict[str, dict]) -> dict | None:
    """What to keep about a string that is English, or has English left in it.

    A long string is translated in pieces, and it is a piece that is turned
    down: the piece is in the string and, when the rest went through, still in
    its translation.
    """
    if translated is None and source in rejections:
        pieces = [source]
    else:
        pieces = [piece for piece in rejections
                  if piece != source and piece in source
                  and (translated is None or piece in translated)]
    if not pieces:
        return None
    piece = max(pieces, key=len)
    entry = rejections[piece]
    return {"source": piece[:200], "checks": list(entry["checks"]), "reply": entry["reply"][:400]}


def string_id(source: str) -> str:
    """A short name for one English string. The strings themselves are long."""
    return hashlib.sha256(source.encode()).hexdigest()[:12]


def _from_others(data: dict | None) -> set[str]:
    """Which stored strings came from another engine than the row's translator."""
    return set((data or {}).get("others") or [])


#: How many runs a string that keeps failing is tried again on a target whose
#: English has not changed. After that it stays English until the English, the
#: engine or a --refresh gives it a new chance, so one sentence the model always
#: times out on does not cost a model call every night.
MAX_RETRIES = 3

#: Raised when a check changes what it lets through. Counts from before are
#: dropped, so a sentence an old check gave up on is tried again.
CHECKS_VERSION = 4


def _failed(data: dict | None) -> dict[str, int]:
    """String id -> how many runs in a row it came back empty, under these checks."""
    if (data or {}).get("checks") != CHECKS_VERSION:
        return {}
    return {key: int(count) for key, count in ((data or {}).get("failed") or {}).items()}


def _to_retry(db, locale: str, target_type: str, target_key: str,
              wanted: Iterable[str]) -> list[str]:
    """The strings of an up to date target that have no usable translation yet.

    Before this, a unit or course whose hash had not moved was skipped whole,
    so a sentence the model missed once stayed English for good. The first
    night on the new model left 10 like that.
    """
    data = db.scalar(
        select(ContentTranslation.data).where(
            ContentTranslation.locale == locale,
            ContentTranslation.target_type == target_type,
            ContentTranslation.target_key == target_key,
            ContentTranslation.field == "content",
            ContentTranslation.provenance == MACHINE,
        )
    )
    have = (data or {}).get("strings") or {}
    failed = _failed(data)
    retry: list[str] = []
    seen: set[str] = set()
    for source in wanted:
        key = (source or "").strip()
        if key in seen or not has_words(key):
            continue
        seen.add(key)
        if key in have and stored_ok(key, have[key]) and not english_left(key, have[key]):
            continue
        if failed.get(string_id(key), 0) >= MAX_RETRIES:
            continue
        retry.append(key)
    return retry


def _keep(meta: tuple[str | None, str | None, str] | None) -> bool:
    """Whether this row is better than what the running engine would write.

    The offline model is the default, so a command that forgot --engine wrote
    over a chat model's rows. On 2026-12-17 that put the offline model's name on
    every unit: most sentences were reused, but nobody could tell which, and
    changed ones were translated by the weaker model.
    """
    return (
        TRANSLATOR_NAME == OFFLINE
        and not ALLOW_DOWNGRADE
        and meta is not None
        and (meta[2] or "").startswith("machine:llm:")
    )


def _stored_strings(
    db, locale: str, target_type: str, target_key: str, *, own: bool = False
) -> dict[str, str]:
    """The machine string map already stored for one target, to prime the translator.

    ``own`` leaves out the strings another engine wrote.
    """
    data = db.scalar(
        select(ContentTranslation.data).where(
            ContentTranslation.locale == locale,
            ContentTranslation.target_type == target_type,
            ContentTranslation.target_key == target_key,
            ContentTranslation.field == "content",
            ContentTranslation.provenance == MACHINE,
        )
    )
    strings = dict((data or {}).get("strings") or {})
    if own and (others := _from_others(data)):
        strings = {key: text for key, text in strings.items() if string_id(key) not in others}
    return strings


def years_marker(hashes: list[str | None]) -> str:
    """What a unit's translation is stamped with: its English in every Handbook year.

    One year: that year's content hash, as before. Several: a digest of all of
    them, newest first. Stamping only the newest year meant a code already done
    for 2026 and 2027 was skipped when the 2025 Handbook was loaded, and every
    sentence 2025 worded differently stayed English. A string-map row is never
    flagged stale on read (only a whole-field translation is), so a digest here
    changes nothing a reader sees.
    """
    present = [h or "" for h in hashes]
    if len(present) == 1:
        return present[0]
    return hashlib.sha256("|".join(present).encode()).hexdigest()


def _stored_meta(
    db, locale: str, target_type: str, target_key: str
) -> tuple[str | None, str | None, str] | None:
    return db.execute(
        select(
            ContentTranslation.source_hash,
            ContentTranslation.note,
            ContentTranslation.translator,
        ).where(
            ContentTranslation.locale == locale,
            ContentTranslation.target_type == target_type,
            ContentTranslation.target_key == target_key,
            ContentTranslation.field == "content",
            ContentTranslation.provenance == MACHINE,
        )
    ).one_or_none()


def _up_to_date(
    db,
    locale: str,
    target_type: str,
    target_key: str,
    source_hash: str,
    scope: str = "",
    *,
    translator: str | None = None,
) -> bool:
    """Whether this target already has a machine translation of this English.

    ``scope`` is part of the answer: a unit translated with ``--fields short``
    is up to date for short and not for ``all``, even though the English behind
    it has not moved.
    """
    stored = _stored_meta(db, locale, target_type, target_key)
    if not stored:
        return False
    if translator is not None and stored[2] != translator:
        return False
    return stored[0] == source_hash and (stored[1] or "") == scope


# --- the passes ------------------------------------------------------------

def _select_codes(all_codes: list[str], units: list[str] | None, limit: int) -> list[str]:
    """Which unit codes a pass should touch.

    ``units`` scopes to specific codes - for the day a Handbook page like
    FIT1008 is republished mid-year and the rest of the catalogue does not
    need re-translating with it. It is checked against what actually exists
    so a typo fails loudly instead of silently translating nothing. ``limit``
    only makes sense against the full catalogue, so it is ignored once
    ``units`` has already scoped the list down to what was asked for.
    """
    if not units:
        return all_codes[:limit] if limit else all_codes
    existing = set(all_codes)
    wanted = [code.strip().upper() for code in units if code.strip()]
    missing = [code for code in wanted if code not in existing]
    if missing:
        raise ValueError(f"unit code(s) not found: {', '.join(missing)}")
    return wanted


def translate_units(
    translator: Translator, *, long_prose: bool, limit: int, refresh: bool,
    upgrade: bool = False,
    units: list[str] | None = None,
) -> dict:
    locale = translator.locale
    summary = {"translated": 0, "skipped": 0, "retried": 0, "strings": 0}
    started = time.monotonic()
    # Unit prose is Handbook prose, not guide prose: see HANDBOOK_TERMS.
    translator.use_scope(HANDBOOK)

    with SessionLocal() as db:
        # One code exists once per Handbook year. Translations are stored by code,
        # so every year's English has to be translated into the same row: a
        # sentence Monash rewrote for 2027 would otherwise stay English. The newest
        # year is the one whose hash the row is stamped with.
        all_codes = list(db.scalars(select(Unit.unit_code).distinct().order_by(Unit.unit_code)))
        codes = _select_codes(all_codes, units, limit)

        for index, code in enumerate(codes, start=1):
            rows = db.scalars(
                select(Unit).where(Unit.unit_code == code)
                .order_by(Unit.academic_year.desc())
                .options(
                    selectinload(Unit.offerings),
                    selectinload(Unit.assessments),
                    selectinload(Unit.activities),
                    selectinload(Unit.learning_outcomes),
                    selectinload(Unit.requisite_groups).selectinload(UnitRequisiteGroup.items),
                    selectinload(Unit.requisite_groups)
                    .selectinload(UnitRequisiteGroup.children)
                    .selectinload(UnitRequisiteGroup.items),
                    selectinload(Unit.requisite_groups)
                    .selectinload(UnitRequisiteGroup.children)
                    .selectinload(UnitRequisiteGroup.children),
                )
            ).all()
            if not rows:
                continue
            marker = years_marker([row.content_hash for row in rows])
            scope = SCOPES[0] if long_prose else "fields=short"
            meta = _stored_meta(db, locale, UNIT, code)
            if _keep(meta):
                summary["skipped"] += 1
                continue
            same_engine = meta is not None and meta[2] == TRANSLATOR_NAME
            wanted = [text for row in rows for text in unit_strings(row, long_prose=long_prose)]
            if not refresh and _up_to_date(
                db, locale, UNIT, code, marker, scope,
                translator=TRANSLATOR_NAME if upgrade else None,
            ):
                wanted = _to_retry(db, locale, UNIT, code, wanted)
                if not wanted:
                    summary["skipped"] += 1
                    continue
                summary["retried"] += 1

            if not refresh and (not upgrade or same_engine):
                translator.prime(_stored_strings(db, locale, UNIT, code, own=upgrade))
            strings = translator.many(wanted)
            store(db, locale=locale, target_type=UNIT, target_key=code,
                  strings=strings, source_hash=marker, scope=scope, attempted=wanted,
                  rejections=translator.rejections)
            db.commit()
            summary["translated"] += 1
            summary["strings"] += len(strings)

            if index % PROGRESS_EVERY == 0 or index == len(codes):
                _progress(index, len(codes), started, summary, translator)
    translator.use_scope(GENERAL)
    return summary


def translate_official(
    translator: Translator, *, refresh: bool, upgrade: bool = False, limit: int = 0,
    pages: list[str] | None = None,
) -> dict:
    locale = translator.locale
    summary = {"translated": 0, "skipped": 0, "retried": 0, "strings": 0}
    with SessionLocal() as db:
        rows = list(db.scalars(select(OfficialPage).where(OfficialPage.status == "ok")))
        if pages:
            unknown = sorted(set(pages) - {page.slug for page in rows})
            if unknown:
                raise SystemExit(f"no official page with slug: {', '.join(unknown)}")
            rows = [page for page in rows if page.slug in set(pages)]
        # In seed-list order, which puts the pages most students need first: a
        # long pass over a few hundred pages is useful long before it finishes.
        order = {seed.slug: index for index, seed in enumerate(SEEDS)}
        rows.sort(key=lambda page: order.get(page.slug, len(order)))
        if limit > 0:
            rows = rows[:limit]
        for page in rows:
            marker = page.content_hash or ""
            wanted = page_strings(page)
            page_title = (page.title or "").strip()
            meta = _stored_meta(db, locale, OFFICIAL_PAGE, page.slug)
            if _keep(meta):
                summary["skipped"] += 1
                continue
            same_engine = meta is not None and meta[2] == TRANSLATOR_NAME
            if not refresh and marker and _up_to_date(
                db, locale, OFFICIAL_PAGE, page.slug, marker,
                translator=TRANSLATOR_NAME if upgrade else None,
            ):
                # Up to date except for strings it has never seen - a title the
                # seed list renamed - which are translated on their own rather
                # than sending the whole unchanged page to the model again. A
                # title whose campus the model translated itself counts as unseen.
                have = _stored_strings(db, locale, OFFICIAL_PAGE, page.slug)
                title_bad = page_title in have and not _campus_title_ok(
                    page_title, have[page_title], locale)
                retry = _to_retry(db, locale, OFFICIAL_PAGE, page.slug, wanted)
                wanted = [s for s in wanted if s in retry or (s == page_title and title_bad)]
                if not wanted:
                    summary["skipped"] += 1
                    continue
                summary["retried"] += 1
            if not refresh and (not upgrade or same_engine):
                # A page whose hash moved because the extractor did, or because
                # one sentence changed, still has every other sentence stored.
                translator.prime(
                    _stored_strings(db, locale, OFFICIAL_PAGE, page.slug, own=upgrade)
                )
            title = page_title if page_title in wanted else None
            strings = translate_strings(translator, [s for s in wanted if s != title],
                                        page_labels(page))
            if title and (done := translate_title(translator, title, locale)):
                strings[title] = done
            store(db, locale=locale, target_type=OFFICIAL_PAGE, target_key=page.slug,
                  strings=strings, source_hash=marker, attempted=wanted,
                  rejections=translator.rejections)
            db.commit()
            summary["translated"] += 1
            summary["strings"] += len(strings)
            log.info("%s: %d strings", page.slug, len(strings))
    return summary


#: The campus a coverage title ends with, and how each language says it. It is
#: put back by hand, never sent to the model: asked to translate "FAQs for new
#: international students (Monash Malaysia)", it returned
#: 常见问题解答（新国际学生（Monash Malaysia（马来西亚校区））学生）.
CAMPUS_SUFFIX = " (Monash Malaysia)"
CAMPUS_SUFFIX_ZH = {"zh": "（马来西亚校区）"}


def translate_title(translator: Translator, title: str, locale: str) -> str | None:
    """A page title, with any campus suffix kept out of the model's hands."""
    if title.endswith(CAMPUS_SUFFIX) and locale in CAMPUS_SUFFIX_ZH:
        base = title[: -len(CAMPUS_SUFFIX)]
        done = translator.many([base]).get(base)
        return f"{done}{CAMPUS_SUFFIX_ZH[locale]}" if done else None
    return translator.many([title]).get(title)


def _campus_title_ok(title: str, translated: str, locale: str) -> bool:
    if not title.endswith(CAMPUS_SUFFIX) or locale not in CAMPUS_SUFFIX_ZH:
        return True
    suffix = CAMPUS_SUFFIX_ZH[locale]
    return translated.endswith(suffix) and translated.count("Monash Malaysia") == 0 \
        and translated.count(suffix) == 1


def _group_by_code(rows: list, code_attr: str) -> list[tuple[str, list]]:
    """Group active curriculum rows by code, preserving newest-year-first order."""
    grouped: dict[str, list] = {}
    for row in rows:
        grouped.setdefault(getattr(row, code_attr), []).append(row)
    return list(grouped.items())


def translate_curriculum(
    translator: Translator, *, refresh: bool, upgrade: bool = False
) -> dict:
    """Courses and areas of study, in that order.

    This is the one target translated in the structure scope: a few words mean
    something specific in the prose describing how a degree is assembled and
    something else in a unit's overview. "major" is the one that matters -
    an academic major here, and the ordinary adjective almost everywhere else.
    """
    translator.use_scope(STRUCTURE)
    locale = translator.locale
    summary = {"translated": 0, "skipped": 0, "retried": 0, "strings": 0}
    with SessionLocal() as db:
        for model, code_attr, target_type, collect in (
            (Course, "course_code", COURSE, course_strings),
            (AreaOfStudy, "aos_code", AREA_OF_STUDY, aos_strings),
        ):
            owner = (
                CurriculumContainer.course_id
                if model is Course
                else CurriculumContainer.area_of_study_id
            )
            code_col = getattr(model, code_attr)
            all_rows = list(
                db.scalars(
                    select(model)
                    .where(model.is_active)
                    .order_by(code_col, model.academic_year.desc())
                )
            )
            for key, rows in _group_by_code(all_rows, code_attr):
                # Group all Handbook years of a course/AOS into one stamp, matching
                # translate_units. Stamping one year at a time made multi-year codes
                # overwrite each other's source_hash and re-process every night.
                marker = years_marker([row.content_hash for row in rows])
                meta = _stored_meta(db, locale, target_type, key)
                if _keep(meta):
                    summary["skipped"] += 1
                    continue
                same_engine = meta is not None and meta[2] == TRANSLATOR_NAME
                wanted_all: list[str] = []
                for row in rows:
                    containers = list(
                        db.scalars(
                            select(CurriculumContainer)
                            .where(owner == row.id)
                            .order_by(CurriculumContainer.id)
                        )
                    )
                    wanted_all.extend(collect(row, containers))
                wanted = list(dict.fromkeys(wanted_all))
                if not refresh and marker and _up_to_date(
                    db, locale, target_type, key, marker,
                    translator=TRANSLATOR_NAME if upgrade else None,
                ):
                    wanted = _to_retry(db, locale, target_type, key, wanted)
                    if not wanted:
                        summary["skipped"] += 1
                        continue
                    summary["retried"] += 1
                if not refresh and (not upgrade or same_engine):
                    translator.prime(
                        _stored_strings(db, locale, target_type, key, own=upgrade)
                    )
                strings = translator.many(wanted)
                store(db, locale=locale, target_type=target_type, target_key=key,
                      strings=strings, source_hash=marker, attempted=wanted,
                      rejections=translator.rejections)
                db.commit()
                summary["translated"] += 1
                summary["strings"] += len(strings)
                log.info("%s: %d strings", key, len(strings))
    translator.use_scope(GENERAL)
    return summary


def translate_faq(translator: Translator, *, refresh: bool, upgrade: bool = False) -> dict:
    locale = translator.locale
    summary = {"translated": 0, "skipped": 0, "retried": 0, "strings": 0}
    with SessionLocal() as db:
        for entry in db.scalars(select(FaqEntry)):
            meta = _stored_meta(db, locale, FAQ_ENTRY, entry.slug)
            if _keep(meta):
                summary["skipped"] += 1
                continue
            if not refresh and upgrade and meta is not None and meta[2] == TRANSLATOR_NAME:
                translator.prime(_stored_strings(db, locale, FAQ_ENTRY, entry.slug, own=True))
            wanted = [entry.question, *_paragraphs(entry.answer)]
            strings = translator.many(wanted)
            store(db, locale=locale, target_type=FAQ_ENTRY, target_key=entry.slug,
                  strings=strings, source_hash=None, attempted=wanted,
                  rejections=translator.rejections)
            db.commit()
            summary["translated"] += 1
            summary["strings"] += len(strings)
    return summary


def _progress(done: int, total: int, started: float, summary: dict, translator: Translator) -> None:
    elapsed = time.monotonic() - started
    rate = done / elapsed if elapsed else 0
    log.info(
        "%d/%d units (%.0f%%) - %d translated, %d unchanged, %d strings, "
        "%d cached - about %d min left",
        done, total, 100 * done / total, summary["translated"], summary["skipped"],
        summary["strings"], translator.cached, ((total - done) / rate / 60) if rate else 0,
    )


def _run_passes(translator: Translator, args: argparse.Namespace) -> None:
    if args.targets in ("all", "curriculum"):
        log.info(
            "courses: %s",
            translate_curriculum(translator, refresh=args.refresh, upgrade=args.upgrade),
        )
    if args.targets in ("all", "official"):
        log.info(
            "official pages: %s",
            translate_official(
                translator, refresh=args.refresh, upgrade=args.upgrade, limit=args.limit,
                pages=args.pages,
            ),
        )
    if args.targets in ("all", "faq"):
        log.info(
            "faq: %s",
            translate_faq(translator, refresh=args.refresh, upgrade=args.upgrade),
        )
    if args.targets in ("all", "units"):
        log.info(
            "units: %s",
            translate_units(
                translator,
                long_prose=args.fields == "all",
                limit=args.limit,
                refresh=args.refresh,
                upgrade=args.upgrade,
                units=args.units,
            ),
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Machine-translate stored content")
    parser.add_argument("--locale", required=True, choices=list(LOCALES))
    parser.add_argument(
        "--targets", default="all", choices=["all", "units", "official", "faq", "curriculum"]
    )
    parser.add_argument(
        "--fields",
        default="short",
        choices=["short", "all"],
        help="short: titles and enumerable values. all: adds overviews and outcomes",
    )
    parser.add_argument(
        "--engine", default=os.environ.get("TRANSLATE_ENGINE", "").strip() or "argos",
        choices=["argos", "google-cloud", "llm"],
        help="default: TRANSLATE_ENGINE, else argos. argos: offline model. "
             "google-cloud: the paid Cloud Translation API, "
             "key in GOOGLE_TRANSLATE_API_KEY. llm: any OpenAI-compatible chat model "
             "(default Zhipu glm-4.5-flash, free) - see crawler/translate/llm.py",
    )
    parser.add_argument(
        "--workers", type=int, default=1,
        help="strings translated at once (remote engines only; the offline one ignores it)",
    )
    parser.add_argument("--limit", type=int, default=0, help="stop after this many units")
    parser.add_argument(
        "--units", nargs="+", default=None, metavar="CODE",
        help="only these unit codes, e.g. --units FIT1008 FIT1055 "
             "(units target only; a code not in the catalogue is an error)",
    )
    parser.add_argument(
        "--pages", nargs="+", default=None, metavar="SLUG",
        help="only these official pages, e.g. --pages malaysia-academic-entry "
             "(official target only; an unknown slug is an error)",
    )
    parser.add_argument(
        "--refresh", action="store_true", help="re-translate even when the source is unchanged"
    )
    parser.add_argument(
        "--upgrade",
        action="store_true",
        help="resumably re-translate rows whose stored translator differs from the active engine",
    )
    parser.add_argument(
        "--allow-downgrade",
        action="store_true",
        help="let the offline model replace what a chat model wrote",
    )
    parser.add_argument(
        "--max-minutes", type=float, default=0,
        help="stop between targets after this long (llm only); the next run goes on from there",
    )
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args()
    if args.units and args.targets != "units":
        parser.error("--units requires --targets units")

    # Argos and Stanza log every sentence they see at INFO on the root logger,
    # which at five thousand units is the whole log. Root stays quiet and this
    # module talks.
    logging.basicConfig(level=logging.WARNING, format="%(asctime)s %(levelname)s %(message)s")
    log.setLevel(logging.DEBUG if args.verbose else logging.INFO)
    for noisy in ("stanza", "argostranslate", "urllib3"):
        logging.getLogger(noisy).setLevel(logging.ERROR)

    global TRANSLATOR_NAME, ALLOW_DOWNGRADE
    ALLOW_DOWNGRADE = args.allow_downgrade
    translator = Translator(
        args.locale, engine=args.engine, workers=args.workers, minutes=args.max_minutes
    )
    if args.engine == "google-cloud":
        TRANSLATOR_NAME = f"machine:{args.engine}+glossary"
    elif args.engine == "llm":
        TRANSLATOR_NAME = f"machine:llm:{translator._translate.model}+glossary"
    # Again after the model is loaded: importing it registers more loggers, and
    # they arrive with a level of their own already set.
    quieten()
    log.info("translating into %s", args.locale)

    try:
        _run_passes(translator, args)
    except OutOfTime as exc:
        log.info("%s; the next run goes on from here", exc)
        if not translator._translate.pace.was_ready:
            raise SystemExit(EXIT_NO_MODEL) from exc
    log.info("distinct strings translated this run: %d", translator.cached)
    turned_down = Counter(
        check for entry in translator.rejections.values() for check in entry["checks"][-1:]
    )
    if turned_down:
        log.info("left in English, by check: %s", dict(turned_down.most_common()))


if __name__ == "__main__":
    main()
