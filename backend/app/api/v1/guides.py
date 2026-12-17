"""Official guide pages and the curated FAQ behind them."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import requested_locale
from app.api.serializers import faq_brief, official_brief, official_detail
from app.core.config import get_settings
from app.core.db import get_db
from app.knowledge import changes, translations
from app.models.knowledge import FaqEntry, OfficialPage
from app.models.translation import FAQ_ENTRY, OFFICIAL_PAGE
from app.search import service

router = APIRouter(tags=["guides"])


@router.get("/guides")
def list_guides(
    q: str = Query("", max_length=300),
    category: str | None = None,
    campus: str | None = Query(None, pattern="^(australia|malaysia)$"),
    slugs: str | None = Query(
        None, max_length=600, description="Comma-separated slugs, returned in that order"
    ),
    # Up to every page at once: the list is a few hundred curated rows, and
    # "show more" grows the limit rather than paging.
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0, le=100_000),
    locale: str | None = Depends(requested_locale),
    db: Session = Depends(get_db),
) -> dict:
    if slugs:
        # A hand-picked list (the home page names the guides for exam season).
        # Exactly these, in the order given; a slug that is not indexed is
        # skipped rather than failing the whole list.
        wanted = list(dict.fromkeys(x.strip() for x in slugs.split(",") if x.strip()))[:20]
        found = {
            p.slug: p
            for p in db.scalars(
                select(OfficialPage).where(
                    OfficialPage.slug.in_(wanted), OfficialPage.status == "ok"
                )
            )
        }
        pages = [found[x] for x in wanted if x in found]
        total = len(pages)
    else:
        pages, total = service.search_official(
            db, q, limit=limit, offset=offset, category=category, campus=campus
        )
    # One query for the whole page of results, not one per row.
    page_translations = translations.load_many(
        db, locale, OFFICIAL_PAGE, [p.slug for p in pages],
        source_hashes={p.slug: p.content_hash for p in pages},
    )
    counted = select(OfficialPage.category, func.count(OfficialPage.id)).where(
        OfficialPage.status == "ok"
    )
    if campus:
        counted = counted.where(OfficialPage.applies_to.in_((campus, "all")))
    categories = db.execute(
        counted
        .group_by(OfficialPage.category)
        .order_by(OfficialPage.category)
    ).all()
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "categories": [{"key": key, "count": count} for key, count in categories],
        "results": [official_brief(p, page_translations[p.slug]) for p in pages],
    }


@router.get("/guides/{slug}")
def get_guide(
    slug: str,
    locale: str | None = Depends(requested_locale),
    db: Session = Depends(get_db),
) -> dict:
    page = db.scalar(select(OfficialPage).where(OfficialPage.slug == slug))
    if page is None or page.status != "ok":
        raise HTTPException(404, "That guide is not indexed yet")

    related_faq = db.scalars(
        select(FaqEntry).where(FaqEntry.official_page_id == page.id).limit(5)
    ).all()
    if not related_faq:
        # No FAQ cites this page, so offer the ones on the same topic: any whose
        # curated vocabulary shares a tag with the page. A page title is not a
        # question, and feeding it to the FAQ matcher as one finds nothing.
        page_tags = {tag.lower() for tag in page.tags or []}
        related_faq = [
            entry
            for entry in db.scalars(select(FaqEntry).order_by(FaqEntry.priority.desc()))
            if page_tags & {word.lower() for word in (*entry.tags, *entry.keywords)}
        ][:3]
    posts = (
        []
        if get_settings().cn_readonly_mode
        else service.search_community(db, page.title, limit=4)[0]
    )

    tr = translations.load(db, locale, OFFICIAL_PAGE, page.slug, source_hash=page.content_hash)
    faq_tr = translations.load_many(
        db, locale, FAQ_ENTRY, [f.slug for f in related_faq], global_key=None)
    return {
        **official_detail(page, tr),
        "related_faq": [faq_brief(f, faq_tr[f.slug]) for f in related_faq],
        "related_community": [
            {"id": p.id, "title": p.title, "answer_count": p.answer_count} for p in posts
        ],
    }


@router.get("/faq")
def list_faq(
    q: str = Query("", max_length=300),
    limit: int = Query(50, ge=1, le=200),
    locale: str | None = Depends(requested_locale),
    db: Session = Depends(get_db),
) -> dict:
    entries = service.search_faq(db, q, limit=limit)
    tr = translations.load_many(db, locale, FAQ_ENTRY, [f.slug for f in entries], global_key=None)
    return {"total": len(entries), "results": [faq_brief(f, tr[f.slug]) for f in entries]}


@router.get("/official-changes")
def official_changes(
    since: datetime = Query(..., description="ISO time; changes after it are listed"),
    cited_only: bool = Query(False, description="Only pages a FAQ answer cites"),
    db: Session = Depends(get_db),
) -> dict:
    """Official pages whose text changed since ``since``, with the sentences that moved.

    For whoever keeps hand-written answers up to date: each page lists the FAQ
    entries that cite it. Official text only, nothing about users.
    """
    if since.tzinfo is None:
        since = since.replace(tzinfo=UTC)
    now = datetime.now(UTC)
    # Older than this is not "what changed lately", and the diff walk is not free.
    since = max(since, now - timedelta(days=30))
    return {
        "since": since.isoformat(),
        "until": now.isoformat(),
        "changes": changes.changes_since(db, since, cited_only=cited_only),
    }
