"""Per-host official-page due backlog statistics."""
from __future__ import annotations

import json
import subprocess
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

from app.models.knowledge import OfficialPage, OfficialSource

from crawler.official import backlog as backlog_module
from crawler.official.backlog import (
    HostBacklog,
    collect_backlog,
    collect_from_db,
    format_json,
    format_table,
)
from crawler.official.due import HOST_LIMITS, due_slugs
from crawler.official.seeds import Seed

NOW = datetime(2027, 1, 2, 12, 0, tzinfo=UTC)
REPO_ROOT = Path(__file__).resolve().parents[2]


def _seed(slug: str, host: str = "www.monash.edu.my", **kwargs) -> Seed:
    return Seed(
        slug=slug,
        url=f"https://{host}/{slug}",
        title=slug,
        category="admin",
        tags=(),
        **kwargs,
    )


def _page(slug: str = "page", **kwargs) -> SimpleNamespace:
    defaults = {
        "slug": slug,
        "status": "ok",
        "fetch_error": None,
        "refresh_tier": "stable",
        "last_checked": NOW - timedelta(days=1),
    }
    return SimpleNamespace(**(defaults | kwargs))


# --- unit tests (no database required) --------------------------------------


def test_due_and_not_due_reuse_refresh_rules_and_match_due_slugs():
    seeds = [
        _seed("fresh-stable", tier="stable"),
        _seed("due-stable", tier="stable"),
        _seed("fresh-dynamic", tier="dynamic"),
        _seed("due-dynamic", tier="dynamic"),
        _seed("malaysia-ugfees", tier="stable"),  # in DAILY_PAGES
        _seed("errored-medium", tier="medium"),
        _seed("failed-status-stable", tier="stable"),
        _seed("portal-only", tier="stable", sign_in="Monash portal"),
    ]
    pages = {
        "https://www.monash.edu.my/fresh-stable": _page(
            "fresh-stable", refresh_tier="stable", last_checked=NOW - timedelta(days=10)
        ),
        "https://www.monash.edu.my/due-stable": _page(
            "due-stable", refresh_tier="stable", last_checked=NOW - timedelta(days=15)
        ),
        "https://www.monash.edu.my/fresh-dynamic": _page(
            "fresh-dynamic", refresh_tier="dynamic", last_checked=NOW - timedelta(days=3)
        ),
        "https://www.monash.edu.my/due-dynamic": _page(
            "due-dynamic", refresh_tier="dynamic", last_checked=NOW - timedelta(days=8)
        ),
        "https://www.monash.edu.my/malaysia-ugfees": _page(
            "malaysia-ugfees", refresh_tier="stable", last_checked=NOW - timedelta(hours=21)
        ),
        "https://www.monash.edu.my/errored-medium": _page(
            "errored-medium",
            refresh_tier="medium",
            last_checked=NOW - timedelta(hours=2),
            fetch_error="HTTP 403",
        ),
        "https://www.monash.edu.my/failed-status-stable": _page(
            "failed-status-stable",
            refresh_tier="stable",
            last_checked=NOW - timedelta(hours=4),
            status="failed",
        ),
    }

    rows = collect_backlog(seeds, pages, now=NOW)
    assert len(rows) == 1
    row = rows[0]

    # Exact parity with crawler.official.due.due_slugs (sign_in excluded).
    expected_due = due_slugs(seeds, pages, "www.monash.edu.my", now=NOW)
    assert row == HostBacklog(
        host="www.monash.edu.my",
        total_pages=7,
        due_pages=len(expected_due),
        stable_due_pages=3,  # due-stable, malaysia-ugfees (DAILY_PAGES), failed-status-stable
        never_checked_pages=0,
        oldest_unchecked_days=15.0,
        host_limit=HOST_LIMITS["www.monash.edu.my"],
        runs_to_clear=1,
    )
    assert row.due_pages == 5


def test_never_checked_pages_mixed_and_all_never():
    seeds = [
        # Mixed host: missing DB row, last_checked=None, plus checked pages.
        _seed("not-in-db", host="www.monash.edu.my", tier="stable"),
        _seed("pending-row", host="www.monash.edu.my", tier="medium"),
        _seed("old-checked", host="www.monash.edu.my", tier="stable"),
        _seed("fresh-checked", host="www.monash.edu.my", tier="dynamic"),
        # All-never host: no checked timestamps at all.
        _seed("brand-new-a", host="new.example.edu", tier="stable"),
        _seed("brand-new-b", host="new.example.edu", tier="dynamic"),
    ]
    pages = {
        "https://www.monash.edu.my/pending-row": _page(
            "pending-row", refresh_tier="medium", status="pending", last_checked=None
        ),
        "https://www.monash.edu.my/old-checked": _page(
            "old-checked",
            refresh_tier="stable",
            last_checked=NOW - timedelta(days=20, hours=12),
        ),
        "https://www.monash.edu.my/fresh-checked": _page(
            "fresh-checked", refresh_tier="dynamic", last_checked=NOW - timedelta(days=1)
        ),
        "https://new.example.edu/brand-new-b": _page(
            "brand-new-b", refresh_tier="dynamic", status="pending", last_checked=None
        ),
    }

    rows = {row.host: row for row in collect_backlog(seeds, pages, now=NOW)}
    assert rows["www.monash.edu.my"] == HostBacklog(
        host="www.monash.edu.my",
        total_pages=4,
        due_pages=3,
        stable_due_pages=2,
        never_checked_pages=2,
        oldest_unchecked_days=20.5,
        host_limit=HOST_LIMITS["www.monash.edu.my"],
        runs_to_clear=1,
    )
    assert rows["new.example.edu"] == HostBacklog(
        host="new.example.edu",
        total_pages=2,
        due_pages=2,
        stable_due_pages=1,
        never_checked_pages=2,
        oldest_unchecked_days=None,
        host_limit=None,
        runs_to_clear=1,
    )

    table = format_table(list(rows.values()))
    assert "never" in table
    assert "unlimited" in table
    payload = json.loads(format_json(list(rows.values()), now=NOW))
    by_host = {entry["host"]: entry for entry in payload["hosts"]}
    assert by_host["new.example.edu"]["oldest_unchecked_days"] is None
    assert by_host["new.example.edu"]["host_limit"] is None


def test_multiple_hosts_capped_uncapped_and_exact_run_estimates():
    my_limit = HOST_LIMITS["www.monash.edu.my"]
    seeds: list[Seed] = []
    pages: dict[str, SimpleNamespace] = {}

    # Capped host with (2 * my_limit + 1) due pages -> 3 runs.
    for i in range(my_limit * 2 + 1):
        tier = "stable" if i < my_limit * 2 else "dynamic"
        slug = f"my-{i}"
        seeds.append(_seed(slug, host="www.monash.edu.my", tier=tier))
        age = timedelta(days=47 if i == 0 else 20)
        pages[f"https://www.monash.edu.my/{slug}"] = _page(
            slug, refresh_tier=tier, last_checked=NOW - age
        )

    # Uncapped host with due pages -> host_limit=None, runs_to_clear=1.
    for i in range(5):
        slug = f"au-{i}"
        seeds.append(_seed(slug, host="www.monash.edu", tier="medium"))
        pages[f"https://www.monash.edu/{slug}"] = _page(
            slug, refresh_tier="medium", last_checked=NOW - timedelta(days=10)
        )

    # Uncapped host with zero due pages -> runs_to_clear=0.
    seeds.append(_seed("calc-home", host="fin-feescalc.monash.edu.my", tier="stable"))
    pages["https://fin-feescalc.monash.edu.my/calc-home"] = _page(
        "calc-home", refresh_tier="stable", last_checked=NOW - timedelta(days=2)
    )

    rows = collect_backlog(seeds, pages, now=NOW)
    assert [row.host for row in rows] == [
        "www.monash.edu.my",
        "www.monash.edu",
        "fin-feescalc.monash.edu.my",
    ]
    assert rows[0].due_pages == my_limit * 2 + 1
    assert rows[0].stable_due_pages == my_limit * 2
    assert rows[0].oldest_unchecked_days == 47.0
    assert rows[0].host_limit == my_limit
    assert rows[0].runs_to_clear == 3

    assert rows[1].due_pages == 5
    assert rows[1].stable_due_pages == 0
    assert rows[1].host_limit is None
    assert rows[1].runs_to_clear == 1

    assert rows[2].due_pages == 0
    assert rows[2].oldest_unchecked_days == 2.0
    assert rows[2].host_limit is None
    assert rows[2].runs_to_clear == 0


def test_empty_dataset_outputs_cleanly():
    rows = collect_backlog((), {}, now=NOW)
    assert rows == []
    assert format_table(rows) == "No official pages to report."

    payload = json.loads(format_json(rows, now=NOW))
    assert payload == {"generated_at": NOW.isoformat(), "hosts": []}


def test_cli_main_prints_table_and_json(monkeypatch, capsys):
    sample = [
        HostBacklog(
            host="www.monash.edu.my",
            total_pages=1200,
            due_pages=1080,
            stable_due_pages=994,
            never_checked_pages=2,
            oldest_unchecked_days=47.0,
            host_limit=300,
            runs_to_clear=4,
        ),
        HostBacklog(
            host="www.monash.edu",
            total_pages=1732,
            due_pages=42,
            stable_due_pages=10,
            never_checked_pages=0,
            oldest_unchecked_days=15.5,
            host_limit=None,
            runs_to_clear=1,
        ),
    ]

    @contextmanager
    def fake_session():
        yield object()

    import app.core.db as db_module

    monkeypatch.setattr(db_module, "SessionLocal", fake_session)
    monkeypatch.setattr(backlog_module, "collect_from_db", lambda db, *, now=None: sample)

    assert backlog_module.main([]) == 0
    table_out = capsys.readouterr().out
    assert "www.monash.edu.my" in table_out
    assert "1080" in table_out
    assert "994" in table_out
    assert "47.0" in table_out
    assert "unlimited" in table_out

    assert backlog_module.main(["--json"]) == 0
    parsed = json.loads(capsys.readouterr().out)
    assert "generated_at" in parsed
    assert len(parsed["hosts"]) == 2
    assert parsed["hosts"][0]["host"] == "www.monash.edu.my"
    assert parsed["hosts"][0]["runs_to_clear"] == 4
    assert parsed["hosts"][1]["host_limit"] is None


def test_crawl_sh_wires_official_backlog():
    script = REPO_ROOT / "deployment" / "crawl.sh"
    text = script.read_text(encoding="utf-8")
    assert "official-backlog)" in text
    assert "python -m crawler.official.backlog" in text
    check = subprocess.run(["bash", "-n", str(script)], capture_output=True, text=True, check=False)
    assert check.returncode == 0, check.stderr


# --- PostgreSQL integration tests -------------------------------------------


def test_collect_from_db_reads_official_pages(db):
    my_src = OfficialSource(
        key="monash-malaysia",
        name="Monash University Malaysia",
        base_url="https://www.monash.edu.my",
    )
    au_src = OfficialSource(
        key="monash-students",
        name="Monash University",
        base_url="https://www.monash.edu",
    )
    db.add_all([my_src, au_src])
    db.flush()

    db.add_all(
        [
            OfficialPage(
                source_id=my_src.id,
                slug="my-stale-stable",
                canonical_url="https://www.monash.edu.my/my-stale-stable",
                title="Stale policy",
                category="admin",
                refresh_tier="stable",
                status="ok",
                last_checked=NOW - timedelta(days=46),
            ),
            OfficialPage(
                source_id=my_src.id,
                slug="my-fresh-stable",
                canonical_url="https://www.monash.edu.my/my-fresh-stable",
                title="Fresh policy",
                category="admin",
                refresh_tier="stable",
                status="ok",
                last_checked=NOW - timedelta(days=3),
            ),
            OfficialPage(
                source_id=my_src.id,
                slug="my-never-checked",
                canonical_url="https://www.monash.edu.my/my-never-checked",
                title="Pending page",
                category="admin",
                refresh_tier="medium",
                status="pending",
                last_checked=None,
            ),
            OfficialPage(
                source_id=my_src.id,
                slug="my-retired-page",
                canonical_url="https://www.monash.edu.my/my-retired-page",
                title="Retired page",
                category="admin",
                refresh_tier="stable",
                status="retired",
                last_checked=NOW - timedelta(days=200),
            ),
            OfficialPage(
                source_id=au_src.id,
                slug="au-due-dynamic",
                canonical_url="https://www.monash.edu/au-due-dynamic",
                title="Key dates",
                category="dates",
                refresh_tier="dynamic",
                status="ok",
                last_checked=NOW - timedelta(days=9),
            ),
        ]
    )
    db.commit()

    fake_seeds = [
        _seed("my-stale-stable", host="www.monash.edu.my", tier="stable"),
        _seed("my-fresh-stable", host="www.monash.edu.my", tier="stable"),
        _seed("my-never-checked", host="www.monash.edu.my", tier="medium"),
        _seed("my-unregistered", host="www.monash.edu.my", tier="stable"),
        _seed("my-sign-in", host="www.monash.edu.my", tier="stable", sign_in="Portal"),
        _seed("au-due-dynamic", host="www.monash.edu", tier="dynamic"),
    ]

    rows = collect_from_db(db, seeds=fake_seeds, now=NOW)
    assert rows == [
        HostBacklog(
            host="www.monash.edu.my",
            total_pages=4,
            due_pages=3,
            stable_due_pages=2,
            never_checked_pages=2,
            oldest_unchecked_days=46.0,
            host_limit=HOST_LIMITS["www.monash.edu.my"],
            runs_to_clear=1,
        ),
        HostBacklog(
            host="www.monash.edu",
            total_pages=1,
            due_pages=1,
            stable_due_pages=0,
            never_checked_pages=0,
            oldest_unchecked_days=9.0,
            host_limit=None,
            runs_to_clear=1,
        ),
    ]


def test_collect_from_db_empty(db):
    assert collect_from_db(db, seeds=(), now=NOW) == []
