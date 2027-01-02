"""Unified search: one query, results grouped by how much they can be trusted."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.deps import requested_locale
from app.api.serializers import course_brief, faq_brief, official_brief, post_brief, unit_brief
from app.core.config import get_settings
from app.core.db import get_db
from app.knowledge import translations
from app.models.translation import COURSE, FAQ_ENTRY, OFFICIAL_PAGE, UNIT
from app.search import popular, service

router = APIRouter(tags=["search"])


@router.get("/search")
def unified_search(
    request: Request,
    q: str = Query(
        "", max_length=300, description="Free text: unit code, policy keyword or question"
    ),
    year: int | None = None,
    limit: int = Query(8, ge=1, le=50),
    locale: str | None = Depends(requested_locale),
    db: Session = Depends(get_db),
) -> dict:
    resolved_year = year or get_settings().current_academic_year

    units, unit_total = service.search_units(db, q, year=resolved_year, limit=limit)
    courses, course_total = service.search_courses(db, q, year=resolved_year, limit=limit)
    # Guides that are about the query first. Only when none are - and the
    # query is more than one word, so a body match means something - do pages
    # that merely mention it get listed: "accounting" otherwise listed five
    # guides because each says "your Monash account".
    pages, page_total = service.search_official(db, q, limit=limit, strong_only=True)
    if not pages and len(q.split()) > 1:
        pages, page_total = service.search_official(db, q, limit=limit)
    readonly = get_settings().cn_readonly_mode
    posts, post_total = ([], 0) if readonly else service.search_community(db, q, limit=limit)
    faqs = service.search_faq(db, q, limit=3)

    # A search that found something is counted, by term and day only; see
    # app/search/popular.py for what is kept and what the home page shows.
    # Automated smoke probes are skipped so deployment checks never enter the list.
    if not popular.is_ignored_user_agent(request.headers.get("user-agent")):
        if unit_total or course_total or page_total or faqs:
            popular.record(db, q)
        elif not readonly and not post_total and q.strip():
            popular.record_zero_result(db, q)

    # Three lookups for the whole page rather than one per result. Community
    # posts are what a student wrote, so they are never translated.
    unit_tr = translations.load_many(
        db, locale, UNIT, [u.unit_code for u in units],
        source_hashes={u.unit_code: u.content_hash for u in units},
    )
    course_tr = translations.load_many(
        db, locale, COURSE, [c.course_code for c in courses],
        source_hashes={c.course_code: c.content_hash for c in courses},
    )
    page_tr = translations.load_many(
        db, locale, OFFICIAL_PAGE, [p.slug for p in pages],
        source_hashes={p.slug: p.content_hash for p in pages},
    )
    faq_tr = translations.load_many(db, locale, FAQ_ENTRY, [f.slug for f in faqs], global_key=None)

    groups = [
        {
            "kind": "handbook",
            "label": "Official Handbook",
            "badge": "official-handbook",
            "total": unit_total,
            "results": [unit_brief(u, unit_tr[u.unit_code]) for u in units],
        },
        {
            "kind": "degrees",
            "label": "Handbook degrees",
            "badge": "official-handbook",
            "total": course_total,
            "results": [course_brief(c, course_tr[c.course_code]) for c in courses],
        },
        {
            "kind": "official",
            "label": "Official Monash guides",
            "badge": "official-source",
            "total": page_total,
            "results": [official_brief(p, page_tr[p.slug]) for p in pages],
        },
        {
            "kind": "faq",
            "label": "Curated answers",
            "badge": "official-source",
            "total": len(faqs),
            "results": [faq_brief(f, faq_tr[f.slug]) for f in faqs],
        },
    ]
    if not readonly:
        groups.append(
            {
                "kind": "community",
                "label": "Community",
                "badge": "community",
                "total": post_total,
                "results": [post_brief(p) for p in posts],
            }
        )
    return {
        "query": q,
        "academic_year": resolved_year,
        "groups": groups,
    }


class MissingSearchFeedback(BaseModel):
    category: str = Field(max_length=24)
    code: str | None = Field(default=None, max_length=16)


@router.post("/search/missing", status_code=202)
def missing_search_feedback(body: MissingSearchFeedback, db: Session = Depends(get_db)) -> dict:
    """Explicitly opted-in category/code aggregate. Never store raw search text."""
    from fastapi import HTTPException

    if get_settings().cn_readonly_mode:
        raise HTTPException(status_code=403, detail="This endpoint is disabled in read-only mode.")
    if body.category not in popular.MISSING_CATEGORIES:
        raise HTTPException(status_code=422, detail="Invalid feedback category")
    popular.record_missing(db, body.category, body.code)
    return {"accepted": True}


@router.get("/search/popular")
def popular_searches(
    limit: int = Query(6, ge=1, le=20),
    db: Session = Depends(get_db),
) -> dict:
    """The terms searched most in the last two weeks, for the home page."""
    return {"days": popular.DAYS, "terms": popular.popular(db, limit)}


@router.get("/official/search")
def official_search(
    q: str = Query("", max_length=300),
    category: str | None = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0, le=100_000),
    locale: str | None = Depends(requested_locale),
    db: Session = Depends(get_db),
) -> dict:
    pages, total = service.search_official(db, q, limit=limit, offset=offset, category=category)
    page_tr = translations.load_many(
        db, locale, OFFICIAL_PAGE, [p.slug for p in pages],
        source_hashes={p.slug: p.content_hash for p in pages},
    )
    return {
        "query": q,
        "total": total,
        "limit": limit,
        "offset": offset,
        "results": [official_brief(p, page_tr[p.slug]) for p in pages],
    }
