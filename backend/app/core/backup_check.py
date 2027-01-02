"""Backup freshness checks and temporary-database restore-drill verification.

    python -m app.core.backup_check freshness --backup-dir /opt/monash-hub/backups
    python -m app.core.backup_check verify-db --database-name monashhub_drill_20270102

The restore drill only inspects a temporary scratch database whose name starts
with ``monashhub_drill_`` (unless ``--allow-db-name`` is explicitly set for
automated tests). It never writes to or modifies the production database.
"""
from __future__ import annotations

import argparse
import gzip
import json
import os
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from app.core.notify import notify

DEFAULT_BACKUP_GLOB = "monashhub-*.sql.gz"
DEFAULT_MAX_AGE_HOURS = 36.0
DRILL_DB_PREFIX = "monashhub_drill_"
REQUIRED_TABLES: tuple[str, ...] = (
    "users",
    "units",
    "courses",
    "official_pages",
    "faq_entries",
    "content_translations",
    "community_posts",
)
# Core content and account tables must not be empty in a healthy backup.
# community_posts is allowed to be 0.
DEFAULT_MIN_ROWS: dict[str, int] = {
    "users": 1,
    "units": 1,
    "courses": 1,
    "official_pages": 1,
    "faq_entries": 1,
    "content_translations": 1,
}


@dataclass(frozen=True)
class BackupFreshnessResult:
    ok: bool
    backup_dir: str
    max_age_hours: float
    latest_file: str | None = None
    size_bytes: int | None = None
    age_hours: float | None = None
    reason: str | None = None


@dataclass(frozen=True)
class RestoreDrillResult:
    ok: bool
    database: str
    table_count: int
    row_counts: dict[str, int] = field(default_factory=dict)
    missing_tables: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


def is_safe_drill_db_name(db_name: str | None) -> bool:
    """Return True only for scratch database names dedicated to restore drills."""
    if not db_name:
        return False
    return db_name.startswith(DRILL_DB_PREFIX) and len(db_name) > len(DRILL_DB_PREFIX)


def build_drill_database_url(
    database_name: str,
    *,
    base_url: str | None = None,
    allow_any_db_name: bool = False,
) -> str:
    """Build a scratch DB URL from the container's DATABASE_URL without passing secrets on argv."""
    if not allow_any_db_name and not is_safe_drill_db_name(database_name):
        raise ValueError(
            f"Refusing to run restore drill against database {database_name!r}; "
            f"expected a temporary database prefixed with {DRILL_DB_PREFIX!r}."
        )
    raw_base = base_url or os.environ.get("DATABASE_URL")
    if not raw_base:
        from app.core.config import get_settings

        raw_base = get_settings().database_url
    return make_url(raw_base).set(database=database_name).render_as_string(hide_password=False)


def _gzip_readable(path: Path) -> bool:
    try:
        with gzip.open(path, "rb") as handle:
            while handle.read(65536):
                pass
        return True
    except (OSError, EOFError):
        return False


def check_backup_freshness(
    backup_dir: Path,
    *,
    pattern: str = DEFAULT_BACKUP_GLOB,
    max_age_hours: float = DEFAULT_MAX_AGE_HOURS,
    now: float | None = None,
    verify_gzip: bool = True,
) -> BackupFreshnessResult:
    """Inspect ``backup_dir`` and ensure the newest dump is valid and fresh."""
    current = time.time() if now is None else now
    if not backup_dir.is_dir():
        return BackupFreshnessResult(
            ok=False,
            backup_dir=str(backup_dir),
            max_age_hours=max_age_hours,
            reason=f"backup directory does not exist: {backup_dir}",
        )

    candidates = [p for p in backup_dir.glob(pattern) if p.is_file()]
    if not candidates:
        return BackupFreshnessResult(
            ok=False,
            backup_dir=str(backup_dir),
            max_age_hours=max_age_hours,
            reason=f"no backup files matching {pattern!r} in {backup_dir}",
        )

    latest = max(candidates, key=lambda p: p.stat().st_mtime)
    stat = latest.stat()
    age_hours = round(max(0.0, (current - stat.st_mtime) / 3600.0), 2)

    if stat.st_size <= 0:
        return BackupFreshnessResult(
            ok=False,
            backup_dir=str(backup_dir),
            max_age_hours=max_age_hours,
            latest_file=latest.name,
            size_bytes=stat.st_size,
            age_hours=age_hours,
            reason=f"latest backup {latest.name} is empty",
        )

    if verify_gzip and not _gzip_readable(latest):
        return BackupFreshnessResult(
            ok=False,
            backup_dir=str(backup_dir),
            max_age_hours=max_age_hours,
            latest_file=latest.name,
            size_bytes=stat.st_size,
            age_hours=age_hours,
            reason=f"latest backup {latest.name} failed gzip integrity check",
        )

    if age_hours > max_age_hours:
        return BackupFreshnessResult(
            ok=False,
            backup_dir=str(backup_dir),
            max_age_hours=max_age_hours,
            latest_file=latest.name,
            size_bytes=stat.st_size,
            age_hours=age_hours,
            reason=(
                f"latest backup {latest.name} is {age_hours:.1f}h old "
                f"(threshold: {max_age_hours:.1f}h)"
            ),
        )

    return BackupFreshnessResult(
        ok=True,
        backup_dir=str(backup_dir),
        max_age_hours=max_age_hours,
        latest_file=latest.name,
        size_bytes=stat.st_size,
        age_hours=age_hours,
    )


def verify_restored_database(
    database_url: str,
    *,
    required_tables: tuple[str, ...] = REQUIRED_TABLES,
    min_tables: int = len(REQUIRED_TABLES),
    min_rows: dict[str, int] | None = None,
    allow_any_db_name: bool = False,
) -> RestoreDrillResult:
    """Read-only verification of table count and key row counts on a scratch DB."""
    parsed = make_url(database_url)
    db_name = parsed.database or ""
    if not allow_any_db_name and not is_safe_drill_db_name(db_name):
        raise ValueError(
            f"Refusing to run restore drill against database {db_name!r}; "
            f"expected a temporary database prefixed with {DRILL_DB_PREFIX!r}."
        )

    engine = create_engine(database_url, future=True)
    try:
        with engine.connect() as conn:
            tables = {
                row[0]
                for row in conn.execute(
                    text(
                        "SELECT table_name FROM information_schema.tables "
                        "WHERE table_schema = 'public' AND table_type = 'BASE TABLE'"
                    )
                ).all()
            }
            missing = [t for t in required_tables if t not in tables]
            row_counts: dict[str, int] = {}
            for table in required_tables:
                if table in tables:
                    count = conn.execute(text(f'SELECT COUNT(*) FROM "{table}"')).scalar_one()
                    row_counts[table] = int(count)
    finally:
        engine.dispose()

    effective_min_rows = dict(DEFAULT_MIN_ROWS)
    if min_rows:
        effective_min_rows.update(min_rows)

    errors: list[str] = []
    if len(tables) < min_tables:
        errors.append(f"expected at least {min_tables} tables, found {len(tables)}")
    if missing:
        errors.append(f"missing required tables: {', '.join(missing)}")
    for table, minimum in effective_min_rows.items():
        actual = row_counts.get(table)
        if actual is None:
            errors.append(f"cannot check min_rows for missing table {table}")
        elif actual < minimum:
            errors.append(f"table {table} has {actual} rows (expected >= {minimum})")

    return RestoreDrillResult(
        ok=not errors,
        database=db_name,
        table_count=len(tables),
        row_counts=row_counts,
        missing_tables=missing,
        errors=errors,
    )


def _parse_min_rows(values: list[str]) -> dict[str, int]:
    out: dict[str, int] = {}
    for raw in values:
        table, sep, raw_count = raw.partition("=")
        table = table.strip()
        if not sep or not table or not raw_count.strip().isdigit():
            raise ValueError(f"invalid --min-rows spec {raw!r}; expected TABLE=COUNT")
        out[table] = int(raw_count.strip())
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check Monash Hub backup freshness or verify a scratch restore database."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_fresh = sub.add_parser("freshness", help="Verify newest backup exists, unpacks, and is fresh")
    p_fresh.add_argument("--backup-dir", default="/opt/monash-hub/backups")
    p_fresh.add_argument("--pattern", default=DEFAULT_BACKUP_GLOB)
    p_fresh.add_argument("--max-age-hours", type=float, default=DEFAULT_MAX_AGE_HOURS)
    p_fresh.add_argument("--no-verify-gzip", action="store_true")
    p_fresh.add_argument("--json", action="store_true", dest="as_json")
    p_fresh.add_argument("--notify", action="store_true")

    p_verify = sub.add_parser("verify-db", help="Verify table count and key rows in a scratch DB")
    db_target = p_verify.add_mutually_exclusive_group(required=True)
    db_target.add_argument(
        "--database-name",
        help="Temporary scratch DB name (reuses DATABASE_URL credentials from container env)",
    )
    db_target.add_argument(
        "--database-url",
        help="Full SQLAlchemy URL for local/test use (avoid passing passwords on server argv)",
    )
    p_verify.add_argument("--min-tables", type=int, default=len(REQUIRED_TABLES))
    p_verify.add_argument("--min-rows", action="append", default=[], metavar="TABLE=COUNT")
    p_verify.add_argument("--allow-db-name", action="store_true")
    p_verify.add_argument("--json", action="store_true", dest="as_json")
    p_verify.add_argument("--notify", action="store_true")

    args = parser.parse_args(argv)

    if args.command == "freshness":
        result = check_backup_freshness(
            Path(args.backup_dir),
            pattern=args.pattern,
            max_age_hours=args.max_age_hours,
            verify_gzip=not args.no_verify_gzip,
        )
        if args.as_json:
            print(json.dumps(asdict(result), ensure_ascii=False))
        elif result.ok:
            print(
                f"OK: {result.latest_file} ({result.size_bytes} bytes, "
                f"{result.age_hours:.1f}h old <= {result.max_age_hours:.1f}h)"
            )
        else:
            print(f"FAIL: {result.reason}", file=sys.stderr)
        if not result.ok and args.notify:
            notify("Monash Hub backup freshness alert", result.reason or "backup check failed")
        return 0 if result.ok else 1

    min_rows = _parse_min_rows(args.min_rows)
    target_url = (
        build_drill_database_url(args.database_name, allow_any_db_name=args.allow_db_name)
        if args.database_name
        else args.database_url
    )
    drill = verify_restored_database(
        target_url,
        min_tables=args.min_tables,
        min_rows=min_rows,
        allow_any_db_name=args.allow_db_name,
    )
    if args.as_json:
        print(json.dumps(asdict(drill), ensure_ascii=False))
    elif drill.ok:
        counts = ", ".join(f"{k}={v}" for k, v in sorted(drill.row_counts.items()))
        print(f"OK: {drill.database} ({drill.table_count} tables; {counts})")
    else:
        print(f"FAIL: {drill.database}: {'; '.join(drill.errors)}", file=sys.stderr)
    if not drill.ok and args.notify:
        notify(
            "Monash Hub backup restore drill failed",
            f"Database {drill.database}: {'; '.join(drill.errors)}",
        )
    return 0 if drill.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
