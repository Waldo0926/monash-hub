"""Seed pages that are due on one host, for a harvest read on another machine.

    python -m crawler.official.due www.monash.edu.my
    deployment/crawl.sh official-due www.monash.edu.my

Prints their slugs on one line, comma separated, for
``crawler.official.harvest --slugs``. Nothing is printed when none are due.

With OFFICIAL_FETCH=harvest the server stops reading pages, but which pages
are due is still its decision: the refresh tiers and the last good read live
on its page rows. A harvest of every page each day would ask Monash for about
1,450 pages per site where the tiers ask for a few hundred.

Some hosts also get a cap on how many pages one run asks for. On 2026-12-02
www.monash.edu.my refused the harvest after 85 of 1,466 due pages, and the
rest waited another week. With a cap, the pages a feature depends on and the
dynamic and medium tiers are asked for every run, and the stable pages
(policy text, re-read every 14 days when nothing stops it) take turns,
oldest first. HOST_LIMITS sets the cap; ``--limit 0`` asks for everything.
"""
from __future__ import annotations

import sys
from collections.abc import Iterable, Mapping
from datetime import UTC, datetime
from urllib.parse import urlparse

from crawler.official.seeds import FIRST_SLUGS, SEEDS, Seed
from crawler.sync.refresh import is_due

#: Most pages one run asks a host for. Only the host that has refused runs is
#: capped; www.monash.edu has read its full list without trouble.
HOST_LIMITS = {"www.monash.edu.my": 300}
_TIERS = {"dynamic": 0, "medium": 1, "stable": 2}
_NEVER = datetime.min.replace(tzinfo=UTC)


def due_slugs(seeds: Iterable[Seed], pages: Mapping[str, object], host: str,
              *, now: datetime | None = None, limit: int | None = None) -> list[str]:
    """``pages`` maps a canonical URL to its ``official_pages`` row. A seed with
    no row yet is due: the import registers it before storing it.

    Without a limit the seed list's order is kept. With one, the most useful
    pages come first: FIRST_SLUGS, then by tier, and within a tier pages never
    read and then the longest since their last good read.
    """
    found = []
    for seed in seeds:
        if seed.sign_in or urlparse(seed.url).netloc != host:
            continue
        page = pages.get(seed.url)
        if page is None or is_due(page, now=now):
            found.append((seed, page))
    if not limit or len(found) <= limit:
        return [seed.slug for seed, _ in found]

    def key(item: tuple[Seed, object]) -> tuple[int, int, datetime]:
        seed, page = item
        first = FIRST_SLUGS.index(seed.slug) if seed.slug in FIRST_SLUGS else len(FIRST_SLUGS)
        checked = getattr(page, "last_checked", None) or _NEVER
        tier = getattr(page, "refresh_tier", None) or seed.tier
        return (first, _TIERS.get(tier, 1), checked)

    return [seed.slug for seed, _ in sorted(found, key=key)[:limit]]


def main(host: str, limit: int | None) -> None:
    from app.core.db import SessionLocal
    from app.models.knowledge import OfficialPage
    from sqlalchemy import select

    with SessionLocal() as db:
        pages = {page.canonical_url: page for page in db.scalars(select(OfficialPage))}
        print(",".join(due_slugs(SEEDS, pages, host, limit=limit)))


if __name__ == "__main__":
    args = sys.argv[1:]
    limit: int | None = None
    if len(args) == 3 and args[1] == "--limit" and args[2].isdigit():
        limit = int(args[2]) or None
    elif len(args) == 1:
        limit = HOST_LIMITS.get(args[0])
    else:
        raise SystemExit("usage: python -m crawler.official.due HOST [--limit N]")
    main(args[0], limit)
