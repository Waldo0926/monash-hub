"""Email verification codes.

Six digits, ten minutes, five guesses. Only an HMAC of the code is stored, so a
database dump does not hand anyone a usable code, and comparisons are constant
time.

The endpoints that use this must answer identically whether or not the address
belongs to an account. Registration and password reset are both places where a
helpful "no such user" tells a stranger who has an account here.

That silence used to extend to the inbox: asking for a registration code with an
address that already had an account sent nothing at all, and the screen still
said a code was on its way. Nobody could tell that apart from a broken mail
provider, and the first person it cost an afternoon was the person who built it.

So a request now always sends *an* email - either the code, or a short note
saying why there is no code and what to do instead. The endpoint's answer is
unchanged, the rate limiting is unchanged, and the note only ever reaches
somebody who already controls the mailbox, so it tells a stranger nothing.
"""
from __future__ import annotations

import hmac
import secrets
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from typing import cast

from sqlalchemy import CursorResult, delete, func, select, update
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.email import EmailDeliveryError, Emailer, Message
from app.models.user import EmailVerificationCode

REGISTRATION = "registration"
PASSWORD_RESET = "password_reset"
PURPOSES = (REGISTRATION, PASSWORD_RESET)


class VerificationError(Exception):
    """The code was wrong, expired, already used, or out of attempts."""


class RateLimited(Exception):
    """Too many codes requested for this address."""

    def __init__(self, retry_after_seconds: int) -> None:
        super().__init__("Too many requests")
        self.retry_after_seconds = retry_after_seconds


def _digest(code: str, email: str) -> str:
    """Keyed digest, bound to the address so a code cannot be replayed elsewhere."""
    settings = get_settings()
    return hmac.new(
        settings.secret_key.encode("utf-8"),
        f"{email.lower()}:{code}".encode(),
        sha256,
    ).hexdigest()


def _now() -> datetime:
    return datetime.now(UTC)


def is_usable(purpose: str, account_exists: bool) -> bool:
    """Whether a code for this purpose could actually be redeemed.

    A registration code is worthless once the address has an account, and a
    reset code is worthless when it does not. In both cases we still take the
    request, still spend the rate-limit budget and still send an email - we just
    send one that explains itself instead of six digits that lead nowhere.
    """
    return account_exists if purpose == PASSWORD_RESET else not account_exists


def issue(db: Session, email: str, purpose: str, *, account_exists: bool) -> tuple[int, int]:
    """Take a code request and send the matching email.

    Returns ``(ttl_seconds, resend_after_seconds)``. Raises :class:`RateLimited`
    when the address has asked too often. Callers must still answer the client
    neutrally.

    The work is deliberately identical whether or not a code is usable: the same
    rate-limit checks, the same row written, the same one outbound message. Only
    the body of that message differs, and only the mailbox owner reads it.
    """
    if purpose not in PURPOSES:
        raise ValueError(f"unknown purpose: {purpose}")

    settings = get_settings()
    email = email.strip().lower()
    now = _now()

    latest = db.scalar(
        select(EmailVerificationCode)
        .where(EmailVerificationCode.email == email, EmailVerificationCode.purpose == purpose)
        .order_by(EmailVerificationCode.id.desc())
        .limit(1)
    )
    if latest is not None:
        since = (now - latest.created_at).total_seconds()
        if since < settings.verification_resend_interval_seconds:
            raise RateLimited(int(settings.verification_resend_interval_seconds - since) + 1)

    window_start = now - timedelta(seconds=settings.verification_send_window_seconds)
    recent = db.scalar(
        select(func.count(EmailVerificationCode.id)).where(
            EmailVerificationCode.email == email,
            EmailVerificationCode.created_at >= window_start,
        )
    ) or 0
    if recent >= settings.verification_send_max_per_window:
        raise RateLimited(settings.verification_send_window_seconds)

    # Any code still outstanding for this address and purpose is retired, so a
    # new request always means exactly one live code.
    for row in db.scalars(
        select(EmailVerificationCode).where(
            EmailVerificationCode.email == email,
            EmailVerificationCode.purpose == purpose,
            EmailVerificationCode.consumed_at.is_(None),
        )
    ):
        row.consumed_at = now

    usable = is_usable(purpose, account_exists)
    code = f"{secrets.randbelow(1_000_000):06d}"
    row = EmailVerificationCode(
        email=email,
        purpose=purpose,
        code_digest=_digest(code, email),
        max_attempts=settings.verification_max_attempts,
        expires_at=now + timedelta(seconds=settings.verification_code_ttl_seconds),
        # A row is written either way so the rate limiter behaves the same
        # for every address, but a code nobody can redeem is retired on the
        # spot rather than left sitting there redeemable.
        consumed_at=None if usable else now,
    )
    db.add(row)
    db.commit()

    minutes = max(1, settings.verification_code_ttl_seconds // 60)
    if usable:
        message = Message(
            to=email,
            subject=_subject(purpose),
            text=_body(purpose, code, minutes),
        )
    else:
        message = Message(
            to=email,
            subject=_dead_end_subject(purpose),
            text=_dead_end_body(purpose),
        )
    try:
        Emailer(settings).send(message)
    except EmailDeliveryError:
        # The caller is told to try again shortly. A row that never reached an
        # inbox must not count against the resend interval or the hourly cap,
        # or "try again" is answered with 429.
        db.delete(row)
        db.commit()
        raise
    return settings.verification_code_ttl_seconds, settings.verification_resend_interval_seconds


def verify(db: Session, email: str, purpose: str, code: str, *, consume: bool = True) -> None:
    """Consume a code, or raise :class:`VerificationError`.

    Every failure raises the same exception with the same message. Telling the
    caller apart "expired" from "wrong" from "no code was ever sent" would let
    someone map which addresses have pending signups.

    ``consume=False`` checks the code without using it up, for a caller that
    has more to validate before the code should be spent. A wrong guess counts
    against the code either way; a right one only when it is consumed, so the
    check and the later consume together cost one attempt, not two.

    The attempt is taken with one UPDATE that also enforces the cap, so N
    guesses arriving together get N attempts, not one shared one.
    """
    email = email.strip().lower()
    code = (code or "").strip()
    now = _now()

    row = db.scalar(
        select(EmailVerificationCode)
        .where(
            EmailVerificationCode.email == email,
            EmailVerificationCode.purpose == purpose,
            EmailVerificationCode.consumed_at.is_(None),
        )
        .order_by(EmailVerificationCode.id.desc())
        .limit(1)
    )
    if row is None or row.expires_at <= now:
        raise VerificationError("That code is not valid")

    taken = db.scalar(
        update(EmailVerificationCode)
        .where(
            EmailVerificationCode.id == row.id,
            EmailVerificationCode.consumed_at.is_(None),
            EmailVerificationCode.attempt_count < EmailVerificationCode.max_attempts,
        )
        .values(attempt_count=EmailVerificationCode.attempt_count + 1)
        .returning(EmailVerificationCode.attempt_count)
    )
    if taken is None:
        db.commit()
        raise VerificationError("That code is not valid")

    if not hmac.compare_digest(row.code_digest, _digest(code, email)):
        db.commit()
        raise VerificationError("That code is not valid")

    if consume:
        row.consumed_at = now
    else:
        db.execute(
            update(EmailVerificationCode)
            .where(EmailVerificationCode.id == row.id)
            .values(attempt_count=EmailVerificationCode.attempt_count - 1)
        )
    db.commit()
    db.expire(row)


DEFAULT_RETENTION_DAYS = 30


def prune(db: Session, older_than_days: int = DEFAULT_RETENTION_DAYS) -> int:
    """Drop codes old enough that no rate-limit window still counts them."""
    if older_than_days < 1:
        raise ValueError("older_than_days must be at least 1")
    cutoff = _now() - timedelta(days=older_than_days)
    result = db.execute(
        delete(EmailVerificationCode).where(EmailVerificationCode.created_at < cutoff)
    )
    db.commit()
    # DML through Session.execute returns a CursorResult, which has rowcount.
    return cast(CursorResult, result).rowcount or 0


def _dead_end_subject(purpose: str) -> str:
    return {
        REGISTRATION: "You already have a Monash Hub account",
        PASSWORD_RESET: "No Monash Hub account uses this address",
    }[purpose]


def _dead_end_body(purpose: str) -> str:
    """What to send when the code would have been useless.

    Deliberately contains no six-digit number anywhere: this is the message a
    person gets when there is nothing to type in, and a stray number in it would
    have them typing it in anyway.
    """
    site = get_settings().site_url.rstrip("/")
    if purpose == REGISTRATION:
        middle = (
            "Somebody - probably you - just tried to create a Monash Hub account "
            "with this address. There is already an account here, so no second "
            "one was created and there is no code to enter.\n\n"
            f"Sign in:              {site}/login\n"
            f"Forgotten password:   {site}/forgot-password\n"
        )
    else:
        middle = (
            "Somebody - probably you - just asked to reset a Monash Hub password "
            "for this address. No account here uses it, so there is nothing to "
            "reset and no code to enter.\n\n"
            f"Create an account:    {site}/register\n"
        )
    return (
        f"{middle}\n"
        "If this was not you, you can ignore this email - nothing has changed, "
        "and nobody learned anything about you from it.\n\n"
        "Monash Hub is an independent student platform and is not affiliated "
        "with Monash University.\n"
        f"{site}\n"
    )


def _subject(purpose: str) -> str:
    return {
        REGISTRATION: "Your Monash Hub verification code",
        PASSWORD_RESET: "Reset your Monash Hub password",
    }[purpose]


def _body(purpose: str, code: str, minutes: int) -> str:
    action = {
        REGISTRATION: "create your Monash Hub account",
        PASSWORD_RESET: "reset your Monash Hub password",
    }[purpose]
    return (
        f"Your Monash Hub verification code is:\n\n"
        f"    {code}\n\n"
        f"Enter it to {action}. It expires in {minutes} minutes.\n\n"
        "If you did not ask for this, you can ignore this email - nothing has "
        "changed on your account.\n\n"
        "Monash Hub is an independent student platform and is not affiliated "
        "with Monash University.\n"
        f"{get_settings().site_url.rstrip('/')}\n"
    )
