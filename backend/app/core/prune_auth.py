"""Remove expired rate-limit and email verification rows.

    python -m app.core.prune_auth
    python -m app.core.prune_auth --throttle-days 2 --verification-days 30

Run daily by deployment/systemd/monash-hub-prune-auth.timer so rows do not
linger during quiet periods. Keeps recent rows needed for active rate-limit
windows.
"""
from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from dataclasses import asdict, dataclass

from sqlalchemy.orm import Session

from app.core import throttle, verification
from app.core.db import SessionLocal


@dataclass(frozen=True)
class PruneResult:
    throttle_deleted: int
    verification_deleted: int
    throttle_days: int
    verification_days: int


def prune_auth(
    db: Session,
    *,
    throttle_days: int = throttle.DEFAULT_RETENTION_DAYS,
    verification_days: int = verification.DEFAULT_RETENTION_DAYS,
) -> PruneResult:
    """Prune expired throttle and verification code rows using existing helpers."""
    if throttle_days < 1:
        raise ValueError("throttle_days must be at least 1")
    if verification_days < 1:
        raise ValueError("verification_days must be at least 1")

    throttle_deleted = throttle.prune(db, older_than_days=throttle_days)
    verification_deleted = verification.prune(db, older_than_days=verification_days)
    return PruneResult(
        throttle_deleted=throttle_deleted,
        verification_deleted=verification_deleted,
        throttle_days=throttle_days,
        verification_days=verification_days,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Delete expired auth_throttle and email_verification_codes rows."
    )
    parser.add_argument(
        "--throttle-days",
        type=int,
        default=throttle.DEFAULT_RETENTION_DAYS,
        help=(
            "Delete auth_throttle rows older than this many days "
            f"(default: {throttle.DEFAULT_RETENTION_DAYS})."
        ),
    )
    parser.add_argument(
        "--verification-days",
        type=int,
        default=verification.DEFAULT_RETENTION_DAYS,
        help=(
            "Delete email_verification_codes rows older than this many days "
            f"(default: {verification.DEFAULT_RETENTION_DAYS})."
        ),
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Print counts as JSON.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.throttle_days < 1:
        parser.error("--throttle-days must be at least 1")
    if args.verification_days < 1:
        parser.error("--verification-days must be at least 1")

    with SessionLocal() as db:
        result = prune_auth(
            db,
            throttle_days=args.throttle_days,
            verification_days=args.verification_days,
        )

    if args.as_json:
        print(json.dumps(asdict(result)))
    else:
        print(
            f"pruned auth_throttle={result.throttle_deleted} (>{result.throttle_days}d) "
            f"email_verification_codes={result.verification_deleted} (>{result.verification_days}d)"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
