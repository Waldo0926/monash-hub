"""Tests for backup freshness alerts and scratch-database restore drills."""
from __future__ import annotations

import gzip
import json
import os
import subprocess
import time
from pathlib import Path

import pytest
from app.core import backup_check
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

REPO_ROOT = Path(__file__).resolve().parents[2]
FRESHNESS_SCRIPT = REPO_ROOT / "deployment" / "check-backup-freshness.sh"
DRILL_SCRIPT = REPO_ROOT / "deployment" / "backup-drill.sh"


def _write_gz(path: Path, body: bytes = b"-- synthetic sql dump\n") -> Path:
    with gzip.open(path, "wb") as handle:
        handle.write(body)
    return path


def test_check_backup_freshness_passes_for_recent_valid_dump(tmp_path):
    dump = _write_gz(tmp_path / "monashhub-20270102T044000Z.sql.gz")
    now = time.time()
    os.utime(dump, (now - 3600, now - 3600))

    result = backup_check.check_backup_freshness(tmp_path, max_age_hours=36.0, now=now)
    assert result.ok is True
    assert result.latest_file == dump.name
    assert result.age_hours == pytest.approx(1.0, abs=0.05)


def test_check_backup_freshness_flags_stale_dump_over_36_hours(tmp_path):
    dump = _write_gz(tmp_path / "monashhub-20270101T000000Z.sql.gz")
    now = time.time()
    os.utime(dump, (now - 40 * 3600, now - 40 * 3600))

    result = backup_check.check_backup_freshness(tmp_path, max_age_hours=36.0, now=now)
    assert result.ok is False
    assert result.latest_file == dump.name
    assert result.reason is not None and "40.0h old" in result.reason


def test_check_backup_freshness_flags_missing_empty_and_corrupt(tmp_path):
    missing = backup_check.check_backup_freshness(tmp_path / "does-not-exist")
    assert missing.ok is False
    assert "does not exist" in (missing.reason or "")

    empty_dir = backup_check.check_backup_freshness(tmp_path)
    assert empty_dir.ok is False
    assert "no backup files" in (empty_dir.reason or "")

    corrupt = tmp_path / "monashhub-20270102T044000Z.sql.gz"
    corrupt.write_bytes(b"not a gzip stream")
    bad = backup_check.check_backup_freshness(tmp_path)
    assert bad.ok is False
    assert "gzip integrity" in (bad.reason or "")


def test_freshness_cli_notifies_when_stale(tmp_path, monkeypatch, capsys):
    dump = _write_gz(tmp_path / "monashhub-20261230T044000Z.sql.gz")
    old = time.time() - 48 * 3600
    os.utime(dump, (old, old))

    sent: list[tuple[str, str]] = []
    monkeypatch.setattr(backup_check, "notify", lambda subject, body: sent.append((subject, body)))

    rc = backup_check.main([
        "freshness", "--backup-dir", str(tmp_path), "--max-age-hours", "36", "--notify", "--json",
    ])
    assert rc == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload["ok"] is False
    assert len(sent) == 1
    assert "freshness" in sent[0][0].lower()


def test_safe_drill_db_name_rejects_production_names():
    assert backup_check.is_safe_drill_db_name("monashhub_drill_20270102_1234") is True
    assert backup_check.is_safe_drill_db_name("monashhub") is False
    assert backup_check.is_safe_drill_db_name("monashhub_drill_") is False
    assert backup_check.is_safe_drill_db_name("") is False

    with pytest.raises(ValueError, match="Refusing to run restore drill"):
        backup_check.verify_restored_database("postgresql+psycopg://u:p@localhost:5432/monashhub")


def test_shell_scripts_syntax_and_freshness_wrapper(tmp_path):
    for script in (FRESHNESS_SCRIPT, DRILL_SCRIPT):
        res = subprocess.run(["bash", "-n", str(script)], capture_output=True, text=True)
        assert res.returncode == 0, res.stderr

    env = {
        **os.environ,
        "BACKUP_DIR": str(tmp_path),
        "STATE_DIR": str(tmp_path / "state"),
        "MAX_AGE_HOURS": "36",
        "NO_NOTIFY": "1",
    }
    # Empty directory fails.
    empty = subprocess.run(
        ["bash", str(FRESHNESS_SCRIPT)], env=env, capture_output=True, text=True
    )
    assert empty.returncode == 1

    # Fresh valid gzip succeeds.
    dump = _write_gz(tmp_path / "monashhub-20270102T044000Z.sql.gz")
    now = time.time()
    os.utime(dump, (now - 1800, now - 1800))
    ok = subprocess.run(
        ["bash", str(FRESHNESS_SCRIPT)], env=env, capture_output=True, text=True
    )
    assert ok.returncode == 0, ok.stderr
    assert "OK:" in ok.stdout

    # Stale (>36h) fails.
    os.utime(dump, (now - 38 * 3600, now - 38 * 3600))
    stale = subprocess.run(
        ["bash", str(FRESHNESS_SCRIPT)], env=env, capture_output=True, text=True
    )
    assert stale.returncode == 1
    assert "38h old" in stale.stderr


def test_verify_restored_database_against_temporary_postgres_db():
    base_url = os.getenv("TEST_DATABASE_URL")
    if not base_url:
        pytest.skip("TEST_DATABASE_URL is not set")

    parsed = make_url(base_url)
    admin_url = parsed.set(database="postgres")
    tmp_db = f"monashhub_drill_test_{os.getpid()}"
    drill_url = parsed.set(database=tmp_db).render_as_string(hide_password=False)

    admin_engine = create_engine(admin_url, isolation_level="AUTOCOMMIT", future=True)
    try:
        with admin_engine.connect() as conn:
            conn.execute(text(f'DROP DATABASE IF EXISTS "{tmp_db}" WITH (FORCE)'))
            conn.execute(text(f'CREATE DATABASE "{tmp_db}"'))

        drill_engine = create_engine(drill_url, future=True)
        try:
            with drill_engine.begin() as conn:
                for table in backup_check.REQUIRED_TABLES:
                    conn.execute(
                        text(f'CREATE TABLE "{table}" (id SERIAL PRIMARY KEY, label TEXT)')
                    )
                conn.execute(text("INSERT INTO units (label) VALUES ('FIT2102'), ('FIT1051')"))
                conn.execute(text("INSERT INTO official_pages (label) VALUES ('census-dates')"))
                conn.execute(text("INSERT INTO users (label) VALUES ('student@example.com')"))
        finally:
            drill_engine.dispose()

        ok = backup_check.verify_restored_database(
            drill_url,
            min_tables=len(backup_check.REQUIRED_TABLES),
            min_rows={"units": 2, "official_pages": 1, "users": 1},
        )
        assert ok.ok is True
        assert ok.table_count == len(backup_check.REQUIRED_TABLES)
        assert ok.row_counts["units"] == 2
        assert ok.row_counts["official_pages"] == 1
        assert ok.missing_tables == []

        too_few = backup_check.verify_restored_database(
            drill_url,
            min_tables=len(backup_check.REQUIRED_TABLES),
            min_rows={"units": 5},
        )
        assert too_few.ok is False
        assert any("units has 2 rows" in err for err in too_few.errors)
    finally:
        with admin_engine.connect() as conn:
            conn.execute(text(f'DROP DATABASE IF EXISTS "{tmp_db}" WITH (FORCE)'))
        admin_engine.dispose()
