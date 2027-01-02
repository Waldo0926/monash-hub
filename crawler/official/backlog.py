"""Read-only per-host due-page backlog report for official Monash pages.

    python -m crawler.official.backlog
    python -m crawler.official.backlog --json
    deployment/crawl.sh official-backlog
    deployment/crawl.sh official-backlog --json

Reuses ``crawler.sync.refresh.is_due`` for due checks and
``crawler.official.due.HOST_LIMITS`` for per-run host caps. Reads the database
only and never fetches or writes anything.
"""
from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from typing import Any
from urllib.parse import urlparse

from crawler.official.due import HOST_LIMITS
from crawler.official.seeds import SEEDS, Seed
from crawler.sync.refresh import is_due


@dataclass(frozen=True)
class HostBacklog:
    host: str
    total_pages: int
    due_pages: int
    stable_due_pages: int
    never_checked_pages: int
    oldest_unchecked_days: float | None
    host_limit: int | None
    runs_to_clear: int


def _to_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


def _estimate_runs(due_pages: int, host_limit: int | None) -> int:
    if due_pages <= 0:
        return 0
    if host_limit is None:
        return 1
    return math.ceil(due_pages / host_limit)


def collect_backlog(
    seeds: Iterable[Seed],
    pages: Mapping[str, Any],
    *,
    now: datetime | None = None,
    host_limits: Mapping[str, int] = HOST_LIMITS,
) -> list[HostBacklog]:
    """Summarise due official pages per host from seed metadata and page rows.

    ``pages`` maps a canonical URL to its ``official_pages`` row (or equivalent
    object in tests). Sign-in seeds are skipped, matching ``due.due_slugs``.
    """
    current = _to_utc(now) if now is not None else datetime.now(UTC)
    grouped: dict[str, list[Seed]] = defaultdict(list)
    for seed in seeds:
        if seed.sign_in:
            continue
        host = urlparse(seed.url).netloc
        if host:
            grouped[host].append(seed)

    rows: list[HostBacklog] = []
    for host, host_seeds in grouped.items():
        due_pages = 0
        stable_due_pages = 0
        never_checked_pages = 0
        oldest_checked: datetime | None = None

        for seed in host_seeds:
            page = pages.get(seed.url)
            due = page is None or is_due(page, now=current)
            tier = getattr(page, "refresh_tier", None) or seed.tier
            if due:
                due_pages += 1
                if tier == "stable":
                    stable_due_pages += 1

            checked = getattr(page, "last_checked", None)
            if checked is None:
                never_checked_pages += 1
            else:
                checked_utc = _to_utc(checked)
                if oldest_checked is None or checked_utc < oldest_checked:
                    oldest_checked = checked_utc

        oldest_days: float | None = None
        if oldest_checked is not None:
            age_seconds = max(0.0, (current - oldest_checked).total_seconds())
            oldest_days = round(age_seconds / 86400, 1)

        raw_limit = host_limits.get(host)
        limit = raw_limit if raw_limit is not None and raw_limit > 0 else None
        rows.append(
            HostBacklog(
                host=host,
                total_pages=len(host_seeds),
                due_pages=due_pages,
                stable_due_pages=stable_due_pages,
                never_checked_pages=never_checked_pages,
                oldest_unchecked_days=oldest_days,
                host_limit=limit,
                runs_to_clear=_estimate_runs(due_pages, limit),
            )
        )

    return sorted(rows, key=lambda row: (-row.due_pages, row.host))


def collect_from_db(
    db: Any,
    *,
    seeds: Iterable[Seed] = SEEDS,
    now: datetime | None = None,
    host_limits: Mapping[str, int] = HOST_LIMITS,
) -> list[HostBacklog]:
    """Load stored ``official_pages`` rows from ``db`` and compute backlog stats."""
    from app.models.knowledge import OfficialPage
    from sqlalchemy import select

    pages = {page.canonical_url: page for page in db.scalars(select(OfficialPage))}
    return collect_backlog(seeds, pages, now=now, host_limits=host_limits)


def format_table(rows: Sequence[HostBacklog]) -> str:
    if not rows:
        return "No official pages to report."

    headers = (
        "Host",
        "Total",
        "Due",
        "Stable due",
        "Never checked",
        "Oldest (days)",
        "Limit/run",
        "Est. runs",
    )
    formatted: list[tuple[str, ...]] = [headers]
    for row in rows:
        oldest = (
            "never"
            if row.oldest_unchecked_days is None
            else f"{row.oldest_unchecked_days:.1f}"
        )
        limit = "unlimited" if row.host_limit is None else str(row.host_limit)
        formatted.append(
            (
                row.host,
                str(row.total_pages),
                str(row.due_pages),
                str(row.stable_due_pages),
                str(row.never_checked_pages),
                oldest,
                limit,
                str(row.runs_to_clear),
            )
        )

    widths = [max(len(line[i]) for line in formatted) for i in range(len(headers))]
    lines: list[str] = []
    for idx, line in enumerate(formatted):
        cells = [
            line[0].ljust(widths[0]),
            *(line[i].rjust(widths[i]) for i in range(1, len(headers))),
        ]
        lines.append("  ".join(cells))
        if idx == 0:
            lines.append("  ".join("-" * width for width in widths))
    return "\n".join(lines)


def format_json(rows: Sequence[HostBacklog], *, now: datetime | None = None) -> str:
    current = _to_utc(now) if now is not None else datetime.now(UTC)
    payload = {
        "generated_at": current.isoformat(),
        "hosts": [asdict(row) for row in rows],
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Report per-host due-page backlog for official Monash pages."
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Print JSON instead of a table.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    now = datetime.now(UTC)

    from app.core.db import SessionLocal

    with SessionLocal() as db:
        rows = collect_from_db(db, now=now)

    if args.as_json:
        print(format_json(rows, now=now))
    else:
        print(format_table(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
