"""The 马莫百科 WeChat bot, asked on behalf of the Ask panel.

The bot answers from the owner's taught Q&A, the 马莫百科 posts and sentences
quoted from official pages, none of which this API holds. It is a separate
service on its own host name, so anything going wrong there (not configured,
down, slow, refusing) comes back as ``None`` and the panel carries on with
this API's own answer.
"""
from __future__ import annotations

import json
import logging
import urllib.error
import urllib.request
from dataclasses import dataclass

from app.core.config import get_settings

log = logging.getLogger(__name__)

USER_AGENT = "MonashHub/1.0 (+https://monashhub.secureview.tech)"


@dataclass(frozen=True)
class BotAnswer:
    route: str
    reply: str | None


def configured() -> bool:
    settings = get_settings()
    return bool(settings.wxbot_url and settings.wxbot_web_secret)


def _post(payload: dict) -> dict | None:
    """One call of the bot's /web/ask. None when it did not give a usable reply."""
    settings = get_settings()
    request = urllib.request.Request(
        settings.wxbot_url.rstrip("/") + "/web/ask",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {settings.wxbot_web_secret}",
            "Content-Type": "application/json",
            "User-Agent": USER_AGENT,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=settings.wxbot_timeout_seconds) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 429:
            return {"route": "rate_limited"}
        log.warning("wechat bot returned HTTP %s", exc.code)
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        log.warning("wechat bot unreachable: %s", exc)
    return None


def ask(
    question: str, visitor: str, forward: bool = False, human: bool = False
) -> BotAnswer | None:
    """With ``forward``, a question the bot cannot answer is passed to the owner.
    With ``human``, the reader asked for the owner and nothing is looked up."""
    if not configured():
        return None
    payload: dict[str, object] = {"question": question, "visitor": visitor}
    if forward:
        payload["forward"] = True
    if human:
        payload["human"] = True
    body = _post(payload)
    if body is None:
        return None
    route = body.get("route")
    reply = body.get("reply")
    if not isinstance(route, str):
        return None
    return BotAnswer(route, reply if isinstance(reply, str) and reply.strip() else None)


def replies(visitor: str) -> list[dict] | None:
    """What the owner has written back to this visitor, oldest first."""
    if not configured():
        return None
    body = _post({"replies": True, "visitor": visitor})
    found = body.get("replies") if body else None
    if not isinstance(found, list):
        return None
    return [
        {"at": item["at"], "text": item["text"]}
        for item in found
        if isinstance(item, dict)
        and isinstance(item.get("at"), (int, float))
        and isinstance(item.get("text"), str)
    ]
