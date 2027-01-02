"""Scheduled pruning for expired auth rate-limit and verification code rows."""
from __future__ import annotations

import json
import os
import subprocess
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from app.core import prune_auth as prune_module
from app.core import throttle, verification
from app.core.config import get_settings
from app.models.user import AuthThrottle, EmailVerificationCode
from sqlalchemy import select

REPO_ROOT = Path(__file__).resolve().parents[2]


# --- unit tests (no database required) --------------------------------------


def test_default_retention_exceeds_all_active_windows():
    """Default retention must always outlive every active sliding window and code TTL."""
    limits = [
        value for value in vars(throttle).values() if isinstance(value, throttle.Limit)
    ]
    assert limits
    max_throttle_window = max(limit.window_seconds for limit in limits)
    assert max_throttle_window < throttle.DEFAULT_RETENTION_DAYS * 86400

    settings = get_settings()
    max_verification_window = max(
        settings.verification_code_ttl_seconds,
        settings.verification_send_window_seconds,
        settings.verification_resend_interval_seconds,
    )
    assert max_verification_window < verification.DEFAULT_RETENTION_DAYS * 86400


@pytest.mark.parametrize("bad_days", [0, -1, -30])
def test_prune_auth_rejects_non_positive_days(bad_days):
    with pytest.raises(ValueError, match="throttle_days"):
        prune_module.prune_auth(None, throttle_days=bad_days)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="verification_days"):
        prune_module.prune_auth(None, verification_days=bad_days)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="older_than_days"):
        throttle.prune(None, older_than_days=bad_days)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="older_than_days"):
        verification.prune(None, older_than_days=bad_days)  # type: ignore[arg-type]


def test_cli_main_runs_prune_and_formats_output(monkeypatch, capsys):
    calls: list[tuple[int, int]] = []
    sentinel_db = object()

    @contextmanager
    def fake_session():
        yield sentinel_db

    def fake_prune_auth(db, *, throttle_days: int, verification_days: int):
        assert db is sentinel_db
        calls.append((throttle_days, verification_days))
        return prune_module.PruneResult(
            throttle_deleted=4,
            verification_deleted=7,
            throttle_days=throttle_days,
            verification_days=verification_days,
        )

    monkeypatch.setattr(prune_module, "SessionLocal", fake_session)
    monkeypatch.setattr(prune_module, "prune_auth", fake_prune_auth)

    assert prune_module.main([]) == 0
    assert calls[-1] == (throttle.DEFAULT_RETENTION_DAYS, verification.DEFAULT_RETENTION_DAYS)
    out = capsys.readouterr().out.strip()
    assert out == "pruned auth_throttle=4 (>2d) email_verification_codes=7 (>30d)"

    assert (
        prune_module.main(["--throttle-days", "3", "--verification-days", "14", "--json"])
        == 0
    )
    assert calls[-1] == (3, 14)
    payload = json.loads(capsys.readouterr().out)
    assert payload == {
        "throttle_deleted": 4,
        "verification_deleted": 7,
        "throttle_days": 3,
        "verification_days": 14,
    }


@pytest.mark.parametrize(
    "argv",
    [
        ["--throttle-days", "0"],
        ["--throttle-days", "-2"],
        ["--verification-days", "0"],
        ["--verification-days", "-5"],
    ],
)
def test_cli_main_rejects_invalid_day_flags(argv):
    with pytest.raises(SystemExit) as excinfo:
        prune_module.main(argv)
    assert excinfo.value.code != 0


def test_systemd_units_and_wrapper_script_are_wired():
    script = REPO_ROOT / "deployment" / "prune-auth.sh"
    service = REPO_ROOT / "deployment" / "systemd" / "monash-hub-prune-auth.service"
    timer = REPO_ROOT / "deployment" / "systemd" / "monash-hub-prune-auth.timer"

    assert script.is_file()
    assert os.access(script, os.X_OK), "deployment/prune-auth.sh must be executable"
    script_text = script.read_text(encoding="utf-8")
    assert "python -m app.core.prune_auth" in script_text

    bash_check = subprocess.run(
        ["bash", "-n", str(script)], capture_output=True, text=True, check=False
    )
    assert bash_check.returncode == 0, bash_check.stderr

    service_text = service.read_text(encoding="utf-8")
    assert "Type=oneshot" in service_text
    assert "ExecStart=/opt/monash-hub/repo/deployment/prune-auth.sh" in service_text

    timer_text = timer.read_text(encoding="utf-8")
    assert "OnCalendar=*-*-*" in timer_text
    assert "Persistent=true" in timer_text
    assert "Unit=monash-hub-prune-auth.service" in timer_text


# --- PostgreSQL integration tests -------------------------------------------


def test_prune_auth_deletes_expired_and_keeps_valid_rows(db):
    now = datetime.now(UTC)
    db.add_all(
        [
            AuthThrottle(
                kind=throttle.SIGNIN_FAILURE,
                key="active-signin@example.com",
                created_at=now - timedelta(minutes=10),
            ),
            AuthThrottle(
                kind=throttle.REVIEW,
                key="active-review@example.com",
                created_at=now - timedelta(hours=23),
            ),
            AuthThrottle(
                kind=throttle.CODE_REQUEST_IP,
                key="203.0.113.10",
                created_at=now - timedelta(days=2) + timedelta(hours=1),
            ),
            AuthThrottle(
                kind=throttle.SIGNIN_FAILURE,
                key="just-expired@example.com",
                created_at=now - timedelta(days=2, minutes=1),
            ),
            AuthThrottle(
                kind=throttle.SIGNIN_FAILURE_IP,
                key="198.51.100.7",
                created_at=now - timedelta(days=90),
            ),
            EmailVerificationCode(
                email="live@example.com",
                purpose=verification.REGISTRATION,
                code_digest="a" * 64,
                expires_at=now + timedelta(minutes=8),
                consumed_at=None,
                created_at=now - timedelta(minutes=2),
            ),
            EmailVerificationCode(
                email="recent-consumed@example.com",
                purpose=verification.PASSWORD_RESET,
                code_digest="b" * 64,
                expires_at=now - timedelta(days=2),
                consumed_at=now - timedelta(days=2),
                created_at=now - timedelta(days=2),
            ),
            EmailVerificationCode(
                email="boundary-kept@example.com",
                purpose=verification.REGISTRATION,
                code_digest="c" * 64,
                expires_at=now - timedelta(days=29),
                consumed_at=now - timedelta(days=29),
                created_at=now - timedelta(days=30) + timedelta(hours=1),
            ),
            EmailVerificationCode(
                email="just-expired-code@example.com",
                purpose=verification.REGISTRATION,
                code_digest="d" * 64,
                expires_at=now - timedelta(days=30),
                consumed_at=None,
                created_at=now - timedelta(days=30, minutes=1),
            ),
            EmailVerificationCode(
                email="old-code@example.com",
                purpose=verification.PASSWORD_RESET,
                code_digest="e" * 64,
                expires_at=now - timedelta(days=120),
                consumed_at=now - timedelta(days=120),
                created_at=now - timedelta(days=120),
            ),
        ]
    )
    db.commit()

    result = prune_module.prune_auth(db)
    assert result.throttle_deleted == 2
    assert result.verification_deleted == 2

    remaining_throttle = list(db.scalars(select(AuthThrottle)))
    assert {row.key for row in remaining_throttle} == {
        "active-signin@example.com",
        "active-review@example.com",
        "203.0.113.10",
    }
    assert all(row.created_at >= now - timedelta(days=2) for row in remaining_throttle)

    remaining_codes = list(db.scalars(select(EmailVerificationCode)))
    assert {row.email for row in remaining_codes} == {
        "live@example.com",
        "recent-consumed@example.com",
        "boundary-kept@example.com",
    }
    assert all(row.created_at >= now - timedelta(days=30) for row in remaining_codes)

    # Running a second time is a no-op and keeps every remaining row.
    second = prune_module.prune_auth(db)
    assert second.throttle_deleted == 0
    assert second.verification_deleted == 0
    assert len(list(db.scalars(select(AuthThrottle)))) == 3
    assert len(list(db.scalars(select(EmailVerificationCode)))) == 3


def test_prune_auth_respects_custom_retention_days(db):
    now = datetime.now(UTC)
    db.add_all(
        [
            AuthThrottle(
                kind=throttle.SIGNIN_FAILURE,
                key="keep-12h@example.com",
                created_at=now - timedelta(hours=12),
            ),
            AuthThrottle(
                kind=throttle.SIGNIN_FAILURE,
                key="drop-36h@example.com",
                created_at=now - timedelta(hours=36),
            ),
            EmailVerificationCode(
                email="keep-2d@example.com",
                purpose=verification.REGISTRATION,
                code_digest="1" * 64,
                expires_at=now - timedelta(days=2),
                consumed_at=now - timedelta(days=2),
                created_at=now - timedelta(days=2),
            ),
            EmailVerificationCode(
                email="drop-5d@example.com",
                purpose=verification.REGISTRATION,
                code_digest="2" * 64,
                expires_at=now - timedelta(days=5),
                consumed_at=now - timedelta(days=5),
                created_at=now - timedelta(days=5),
            ),
        ]
    )
    db.commit()

    result = prune_module.prune_auth(db, throttle_days=1, verification_days=3)
    assert result.throttle_deleted == 1
    assert result.verification_deleted == 1
    assert [row.key for row in db.scalars(select(AuthThrottle))] == ["keep-12h@example.com"]
    assert [row.email for row in db.scalars(select(EmailVerificationCode))] == [
        "keep-2d@example.com"
    ]


def test_prune_auth_preserves_live_code_and_active_throttle_enforcement(client, db, mailbox):
    """Pruning expired rows never breaks a live signup code or an active lockout."""
    now = datetime.now(UTC)
    send = client.post(
        "/api/v1/auth/verification-code",
        json={"email": "fresh@example.com", "purpose": "registration"},
    )
    assert send.status_code == 200
    code = mailbox.code_for("fresh@example.com")

    # Fill the per-account sign-in failure window for another address.
    for _ in range(throttle.SIGNIN_PER_ACCOUNT.max_events):
        throttle.record(db, throttle.SIGNIN_PER_ACCOUNT, "locked@example.com")
    # Also add expired rows to both tables.
    db.add(
        AuthThrottle(
            kind=throttle.SIGNIN_FAILURE,
            key="stale@example.com",
            created_at=now - timedelta(days=10),
        )
    )
    db.add(
        EmailVerificationCode(
            email="stale@example.com",
            purpose=verification.REGISTRATION,
            code_digest="f" * 64,
            expires_at=now - timedelta(days=40),
            consumed_at=None,
            created_at=now - timedelta(days=40),
        )
    )
    db.commit()

    result = prune_module.prune_auth(db)
    assert result.throttle_deleted == 1
    assert result.verification_deleted == 1

    # Active throttle remains enforced.
    with pytest.raises(throttle.Throttled):
        throttle.check(db, throttle.SIGNIN_PER_ACCOUNT, "locked@example.com")

    # Live verification code can still complete signup.
    signup = client.post(
        "/api/v1/auth/signup",
        json={
            "email": "fresh@example.com",
            "nickname": "freshuser",
            "password": "Correct-Horse-9",
            "verification_code": code,
        },
    )
    assert signup.status_code == 201, signup.text
