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


def test_safe_drill_db_name_rejects_production_names(monkeypatch):
    assert backup_check.is_safe_drill_db_name("monashhub_drill_20270102_1234") is True
    assert backup_check.is_safe_drill_db_name("monashhub") is False
    assert backup_check.is_safe_drill_db_name("monashhub_drill_") is False
    assert backup_check.is_safe_drill_db_name("") is False

    with pytest.raises(ValueError, match="Refusing to run restore drill"):
        backup_check.verify_restored_database("postgresql+psycopg://u:p@localhost:5432/monashhub")

    monkeypatch.setenv(
        "DATABASE_URL", "postgresql+psycopg://monashhub:secret@postgres:5432/monashhub"
    )
    with pytest.raises(ValueError, match="Refusing to run restore drill"):
        backup_check.build_drill_database_url("monashhub")

    rebuilt = backup_check.build_drill_database_url("monashhub_drill_20270102_99")
    assert (
        rebuilt
        == "postgresql+psycopg://monashhub:secret@postgres:5432/monashhub_drill_20270102_99"
    )


class _FakeScalarResult:
    def __init__(self, value):
        self._value = value

    def all(self):
        return self._value

    def scalar_one(self):
        return self._value


class _FakeConnection:
    def __init__(self, counts: dict[str, int]):
        self._counts = counts

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, statement):
        sql = str(statement)
        if "information_schema.tables" in sql:
            return _FakeScalarResult([(name,) for name in self._counts])
        for table, count in self._counts.items():
            if f'FROM "{table}"' in sql:
                return _FakeScalarResult(count)
        raise AssertionError(f"Unexpected SQL: {sql}")


class _FakeEngine:
    def __init__(self, counts: dict[str, int]):
        self._counts = counts

    def connect(self):
        return _FakeConnection(self._counts)

    def dispose(self):
        pass


def test_verify_restored_database_fails_when_tables_exist_but_empty(monkeypatch):
    empty_counts = dict.fromkeys(backup_check.REQUIRED_TABLES, 0)
    monkeypatch.setattr(
        backup_check, "create_engine", lambda url, future=True: _FakeEngine(empty_counts)
    )

    res = backup_check.verify_restored_database(
        "postgresql+psycopg://u:p@postgres:5432/monashhub_drill_empty"
    )
    assert res.ok is False
    assert res.missing_tables == []
    assert res.table_count == len(backup_check.REQUIRED_TABLES)
    for table in backup_check.DEFAULT_MIN_ROWS:
        assert any(f"table {table} has 0 rows" in err for err in res.errors), res.errors
    assert not any("community_posts" in err for err in res.errors)

    populated = dict.fromkeys(backup_check.REQUIRED_TABLES, 1)
    populated["community_posts"] = 0
    monkeypatch.setattr(
        backup_check, "create_engine", lambda url, future=True: _FakeEngine(populated)
    )
    ok = backup_check.verify_restored_database(
        "postgresql+psycopg://u:p@postgres:5432/monashhub_drill_ok"
    )
    assert ok.ok is True
    assert ok.row_counts["community_posts"] == 0


def test_backup_drill_script_notifies_on_bad_gzip_and_hides_password(tmp_path):
    project_dir = tmp_path / "repo"
    project_dir.mkdir()
    (project_dir / ".env").write_text(
        "POSTGRES_USER=monashhub\nPOSTGRES_PASSWORD=super-secret-drill-pw\nPOSTGRES_DB=monashhub\n",
        encoding="utf-8",
    )
    backup_dir = tmp_path / "backups"
    backup_dir.mkdir()

    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    docker_log = tmp_path / "docker.log"
    fake_docker = fake_bin / "docker"
    fake_docker.write_text(
        "#!/usr/bin/env bash\n"
        f'printf "%s\\n" "$*" >> "{docker_log}"\n'
        'if [[ "$*" == *"verify-db"* ]]; then\n'
        '  echo \'{"ok": true}\'\n'
        "fi\n"
        "exit 0\n",
        encoding="utf-8",
    )
    fake_docker.chmod(0o755)

    base_env = {
        **os.environ,
        "PATH": f"{fake_bin}:{os.environ['PATH']}",
        "PROJECT_DIR": str(project_dir),
        "BACKUP_DIR": str(backup_dir),
        "NO_NOTIFY": "0",
    }

    # 1. Corrupt gzip triggers notify_failure and exits 1 without creating a temp DB.
    corrupt = backup_dir / "monashhub-20270102T044000Z.sql.gz"
    corrupt.write_bytes(b"not valid gzip data")
    bad = subprocess.run(["bash", str(DRILL_SCRIPT)], env=base_env, capture_output=True, text=True)
    assert bad.returncode == 1
    logged = docker_log.read_text(encoding="utf-8")
    assert "app.core.notify" in logged
    assert "gzip integrity check" in logged
    assert "CREATE DATABASE" not in logged

    # 2. Valid dump passes --database-name and --min-rows without exposing POSTGRES_PASSWORD.
    docker_log.write_text("", encoding="utf-8")
    _write_gz(corrupt, b"SELECT 1;\n")
    ok_env = {**base_env, "MIN_ROWS_UNITS": "250"}
    ok = subprocess.run(["bash", str(DRILL_SCRIPT)], env=ok_env, capture_output=True, text=True)
    assert ok.returncode == 0, ok.stderr
    logged = docker_log.read_text(encoding="utf-8")
    assert "super-secret-drill-pw" not in logged
    assert "--database-url" not in logged
    assert "--database-name monashhub_drill_" in logged
    for expected in (
        "--min-rows users=1",
        "--min-rows units=250",
        "--min-rows courses=1",
        "--min-rows official_pages=100",
        "--min-rows faq_entries=1",
        "--min-rows content_translations=1000",
    ):
        assert expected in logged, logged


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
        finally:
            drill_engine.dispose()

        # All tables exist but every table is empty -> must fail under default min_rows.
        empty_res = backup_check.verify_restored_database(
            drill_url, min_tables=len(backup_check.REQUIRED_TABLES)
        )
        assert empty_res.ok is False
        for table in backup_check.DEFAULT_MIN_ROWS:
            assert any(f"table {table} has 0 rows" in err for err in empty_res.errors)
        assert not any("community_posts" in err for err in empty_res.errors)

        drill_engine = create_engine(drill_url, future=True)
        try:
            with drill_engine.begin() as conn:
                conn.execute(text("INSERT INTO users (label) VALUES ('student@example.com')"))
                conn.execute(text("INSERT INTO units (label) VALUES ('FIT2102'), ('FIT1051')"))
                conn.execute(text("INSERT INTO courses (label) VALUES ('C2001')"))
                conn.execute(text("INSERT INTO official_pages (label) VALUES ('census-dates')"))
                conn.execute(text("INSERT INTO faq_entries (label) VALUES ('when-results')"))
                conn.execute(text("INSERT INTO content_translations (label) VALUES ('zh')"))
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
        assert ok.row_counts["community_posts"] == 0
        assert ok.missing_tables == []

        # CLI --database-name resolves credentials from DATABASE_URL env without argv secrets.
        prev_db_url = os.environ.get("DATABASE_URL")
        os.environ["DATABASE_URL"] = base_url
        try:
            rc = backup_check.main([
                "verify-db",
                "--database-name",
                tmp_db,
                "--min-tables",
                str(len(backup_check.REQUIRED_TABLES)),
            ])
            assert rc == 0
        finally:
            if prev_db_url is None:
                os.environ.pop("DATABASE_URL", None)
            else:
                os.environ["DATABASE_URL"] = prev_db_url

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
