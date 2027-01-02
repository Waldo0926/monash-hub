"""The zero-AI question router.

A question goes through four deterministic stages:

    unit code?  ->  intent?  ->  Handbook field  ->  official FAQ / page  ->  community

Every answer it produces is a rendering of a stored field with a link back to
the source. Nothing is generated, which is why the answers can be checked - and
why the product works with no LLM budget at all.

**Language.** The sentences this module writes around the data ("The 2026
Handbook lists an examination") are interface text, so each one carries a
``key`` and ``params`` the frontend looks up in ``frontend/i18n``; the English
``text`` stays alongside as the fallback for any client that does not. The data
itself - Handbook values, official page text - is never rewritten here; a
curated FAQ is answered in the reader's language only where a person or a
labelled machine translation of it is stored.
"""
from __future__ import annotations

import re
from typing import Any

from sqlalchemy import exists, func, select
from sqlalchemy.orm import Session, selectinload

from app.knowledge import key_dates, teach_out, translations
from app.knowledge.faq_seed import MALAYSIA_PAGES
from app.models.handbook import Unit
from app.models.knowledge import OfficialPage
from app.models.translation import FAQ_ENTRY
from app.search import date_intent, service
from app.search.keywords import (
    UNIT_CODE_RE,
    classify_intent,
    extract_unit_codes,
    is_subjective,
)
from app.search.normalise import fold

# Students name campuses in either language, and a Chinese question about the
# Malaysia offering has to reach the same answer as the English one.
CAMPUS_ALIASES: dict[str, tuple[str, ...]] = {
    "Malaysia": ("malaysia", "马来西亚", "马校", "大马"),
    "Clayton": ("clayton", "克莱顿"),
    "Caulfield": ("caulfield", "考菲尔德"),
    "Peninsula": ("peninsula",),
    "Parkville": ("parkville",),
    "Suzhou": ("suzhou", "苏州"),
}

MOODLE_CAVEAT = (
    "Teaching-period detail can still change - confirm against Moodle or the unit "
    "teaching team before you rely on it."
)
OFFICIAL_CAVEAT = "Always confirm deadlines and eligibility on the official Monash page."


def _say(key: str, text: str, **params: Any) -> dict[str, Any]:
    """A sentence of ours: the key the interface translates, and the English."""
    return {"key": f"answer.{key}", "params": params, "text": text}


def _verdict(key: str, text: str, **params: Any) -> dict[str, Any]:
    return {"type": "verdict", **_say(key, text, **params)}


def _title(key: str, text: str, **params: Any) -> dict[str, Any]:
    return {"title": text, "title_key": f"answer.{key}", "title_params": params}


def _load_unit(db: Session, code: str, year: int) -> Unit | None:
    return db.scalar(
        select(Unit)
        # A unit the Handbook has withdrawn is not answered for; the code then
        # reaches "not in the Handbook", which is what is true.
        .where(Unit.unit_code == code.upper(), Unit.academic_year == year,
               Unit.is_active.is_(True))
        .options(
            selectinload(Unit.offerings),
            selectinload(Unit.assessments),
            selectinload(Unit.requisite_groups),
            selectinload(Unit.learning_outcomes),
            selectinload(Unit.activities),
        )
    )


def _unit_source(unit: Unit) -> dict[str, Any]:
    return {
        "kind": "handbook",
        "label": f"Monash Handbook {unit.academic_year}",
        "url": unit.source_url,
        "last_checked": unit.last_crawled.isoformat() if unit.last_crawled else None,
    }


def _assessment_answer(unit: Unit) -> dict[str, Any]:
    rows = [
        {
            "number": item.number,
            "name": item.name,
            "type": item.assessment_type,
            "weight": f"{item.weight}%" if item.weight else None,
            "hurdle": item.hurdle,
        }
        for item in unit.assessments
    ]
    total = sum(
        int(item.weight) for item in unit.assessments if item.weight and item.weight.isdigit()
    )

    year = unit.academic_year
    # The year is the unit's, not a constant: this used to say "The 2026
    # Handbook" whatever year had been asked about.
    if unit.has_exam is True:
        verdict = _verdict(
            "assessment.hasExam",
            f"The {year} Handbook lists an examination for this unit.", year=year)
    elif unit.has_exam is False:
        verdict = _verdict(
            "assessment.noExam",
            f"The {year} Handbook does not list a final examination among the assessment "
            "items. That is not the same as a guarantee there is none.", year=year)
    else:
        verdict = _verdict(
            "assessment.unknown",
            f"The {year} Handbook does not publish assessment items for this unit yet.",
            year=year)

    blocks: list[dict[str, Any]] = [verdict]
    if rows:
        blocks.append(
            {
                "type": "table",
                "columns": ["#", "Assessment", "Type", "Weight", "Hurdle"],
                "column_keys": ["answer.col.number", "answer.col.assessment",
                                "answer.col.type", "answer.col.weight", "answer.col.hurdle"],
                "keys": ["number", "name", "type", "weight", "hurdle"],
                # How the frontend translates each cell: a Handbook closed-list
                # value is looked up, anything else is shown as published.
                "terms": {"name": "assessmentName", "type": "assessmentType",
                          "hurdle": "hurdle"},
                "rows": rows,
                "caption": f"{len(rows)} items, {total}% total" if total else None,
                "caption_key": "answer.assessment.caption" if total else None,
                "caption_params": {"count": len(rows), "total": total} if total else None,
            }
        )
    if unit.assessment_summary:
        blocks.append(
            {"type": "text", "title": "Handbook summary",
             "title_key": "answer.assessment.summary", "text": unit.assessment_summary}
        )

    return {
        "answer_type": "handbook_assessment",
        **_title("assessment.title", f"{unit.unit_code} · Assessment ({year} Handbook)",
                 code=unit.unit_code, year=year),
        "blocks": blocks,
        "caveat": MOODLE_CAVEAT,
        "caveat_key": "answer.caveat.moodle",
    }


def _requisite_answer(unit: Unit) -> dict[str, Any]:
    by_type: dict[str, list[dict[str, Any]]] = {}
    for group in unit.requisite_groups:
        by_type.setdefault(group.requisite_type, []).append(
            {
                "connector": group.connector,
                "description": group.description,
                "items": [
                    {"code": item.item_code, "name": item.item_name, "url": item.item_url}
                    for item in group.items
                ],
            }
        )

    year = unit.academic_year
    if not by_type:
        blocks = [_verdict(
            "requisite.none",
            f"The {year} Handbook lists no prerequisite, corequisite or prohibition "
            "for this unit.", year=year)]
    else:
        blocks = [_verdict(
            "requisite.intro",
            f"Requisites as published in the {year} Handbook. Units inside one group "
            "are joined by the group's connector.", year=year)]
        for req_type, groups in by_type.items():
            blocks.append({"type": "requisite_group", "requisite_type": req_type, "groups": groups})

    return {
        "answer_type": "handbook_requisite",
        **_title("requisite.title", f"{unit.unit_code} · Requisites ({year} Handbook)",
                 code=unit.unit_code, year=year),
        "blocks": blocks,
        "caveat": None,
    }


def _offering_answer(unit: Unit, query: str) -> dict[str, Any]:
    offerings = [
        {
            "campus": o.campus,
            "teaching_period": o.teaching_period,
            "attendance_mode": o.attendance_mode,
            "offering_code": o.display_name or o.offering_code,
        }
        for o in unit.offerings
        if o.offered
    ]
    lowered = (query or "").lower()
    focus = next(
        (campus for campus, aliases in CAMPUS_ALIASES.items()
         if any(alias in lowered for alias in aliases)),
        None,
    )
    code, year = unit.unit_code, unit.academic_year
    if focus:
        # "Malaysia" asks about every offering on that campus; the Handbook
        # also lists "Malaysia (Other)" and the like, which are the same place.
        matching = [
            o for o in offerings
            if (o["campus"] or "").lower() == focus.lower()
            or (o["campus"] or "").lower().startswith(f"{focus.lower()} (")
        ]
        if matching:
            n = len(matching)
            verdict = _verdict(
                "offering.yesOne" if n == 1 else "offering.yes",
                f"Yes - {code} has {n} published {focus} offering{'s' if n != 1 else ''} "
                f"in {year}.", code=code, count=n, campus=focus, year=year)
            verdict["terms"] = {"campus": "campus"}
        else:
            verdict = _verdict(
                "offering.noneAt",
                f"The {year} Handbook publishes no {focus} offering for {code}.",
                code=code, campus=focus, year=year)
            verdict["terms"] = {"campus": "campus"}
    elif offerings:
        n = len(offerings)
        verdict = _verdict(
            "offering.countOne" if n == 1 else "offering.count",
            f"{code} has {n} published offering{'s' if n != 1 else ''} in {year}.",
            code=code, count=n, year=year)
    else:
        verdict = _verdict(
            "offering.none", f"The {year} Handbook publishes no offerings for {code}.",
            code=code, year=year)

    blocks: list[dict[str, Any]] = [verdict]
    if offerings:
        blocks.append(
            {
                "type": "table",
                "columns": ["Campus", "Teaching period", "Mode", "Offering"],
                "column_keys": ["answer.col.campus", "answer.col.period",
                                "answer.col.mode", "answer.col.offering"],
                "keys": ["campus", "teaching_period", "attendance_mode", "offering_code"],
                "terms": {"campus": "campus", "teaching_period": "period",
                          "attendance_mode": "mode"},
                "rows": offerings,
                "caption": None,
            }
        )
    return {
        "answer_type": "handbook_offering",
        **_title("offering.title", f"{code} · Offerings ({year} Handbook)",
                 code=code, year=year),
        "blocks": blocks,
        "caveat": MOODLE_CAVEAT,
        "caveat_key": "answer.caveat.moodle",
    }


def _workload_answer(unit: Unit) -> dict[str, Any]:
    blocks: list[dict[str, Any]] = []
    if unit.workload_requirements:
        blocks.append(
            {
                "type": "text",
                "title": "Workload requirements",
                "title_key": "answer.workload.requirements",
                "text": unit.workload_requirements,
            }
        )
    if unit.activities:
        blocks.append(
            {
                "type": "table",
                "columns": ["Activity", "Duration"],
                "column_keys": ["answer.col.activity", "answer.col.duration"],
                "keys": ["activity_type", "name"],
                "terms": {"activity_type": "activityType"},
                "rows": [
                    {"activity_type": a.activity_type, "name": a.name} for a in unit.activities
                ],
                "caption": None,
            }
        )
    if not blocks:
        blocks.append(_verdict(
            "workload.none", "The Handbook publishes no workload detail for this unit."))
    return {
        "answer_type": "handbook_workload",
        **_title("workload.title",
                 f"{unit.unit_code} · Workload ({unit.academic_year} Handbook)",
                 code=unit.unit_code, year=unit.academic_year),
        "blocks": blocks,
        "caveat": None,
    }


def _outcomes_answer(unit: Unit) -> dict[str, Any]:
    items = [
        {"code": o.code, "text": o.description}
        for o in unit.learning_outcomes
        if o.description
    ]
    blocks = (
        [{"type": "list", "title": "Unit learning outcomes",
          "title_key": "answer.outcomes.list", "items": items}]
        if items
        else [_verdict("outcomes.none", "The Handbook publishes no learning outcomes yet.")]
    )
    return {
        "answer_type": "handbook_outcomes",
        **_title("outcomes.title",
                 f"{unit.unit_code} · Learning outcomes ({unit.academic_year} Handbook)",
                 code=unit.unit_code, year=unit.academic_year),
        "blocks": blocks,
        "caveat": None,
    }


def _contacts_answer(unit: Unit, query: str) -> dict[str, Any]:
    groups = unit.contacts or []
    year = unit.academic_year
    code = unit.unit_code
    lowered = (query or "").lower()
    focus = next(
        (
            campus
            for campus, aliases in CAMPUS_ALIASES.items()
            if any(alias in lowered for alias in aliases)
        ),
        None,
    )

    rows: list[dict[str, Any]] = []
    for group in groups:
        role = group.get("role") or "Contact"
        for contact in group.get("contacts") or []:
            details_parts = [
                part
                for part in (
                    contact.get("email"),
                    contact.get("phone"),
                    contact.get("url"),
                )
                if part
            ]
            offering_text: str | None
            if contact.get("applies_to_all_offerings"):
                offering_text = "All offerings"
            else:
                offering_text = ", ".join(
                    contact.get("offering_labels")
                    or contact.get("offerings")
                    or ([contact["role_detail"]] if contact.get("role_detail") else [])
                ) or None
            haystack = " ".join(
                filter(
                    None,
                    (
                        contact.get("role_detail"),
                        *(contact.get("offerings") or []),
                        *(contact.get("offering_labels") or []),
                    ),
                )
            ).lower()
            matches_focus = bool(focus and focus.lower() in haystack)
            name_val = contact.get("name") or contact.get("role_detail")
            if contact.get("name") and contact.get("role_detail"):
                name_val = f"{contact['name']} {contact['role_detail']}"
            rows.append(
                {
                    "_match": matches_focus,
                    "role": role,
                    "name": name_val,
                    "contact": " · ".join(details_parts) if details_parts else None,
                    "offerings": offering_text,
                }
            )

    if focus and any(r["_match"] for r in rows):
        rows.sort(key=lambda r: not r["_match"])
    clean_rows = [{k: v for k, v in r.items() if k != "_match"} for r in rows]

    blocks: list[dict[str, Any]] = []
    if clean_rows:
        blocks.append(
            _verdict(
                "contacts.foundOne" if len(clean_rows) == 1 else "contacts.found",
                (
                    f"The {year} Handbook lists 1 contact for {code}."
                    if len(clean_rows) == 1
                    else f"The {year} Handbook lists {len(clean_rows)} contacts for {code}."
                ),
                code=code,
                count=len(clean_rows),
                year=year,
            )
        )
        blocks.append(
            {
                "type": "table",
                "columns": ["Role", "Name", "Contact", "Offerings"],
                "column_keys": [
                    "answer.col.role",
                    "answer.col.name",
                    "answer.col.contact",
                    "answer.col.offerings",
                ],
                "keys": ["role", "name", "contact", "offerings"],
                "terms": {"role": "contactRole"},
                "rows": clean_rows,
                "caption": None,
            }
        )
    else:
        blocks.append(
            _verdict(
                "contacts.none",
                f"The {year} Handbook lists no Chief Examiner or Unit Coordinator for {code}.",
                code=code,
                year=year,
            )
        )

    if unit.contact_information:
        blocks.append(
            {
                "type": "text",
                "title": "Contact notes",
                "title_key": "answer.contacts.notes",
                "text": unit.contact_information,
            }
        )

    return {
        "answer_type": "handbook_contacts",
        **_title(
            "contacts.title",
            f"{code} · Contacts ({year} Handbook)",
            code=code,
            year=year,
        ),
        "blocks": blocks,
        "caveat": MOODLE_CAVEAT,
        "caveat_key": "answer.caveat.moodle",
    }


HANDBOOK_ANSWERS = {
    "assessment": lambda unit, query: _assessment_answer(unit),
    "requisite": lambda unit, query: _requisite_answer(unit),
    "offering": _offering_answer,
    "workload": lambda unit, query: _workload_answer(unit),
    "outcomes": lambda unit, query: _outcomes_answer(unit),
    "contacts": _contacts_answer,
}


def _unit_title(db: Session, unit, locale: str | None) -> str:
    """The unit's name in the reader's language, if we have one.

    The rest of this module answers in English, which is its own problem. This
    one line is the whole visible answer when somebody types a unit code, so it
    is worth reading in the language the page is in.
    """
    if not locale or locale == "en":
        return unit.title
    from app.knowledge import translations
    from app.models.translation import UNIT

    tr = translations.load(db, locale, UNIT, unit.unit_code, source_hash=unit.content_hash)
    return tr.field("title", unit.title) or unit.title


def _teach_out_sources(notice: dict | None) -> list[dict[str, Any]]:
    """Every campus's teach-out page, whether or not it lists the unit: the
    campuses change units on different dates, and each page lists every unit
    that is changing, not just the one asked about."""
    notice = notice or {}
    pages = notice.get("pages") or notice.get("sources", {})
    return [
        {"kind": "official", "label": source["title"], "url": source["url"],
         "last_checked": source["last_checked"]}
        for source in pages.values()
    ]


def _known_prefix(db: Session, code: str, year: int) -> bool:
    """Whether ``code`` looks like a real unit code rather than "year 2026".

    The code pattern is three or four letters and four digits, which "wam 2025"
    and "year 2026" also are. A prefix the Handbook actually uses is the
    difference.
    """
    prefix = UNIT_CODE_RE.match(code)
    if not prefix:
        return False
    return bool(db.scalar(select(exists().where(
        Unit.subject_prefix == prefix.group(1).upper(), Unit.academic_year == year,
    ))))


# Answers written for both campuses read "Australia: ... Malaysia: ...". Most
# readers here study at Monash Malaysia, and on a phone the Malaysia half was
# below the fold, under a paragraph about CoE and student visas that does not
# apply to them. Malaysia goes first, each campus in its own paragraph.
_BOTH_CAMPUSES = re.compile(
    r"^(.*?)(Australia:|澳大利亚：)\s*(.+?)\s*(Malaysia:|马来西亚：)\s*(.+)$", re.S)


def malaysia_first(text: str) -> list[str]:
    """The paragraphs of a FAQ answer, the Malaysia one ahead of the Australia one.

    A sentence before the two ("Only with approval, and the rules depend on the
    campus.") stays first.
    """
    found = _BOTH_CAMPUSES.match(text.strip())
    if not found:
        return [text]
    lead, au_label, au, my_label, my = found.groups()
    gap = " " if au_label.endswith(":") else ""
    parts = [lead.strip(), f"{my_label}{gap}{my}", f"{au_label}{gap}{au}"]
    return [part for part in parts if part]


def _faq_answer(db: Session, entry, locale: str | None) -> dict[str, Any]:
    """A curated FAQ as the answer, in the reader's language where one is stored."""
    tr = translations.load(db, locale, FAQ_ENTRY, entry.slug, global_key=None)
    page = entry.official_page
    slugs = MALAYSIA_PAGES.get(entry.slug, ())
    found = {p.slug: p for p in db.scalars(
        select(OfficialPage).where(OfficialPage.slug.in_(slugs)))} if slugs else {}
    sources = [{
        "kind": "official",
        "label": page.title if page else "Monash University",
        "url": entry.official_url or (page.canonical_url if page else None),
        "last_checked": page.last_checked.isoformat() if page and page.last_checked else None,
    }]
    sources += [
        {
            "kind": "official",
            "label": other.title,
            "url": other.canonical_url,
            "last_checked": other.last_checked.isoformat() if other.last_checked else None,
        }
        for other in (found[slug] for slug in slugs if slug in found)
    ]
    return {
        "answer_type": "official_faq",
        "faq_slug": entry.slug,
        # The official page the answer comes from. Its guide page shows this FAQ
        # with the full page, so a client outside the site can link the reader there.
        "page_slug": page.slug if page else None,
        "title": tr.field("question", entry.question) or entry.question,
        "blocks": [{"type": "text", "title": None, "text": part}
                   for part in malaysia_first(tr.field("answer", entry.answer) or entry.answer)],
        # Marked like every other translated source: unofficial, and whether a
        # person or a machine wrote it.
        "translation": tr.meta(),
        # An answer written for both campuses names each one in its text, so
        # it carries no single-campus label.
        "applies_to": None if entry.slug in MALAYSIA_PAGES
        else (page.applies_to if page else None),
        "caveat": OFFICIAL_CAVEAT,
        "caveat_key": "answer.caveat.official",
        "sources": sources,
    }


def _faq_questions(db: Session, entries, locale: str | None) -> list[str]:
    """FAQ questions as suggestion chips, in the reader's language."""
    if not entries:
        return []
    trs = translations.load_many(
        db, locale, FAQ_ENTRY, [e.slug for e in entries], global_key=None)
    return [trs[e.slug].field("question", e.question) or e.question for e in entries]


def _official_answer(pages, total: int) -> dict[str, Any]:
    return {
        "answer_type": "official_search",
        **_title("official.title", "Official Monash pages matching your question"),
        "blocks": [
            {
                "type": "page_list",
                "items": [
                    {
                        "slug": p.slug,
                        "title": p.title,
                        "summary": p.summary,
                        "url": p.canonical_url,
                        "category": p.category,
                        "applies_to": p.applies_to,
                        "last_checked": p.last_checked.isoformat()
                        if p.last_checked
                        else None,
                    }
                    for p in pages
                ],
            }
        ],
        "caveat": None,
    }


def _localise_pages(db: Session, payload: dict[str, Any], locale: str | None) -> None:
    """Page titles and summaries in the page list, where a translation is stored."""
    from app.models.translation import OFFICIAL_PAGE

    for block in payload.get("blocks", []):
        if block.get("type") != "page_list":
            continue
        slugs = [item["slug"] for item in block["items"]]
        trs = translations.load_many(db, locale, OFFICIAL_PAGE, slugs, global_key=None)
        for item in block["items"]:
            tr = trs[item["slug"]]
            item["title"] = tr.field("title", item["title"]) or item["title"]
            item["summary"] = tr.string(item["summary"]) if item["summary"] else None
            item["translation"] = tr.meta()


def _context_code(context_unit: str | None) -> str | None:
    """The unit page's code, if it is shaped like one.

    It arrives from the client, so it goes through the same pattern as a code
    typed into the question. Anything else is dropped instead of reaching the
    database.
    """
    found = extract_unit_codes(context_unit or "")
    return found[0] if len(found) == 1 else None


def answer(
    db: Session,
    query: str,
    *,
    year: int,
    locale: str | None = None,
    context_unit: str | None = None,
    campus: str | None = None,
) -> dict[str, Any]:
    """Route one question. Always returns a payload - never raises on a miss.

    ``context_unit`` is the unit page the question was asked on. Students on
    that page write "this unit" or leave the unit out ("is there an exam?"),
    and before this the router saw no code at all, so the question fell through
    to the official pages search. A code typed in the question still wins over
    the page it was typed on.

    ``campus`` is where the reader studies, when the caller knows it. It only
    narrows and orders the official pages; see ``service.search_official``.
    """
    typed = (query or "").strip()
    # Full-width and Traditional folded to what the index holds; see
    # app/search/normalise.py. The reader still sees what they typed.
    query = fold(typed)
    codes = extract_unit_codes(query)
    intent, matched = classify_intent(query)
    subjective = is_subjective(query)
    from_page = None if codes else _context_code(context_unit)
    unit_code = codes[0] if codes else from_page

    base: dict[str, Any] = {
        "query": typed,
        "intent": intent,
        "matched_keywords": matched,
        "unit_code": unit_code,
        "sources": [],
        "related_community": [],
        "suggestions": [],
        "fallback": None,
    }

    unit = _load_unit(db, unit_code, year) if unit_code else None

    # A subjective question about a real unit gets the published workload plus
    # community threads - never a fabricated difficulty rating.
    if unit is not None and subjective:
        posts, _ = service.search_community(db, query, unit_code=unit.unit_code, limit=5)
        payload = _workload_answer(unit)
        payload["answer_type"] = "subjective"
        payload.update(_title(
            "subjective.title", f"{unit.unit_code} · What the Handbook publishes",
            code=unit.unit_code))
        payload["blocks"].insert(0, _verdict(
            "subjective.verdict",
            "This is a matter of opinion, so there is no official answer. "
            "Here is the published workload, and what students have said."))
        base.update(payload)
        base["sources"] = [_unit_source(unit)]
        base["related_community"] = [_post_brief(p) for p in posts]
        base["suggestions"] = _unit_suggestions(unit.unit_code, locale)
        return base

    if unit is not None and intent in HANDBOOK_ANSWERS:
        base.update(HANDBOOK_ANSWERS[intent](unit, query))
        base["sources"] = [_unit_source(unit)]
        posts, _ = service.search_community(db, query, unit_code=unit.unit_code, limit=3)
        base["related_community"] = [_post_brief(p) for p in posts]
        base["suggestions"] = _unit_suggestions(unit.unit_code, locale)
        return base

    # The unit code is the router's business; it must not count against a FAQ
    # as something the FAQ fails to cover. "FIT2004 怎么退课" is a question
    # about withdrawing, asked by someone who named the unit.
    ignore = {c.lower() for c in codes}
    for code in codes:
        found = UNIT_CODE_RE.match(code)
        if found:
            ignore.update({found.group(1).lower(), found.group(2)})
    faqs = service.match_faqs(db, query, ignore=ignore)
    confident = [entry for entry, found in faqs if found.confident]
    related = [entry for entry, found in faqs if not found.confident]

    if unit is not None and confident:
        top = confident[0]
        base.update(_faq_answer(db, top, locale))
        base["blocks"].append(
            {"type": "link", "to": f"/units/{unit.unit_code}", "label": unit.unit_code})
        base["suggestions"] = _faq_questions(db, [*confident[1:], *related][:3], locale)
        return base

    # The overview is for a reader who typed a code. A reader already on the
    # unit page who asks "how do I withdraw?" wants the withdrawal pages, not a
    # link back to the page they are reading, so a unit taken from the page
    # carries on to the official search below.
    if unit is not None and not from_page:
        # We know the unit but not what was being asked about it.
        #
        # This used to answer with the whole overview. On a phone that is the
        # entire first screen, so a reader searching a unit code met a wall of
        # prose and never scrolled to the unit itself. A code is a request for
        # the unit, not for an essay about it: the facts fit in four rows, and
        # the link is the thing they came for.
        base.update(
            {
                "answer_type": "handbook_overview",
                "title": f"{unit.unit_code} · {_unit_title(db, unit, locale)}",
                # Just the way in. A table of facts was the first thing tried
                # and it filled a phone screen too, which put the link back
                # below the fold - and this whole path exists because the
                # reader typed a code, which is a request for the unit.
                "blocks": [
                    {
                        "type": "link",
                        "to": f"/units/{unit.unit_code}",
                        "label": unit.unit_code,
                    }
                ],
                "caveat": None,
            }
        )
        base["sources"] = [_unit_source(unit)]
        # A unit still running that its faculty is closing or replacing
        # (FIT1043: final offering S1 2027 at Monash Malaysia): the notice goes
        # above the link, since it is the thing a student planning next year
        # needs to see.
        notice = teach_out.lookup(db, [unit.unit_code], locale=locale).get(unit.unit_code)
        if notice:
            base["blocks"].insert(0, {"type": "teach_out", **notice})
            base["sources"] += _teach_out_sources(notice)
        base["suggestions"] = _unit_suggestions(unit.unit_code, locale)
        return base

    # A real-looking code the Handbook does not have this year. Saying so beats
    # answering a question about ABC1234 with pages about something else.
    # A unit an earlier Handbook had has usually been closed or renumbered:
    # the faculty's teach-out notice, word for word, says what replaces it
    # (FIT1008 became FIT2115 in 2027 - searched for on 2026-10-25).
    if codes and _known_prefix(db, codes[0], year):
        code = codes[0].upper()
        last = db.scalar(select(func.max(Unit.academic_year)).where(
            Unit.unit_code == code, Unit.academic_year < year))
        notice = teach_out.lookup(db, [code], locale=locale).get(code)
        if last is not None:
            blocks = [_verdict(
                "unitClosed.verdict" if notice else "unitClosed.noNotice",
                f"{code} is in the {last} Handbook but not in the {year} one. "
                + ("Its faculty's notice below says what replaces it."
                   if notice else
                   "Monash may have closed it or changed its code: check with your faculty."),
                code=code, year=year, last=last)]
            if notice:
                blocks.append({"type": "teach_out", **notice})
            blocks.append({"type": "link", "to": f"/units/{code}", "label": code})
            base.update(
                {
                    "answer_type": "unit_closed",
                    **_title("unitClosed.title", f"{code} is not offered in {year}",
                             code=code, year=year),
                    "blocks": blocks,
                    "caveat": None,
                }
            )
            base["sources"] = _teach_out_sources(notice)
            return base
        base.update(
            {
                "answer_type": "unit_not_found",
                **_title("unitNotFound.title", f"{codes[0]} is not in the {year} Handbook",
                         code=codes[0], year=year),
                "blocks": [_verdict(
                    "unitNotFound.verdict",
                    f"There is no unit {codes[0]} in the {year} Handbook. Check the code, "
                    "or search by the unit's name.", code=codes[0], year=year)],
                "caveat": None,
            }
        )
        base["fallback"] = {"ask_community": True}
        return base

    # No unit code: answer calendar questions directly from the indexed key
    # dates when matching rows exist; otherwise fall through unchanged.
    date_query = date_intent.detect_date_query(query, default_campus=campus)
    if date_query is not None:
        collected = key_dates.collect(db, date_query.campus, limit=180)
        date_payload = date_intent.build_key_dates_answer(
            collected, date_query, locale=locale, official_caveat=OFFICIAL_CAVEAT
        )
        if date_payload is not None:
            base.update(date_payload)
            return base

    # No unit code: the curated FAQ, when one genuinely covers the question.
    if confident:
        top = confident[0]
        base.update(_faq_answer(db, top, locale))
        base["suggestions"] = _faq_questions(db, [*confident[1:], *related][:3], locale)
        return base

    # Otherwise the official pages that are *about* the question - not every
    # page that mentions one of its words somewhere in the body. A FAQ that was
    # triggered but does not cover the question is offered, honestly, as a
    # related question rather than drawn as the answer.
    pages, total = service.search_official(
        db, query, limit=5, strong_only=True, campus=campus)
    if pages:
        base.update(_official_answer(pages, total))
        _localise_pages(db, base, locale)
        base["suggestions"] = _faq_questions(db, related[:3], locale)
        base["fallback"] = {"total_official": total, "ask_community": True}
        return base

    # No page answers it, but the words may be a subject: 数据结构, "machine
    # learning", 会计. The search page lists units and degrees for those; this
    # endpoint used to say "nothing answers this" to a student who had typed
    # the name of a unit instead of its code.
    matches = _handbook_matches(db, query, year, locale)
    if matches:
        base.update(
            {
                "answer_type": "name_matches",
                **_title("matches.title", "Units and courses that match"),
                "blocks": [
                    _verdict(
                        "matches.verdict",
                        "No official page answers this directly. "
                        "These Handbook entries match your words."),
                    {"type": "match_list", "items": matches},
                ],
                "caveat": None,
            }
        )
        base["suggestions"] = _faq_questions(db, related[:3], locale)
        base["fallback"] = {"ask_community": True}
        return base

    posts, _ = service.search_community(db, query, limit=5)
    base.update(
        {
            "answer_type": "community_fallback",
            **_title("fallback.title", "No official answer indexed for this yet"),
            "blocks": [_verdict(
                "fallback.verdict",
                "Nothing in the Handbook or the indexed official pages answers this. "
                "Try different keywords, or ask the community.")],
            "caveat": None,
        }
    )
    base["related_community"] = [_post_brief(p) for p in posts]
    base["suggestions"] = _faq_questions(db, related[:3], locale)
    base["fallback"] = {"ask_community": True}
    return base


MATCH_UNITS = 5
MATCH_COURSES = 3


def _handbook_matches(
    db: Session, query: str, year: int, locale: str | None
) -> list[dict[str, Any]]:
    """Degrees and units whose title or overview is about ``query``, as links.

    Titles are in the reader's language when a translation is stored, and stay
    in English otherwise. Nothing here is a claim about the unit: each item is
    a way in to its Handbook page.
    """
    from app.knowledge import translations
    from app.models.translation import COURSE

    items: list[dict[str, Any]] = []
    courses, _ = service.search_courses(db, query, year=year, limit=MATCH_COURSES)
    for course in courses:
        title = course.title
        if locale and locale != "en":
            tr = translations.load(
                db, locale, COURSE, course.course_code, source_hash=course.content_hash)
            title = tr.field("title", course.title) or course.title
        items.append({"kind": "course", "code": course.course_code, "title": title,
                      "to": f"/courses/{course.course_code}"})
    units, _ = service.search_units(db, query, year=year, limit=MATCH_UNITS)
    for unit in units:
        items.append({"kind": "unit", "code": unit.unit_code,
                      "title": _unit_title(db, unit, locale), "to": f"/units/{unit.unit_code}"})
    return items


def _post_brief(post) -> dict[str, Any]:
    return {
        "id": post.id,
        "title": post.title,
        "answer_count": post.answer_count,
        "is_solved": post.is_solved,
        "unit_code": post.unit_code,
        "updated_at": post.updated_at.isoformat() if post.updated_at else None,
    }


def _unit_suggestions(code: str, locale: str | None = None) -> list[str]:
    """Follow-up questions, phrased so this router can answer them.

    They are questions the reader clicks and we then have to route, so each
    one uses a word ``INTENT_KEYWORDS`` knows in that language - the tests ask
    every one of them back.
    """
    if locale == "zh":
        return [
            f"{code} 有期末考试吗？",
            f"{code} 的先修课是什么？",
            f"{code} 在马来西亚开课吗？",
            f"{code} 的工作量是多少？",
        ]
    return [
        f"Does {code} have a final exam?",
        f"What are the prerequisites for {code}?",
        f"Is {code} offered in Malaysia?",
        f"What is the workload for {code}?",
    ]
