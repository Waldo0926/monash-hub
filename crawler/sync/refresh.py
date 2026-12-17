"""How often each kind of page is worth re-checking.

Important dates move; a policy explainer does not. Re-reading everything at the
same cadence would either hammer stable pages or let deadlines go stale, so the
tier lives on the page row and this table turns it into an interval.
"""
from __future__ import annotations

from datetime import UTC, datetime, timedelta

from app.knowledge.faq_seed import FAQ_SEEDS
from app.models.knowledge import OfficialPage

from crawler.official.seeds import FIRST_SLUGS

REFRESH_INTERVALS = {
    "dynamic": timedelta(days=7),   # census dates, deadlines, important dates
    "medium": timedelta(days=7),      # admin how-tos, application steps
    "stable": timedelta(days=14),     # long-lived policy and explainer text
}
DEFAULT_INTERVAL = REFRESH_INTERVALS["medium"]

#: Read once a day: 20 hours, not 24, so the six-hourly timer does not skip a
#: day because the last read was 23 h 50 min ago.
DAILY_INTERVAL = timedelta(hours=20)
#: Pages read every day whatever their tier. A curated FAQ answer is built on
#: them, a structured feature (fee table, key dates) is, or students ask about
#: them every week. When Monash changes one, the owner should hear the next day,
#: not a week later (app/knowledge/changes.py feeds the bot's change alert).
#: On 2026-12-17 the graduations page announced free ceremonies and both the
#: FAQ and the bot still said nothing about it. About 40 pages, a dozen of them
#: on www.monash.edu.my, well under that host's 300 page cap.
DAILY_PAGES = frozenset(
    {slug for seed in FAQ_SEEDS for slug in (seed.page_slug, *seed.malaysia_pages)}
    | set(FIRST_SLUGS)
    | {"graduations", "graduations-all-dates"}
)


def is_due(page: OfficialPage, *, now: datetime | None = None) -> bool:
    if page.last_checked is None or page.status != "ok" or page.fetch_error:
        # A failed attempt leaves last_checked at the last good read, so the
        # error is what makes it due again.
        return True
    now = now or datetime.now(UTC)
    interval = REFRESH_INTERVALS.get(page.refresh_tier, DEFAULT_INTERVAL)
    if getattr(page, "slug", None) in DAILY_PAGES:
        interval = min(interval, DAILY_INTERVAL)
    return now - page.last_checked >= interval
