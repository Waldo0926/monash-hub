"""Sign up, sign in, and password recovery.

Registration and recovery are both gated on a six-digit code sent to the
address, which is what makes an account recoverable at all - without it, a
forgotten password is a lost account.

Two rules run through every endpoint here:

* **Answer the same way regardless of whether the account exists.** "That email
  is already registered" and "no account with that email" both tell a stranger
  who has an account on a student forum. Requesting a code always looks like it
  worked; conflicts are reported only after a valid code proves the requester
  controls the address.
* **Never collect more than a nickname.** No real name, no student ID. The
  roadmap is explicit that registration friction is what leaves a forum empty.
"""
from __future__ import annotations

import logging
import random
import re
import secrets
import unicodedata
import urllib.parse

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import current_user
from app.core import avatars, google_oauth, throttle, verification
from app.core.config import get_settings
from app.core.db import get_db
from app.core.email import EmailDeliveryError
from app.core.security import (
    create_access_token,
    hash_password,
    password_problem,
    verify_password,
)
from app.models.user import User

log = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["auth"])

# Spelled out rather than taken from `status`: Starlette is mid-rename on this
# one and the constant emits a deprecation warning under the current version.
HTTP_422_UNPROCESSABLE = 422

NICKNAME_MIN = 3
NICKNAME_MAX = 48
# Letters (including CJK, so a Chinese nickname is allowed), digits,
# and the three separators people expect. No spaces, no punctuation that can be
# used to impersonate another nickname.
NICKNAME_ALLOWED = re.compile(r"^[\w.\-]+$", re.UNICODE)

# Checked against when there is no account, so that "no such email" costs the
# same bcrypt round as "wrong password". Without it the answer came back in a
# millisecond for an unknown address and in a quarter of a second for a real
# one, and the difference was the whole secret the identical message kept.
_NO_ACCOUNT_HASH = hash_password("no-account-placeholder-Aa1!")

# Probabilistic fallback cleanup on 1 in 200 auth requests. Routine daily
# cleanup runs via `python -m app.core.prune_auth`
# (deployment/systemd/monash-hub-prune-auth.timer).
PRUNE_ONE_IN = 200


def _too_many(exc: throttle.Throttled | verification.RateLimited, message: str) -> HTTPException:
    return HTTPException(
        status.HTTP_429_TOO_MANY_REQUESTS,
        message,
        headers={"Retry-After": str(exc.retry_after_seconds)},
    )


def _maybe_prune(db: Session) -> None:
    if random.randrange(PRUNE_ONE_IN) == 0:
        throttle.prune(db)
        verification.prune(db)


class SendCodeRequest(BaseModel):
    email: EmailStr
    purpose: str = Field(pattern="^(registration|password_reset)$")


class SignUpRequest(BaseModel):
    email: EmailStr
    nickname: str = Field(min_length=NICKNAME_MIN, max_length=NICKNAME_MAX)
    password: str = Field(min_length=1, max_length=128)
    verification_code: str = Field(min_length=6, max_length=6)


class SignInRequest(BaseModel):
    email: EmailStr
    password: str = Field(max_length=128)


class ResetPasswordRequest(BaseModel):
    email: EmailStr
    verification_code: str = Field(min_length=6, max_length=6)
    password: str = Field(min_length=1, max_length=128)


def _me(user: User) -> dict:
    return {
        "id": user.id,
        "nickname": user.nickname,
        "email": user.email,
        "is_admin": user.is_admin,
        # Carried here so the header can show the picture without a second
        # request on every page load.
        "avatar_url": avatars.url_for(user.avatar_file),
    }


def _nickname_problem(nickname: str) -> str | None:
    value = nickname.strip()
    if len(value) < NICKNAME_MIN:
        return f"Use at least {NICKNAME_MIN} characters."
    if len(value) > NICKNAME_MAX:
        return f"Use at most {NICKNAME_MAX} characters."
    if not NICKNAME_ALLOWED.match(value):
        return "Use letters, numbers, underscore, dot or hyphen only."
    # Reserved for closed accounts (see profile.delete_account); taking one
    # would also block that account from ever being closed.
    if value.lower().startswith("deleted-"):
        return "That nickname is taken."
    return None


def _normalise_nickname(nickname: str) -> str:
    # NFKC folds the lookalike width variants, so "ｗaldo" cannot sit beside
    # "waldo" as a separate account.
    return unicodedata.normalize("NFKC", nickname.strip())


@router.post("/verification-code")
def send_verification_code(
    payload: SendCodeRequest, request: Request, db: Session = Depends(get_db)
) -> dict:
    """Send something to the address, whatever its state.

    The response is the same either way. A caller cannot learn from it whether
    the address is registered - and neither can they learn it from whether an
    email turns up, because one always does. Which email depends on the account,
    and only the person holding the mailbox ever reads it.
    """
    settings = get_settings()
    email = str(payload.email).strip().lower()

    exists = bool(db.scalar(select(func.count(User.id)).where(User.email == email)) or 0)
    address = throttle.client_address(request)
    _maybe_prune(db)

    try:
        throttle.check(db, throttle.CODES_PER_ADDRESS, address)
        verification.issue(db, email, payload.purpose, account_exists=exists)
    except (throttle.Throttled, verification.RateLimited) as limited:
        raise _too_many(
            limited, "Too many code requests. Wait a moment and try again."
        ) from limited
    except EmailDeliveryError as exc:
        # A provider outage is our problem, and saying so is not a leak -
        # the caller learns nothing about the address from it.
        log.error("verification email failed: %s", exc)
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            "We could not send the email just now. Try again shortly.",
        ) from exc
    # Counted after the send, so a request refused for the per-email limit
    # does not also use up the address's allowance.
    throttle.record(db, throttle.CODES_PER_ADDRESS, address)
    db.commit()

    return {
        "expires_in_seconds": settings.verification_code_ttl_seconds,
        "resend_available_in_seconds": settings.verification_resend_interval_seconds,
        "delivery_configured": settings.email_is_deliverable,
        # So the page can say which sender to look for in a spam folder: a new
        # sending domain's first message to a Gmail inbox often lands there.
        "sender": settings.email_from_address,
    }


@router.post("/signup", status_code=status.HTTP_201_CREATED)
def sign_up(payload: SignUpRequest, db: Session = Depends(get_db)) -> dict:
    nickname = _normalise_nickname(payload.nickname)
    email = str(payload.email).strip().lower()

    problem = _nickname_problem(nickname)
    if problem:
        raise HTTPException(HTTP_422_UNPROCESSABLE, problem)
    problem = password_problem(payload.password, [nickname, email])
    if problem:
        raise HTTPException(HTTP_422_UNPROCESSABLE, problem)

    try:
        verification.verify(db, email, verification.REGISTRATION, payload.verification_code)
    except verification.VerificationError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc

    # Only now, with the address proven, is it safe to say what is taken.
    clash = db.scalar(
        select(User).where(or_(User.email == email, func.lower(User.nickname) == nickname.lower()))
    )
    if clash is not None:
        detail = (
            "That email is already registered."
            if clash.email == email
            else "That nickname is taken."
        )
        raise HTTPException(status.HTTP_409_CONFLICT, detail)

    user = User(email=email, nickname=nickname, password_hash=hash_password(payload.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        # Two sign-ups for the same nickname in the same instant: the check
        # above passed for both, and the unique index caught the second.
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "That nickname is taken.") from exc
    db.refresh(user)
    return {"token": create_access_token(str(user.id), user.token_version), "user": _me(user)}


@router.post("/signin")
def sign_in(payload: SignInRequest, request: Request, db: Session = Depends(get_db)) -> dict:
    email = str(payload.email).strip().lower()
    address = throttle.client_address(request)
    _maybe_prune(db)
    try:
        throttle.check(db, throttle.SIGNIN_PER_ACCOUNT, email)
        throttle.check(db, throttle.SIGNIN_PER_ADDRESS, address)
    except throttle.Throttled as limited:
        raise _too_many(
            limited,
            "Too many sign-in attempts. Wait a few minutes, or reset your password.",
        ) from limited

    user = db.scalar(select(User).where(User.email == email))
    # Always one bcrypt check, account or not - see _NO_ACCOUNT_HASH.
    valid = verify_password(payload.password, user.password_hash if user else _NO_ACCOUNT_HASH)
    if user is None or not valid:
        throttle.record(db, throttle.SIGNIN_PER_ACCOUNT, email)
        throttle.record(db, throttle.SIGNIN_PER_ADDRESS, address)
        db.commit()
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong email or password")
    if not user.is_active:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "This account is suspended")
    throttle.clear(db, throttle.SIGNIN_PER_ACCOUNT, email)
    user.last_login_at = func.now()
    db.commit()
    db.refresh(user)
    return {"token": create_access_token(str(user.id), user.token_version), "user": _me(user)}


@router.post("/password-reset")
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)) -> dict:
    """Set a new password using a code sent to the address.

    Succeeds into a signed-in session, and bumps ``token_version`` so every
    other device is signed out - if the reset was needed because someone else
    had the password, leaving their session alive would defeat the point.
    """
    email = str(payload.email).strip().lower()
    user = db.scalar(select(User).where(User.email == email))

    # Only the email may be checked before the code is. Checking the account's
    # nickname here answered "do not build the password out of your nickname"
    # to anybody who guessed it - which told them the address had an account,
    # and what that account is called.
    problem = password_problem(payload.password, [email])
    if problem:
        raise HTTPException(HTTP_422_UNPROCESSABLE, problem)

    try:
        verification.verify(
            db, email, verification.PASSWORD_RESET, payload.verification_code, consume=False
        )
    except verification.VerificationError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc

    # A valid password-reset code is only ever issued to a registered address,
    # so reaching here without a user means the account was deleted in between.
    if user is None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "That code is not valid")

    # The code is proven, so the nickname rule can be applied - and the code is
    # left unused if it fails, so the person can pick another password with it.
    problem = password_problem(payload.password, [email, user.nickname])
    if problem:
        raise HTTPException(HTTP_422_UNPROCESSABLE, problem)
    try:
        verification.verify(db, email, verification.PASSWORD_RESET, payload.verification_code)
    except verification.VerificationError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc

    user.password_hash = hash_password(payload.password)
    user.token_version += 1
    db.commit()
    db.refresh(user)
    return {
        "token": create_access_token(str(user.id), user.token_version),
        "user": _me(user),
        "other_sessions_signed_out": True,
    }


@router.get("/me")
def me(user: User = Depends(current_user)) -> dict:
    return _me(user)


# --- signing in with Google ------------------------------------------------
#
# The browser leaves for Google and comes back to /callback, which means the
# session token cannot be returned as JSON the way /signin does. It is handed
# over in the URL *fragment* instead: a fragment is never sent to a server, so
# it stays out of our access logs, out of nginx's, and out of any proxy in
# between. The page that receives it strips it from the address bar immediately.


def _unique_nickname(db: Session, preferred: str) -> str:
    """A nickname derived from the Google profile that nobody else holds.

    Falls back to a generated one rather than failing the sign-in: somebody
    whose Google name happens to collide, or is punctuation, should still get an
    account and can rename themselves on their profile afterwards.
    """
    # Nicknames deliberately allow no spaces - the rule exists so one cannot be
    # dressed up to look like another - and a Google profile name is almost
    # always two words. Cleaning it beats discarding it: "Waldo Wen" becomes
    # "WaldoWen", which is still recognisably the person, where a fallback to
    # "student" throws their name away over a space.
    base = re.sub(r"\s+", "", (preferred or "").strip())
    base = "".join(ch for ch in base if NICKNAME_ALLOWED.match(ch))[:NICKNAME_MAX]
    if _nickname_problem(base) is not None:
        base = "student"
    # Every taken nickname that could clash, in one query, rather than a query
    # per numbered candidate. A suffixed candidate may cut the end off the base,
    # so the prefix is shortened to what the longest candidate keeps.
    stem = base[: NICKNAME_MAX - 3].lower()
    pattern = stem.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
    taken = set(
        db.scalars(
            select(func.lower(User.nickname)).where(
                func.lower(User.nickname).like(pattern, escape="\\")
            )
        )
    )
    candidate = base
    for suffix in range(1, 200):
        if candidate.lower() not in taken and _nickname_problem(candidate) is None:
            return candidate
        candidate = f"{base[:NICKNAME_MAX - len(str(suffix))]}{suffix}"
    return f"student{secrets.token_hex(4)}"


def local_path(next_path: str) -> str:
    """Only a path on this site, never somewhere else a link could aim.

    That is the difference between a redirect and an open redirect. Browsers
    read a backslash as a slash, so "/\\evil.example" is "//evil.example": the
    sign-in page already refused it, and this now matches it.
    """
    if (
        next_path.startswith("/")
        and not next_path.startswith(("//", "/\\"))
        and not any(ch in next_path for ch in "\r\n\t")
    ):
        return next_path
    return "/"


def _google_cookie_path() -> str:
    return f"{get_settings().api_prefix}/auth/google"


@router.get("/google")
def google_available() -> dict:
    """Whether to offer the button at all. Issues nothing, so the sign-in page
    can ask on every load without minting a state nobody will use."""
    return {"enabled": google_oauth.is_configured()}


@router.get("/google/start")
def google_start(next: str = "/") -> RedirectResponse:
    """Send the browser to Google, remembering in a cookie that it was this
    browser that asked.

    A redirect rather than a JSON answer, so the cookie is set by a top-level
    navigation to this site and comes back on Google's redirect to the callback
    however the frontend and API are hosted.
    """
    settings = get_settings()
    if not google_oauth.is_configured():
        return RedirectResponse(
            f"{settings.site_url.rstrip('/')}/login?google=unavailable", status_code=303
        )
    safe_next = local_path(next)
    nonce = google_oauth.new_nonce()
    response = RedirectResponse(
        google_oauth.authorize_url(google_oauth.issue_state(nonce, safe_next)),
        status_code=303,
    )
    response.set_cookie(
        google_oauth.NONCE_COOKIE,
        nonce,
        max_age=google_oauth.STATE_TTL_SECONDS,
        path=_google_cookie_path(),
        secure=settings.site_url.startswith("https://"),
        httponly=True,
        # Lax, not Strict: the callback is a cross-site redirect from Google,
        # and Strict would leave the cookie behind on exactly that request.
        samesite="lax",
    )
    return response


@router.get("/google/callback")
def google_callback(
    request: Request,
    state: str = "",
    code: str = "",
    error: str = "",
    db: Session = Depends(get_db),
) -> RedirectResponse:
    """Where Google sends the browser back.

    Every failure lands the person on the sign-in page with a reason rather
    than on a JSON error, because this is a page they arrived at by clicking a
    button, not an API call they made.
    """
    settings = get_settings()
    site = settings.site_url.rstrip("/")

    def done(url: str) -> RedirectResponse:
        response = RedirectResponse(url, status_code=303)
        # One sign-in per nonce, whichever way it ends.
        response.delete_cookie(google_oauth.NONCE_COOKIE, path=_google_cookie_path())
        return response

    def failed(reason: str) -> RedirectResponse:
        return done(f"{site}/login?google={reason}")

    if error or not code:
        # The commonest one by far is the person pressing cancel.
        return failed("cancelled")
    if not google_oauth.is_configured():
        return failed("unavailable")

    try:
        # The state is checked before the code is spent, so a forged or
        # replayed callback never costs a request to Google.
        next_path = google_oauth.read_state(
            state, request.cookies.get(google_oauth.NONCE_COOKIE, "")
        )
        identity = google_oauth.exchange(code)
    except google_oauth.GoogleAuthError as exc:
        log.warning("google sign-in failed: %s", exc)
        return failed("failed")

    if not identity.email_verified:
        # Accounts are matched by address, so an unverified one would be a way
        # into somebody else's account.
        return failed("unverified")

    user = db.scalar(select(User).where(User.email == identity.email))
    if user is None:
        user = User(
            email=identity.email,
            nickname=_unique_nickname(db, identity.name or identity.email.split("@")[0]),
            # Signed in by Google, so there is no password to check. An unusable
            # hash rather than an empty one: /signin compares against this, and
            # it must never match anything a person could type.
            password_hash=hash_password(secrets.token_urlsafe(32)),
            is_active=True,
        )
        db.add(user)
        try:
            db.flush()
        except IntegrityError:
            # Two first sign-ins at once - a double click, two tabs - and the
            # other one created the account a moment ago. Use theirs.
            db.rollback()
            user = db.scalar(select(User).where(User.email == identity.email))
            if user is None:
                return failed("failed")
    if not user.is_active:
        return failed("suspended")

    user.last_login_at = func.now()
    db.commit()
    db.refresh(user)

    token = create_access_token(str(user.id), user.token_version)
    # The fragment, not the query string. See the note above.
    return done(
        f"{site}/auth/google#token={token}&next={urllib.parse.quote(next_path, safe='/')}"
    )
