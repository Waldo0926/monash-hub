"""Fault-injection tests for Handbook discovery, pure parsers, official fetcher, and LLM translation."""
from __future__ import annotations

import io
import json
import urllib.error

import httpx
import pytest
from app.handbook.parser import ParseError, parse_unit_page
from app.knowledge.glossary import facts_kept

from crawler.handbook import discover
from crawler.official.fetch import HTTP_TRANSPORT, OfficialFetcher
from crawler.throttling.limiter import RateLimit, Throttle
from crawler.translate.errors import Blocked
from crawler.translate.llm import LLMModel, acceptable_reply


def _instant(max_attempts: int = 3) -> Throttle:
    limit = RateLimit(min_interval=0, jitter=0, backoff_base=0, backoff_max=0, max_attempts=max_attempts)
    throttle = Throttle(limit)
    throttle.backoff = lambda attempt, at_least=0.0: None
    return throttle


@pytest.mark.parametrize(
    "fault",
    [
        httpx.ReadTimeout("timed out"),
        httpx.RemoteProtocolError("peer closed connection"),
        httpx.ConnectError("dns failure"),
    ],
)
def test_discovery_retries_and_raises_cleanly_on_network_faults(fault: Exception) -> None:
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        raise fault

    transport = httpx.MockTransport(handler)
    with pytest.raises(discover.DiscoveryError, match="after 3 attempts"):
        discover._discover(2026, "units", _instant(3), transport=transport)
    assert calls == 3


def test_discovery_recovers_after_transient_timeout_and_429() -> None:
    attempts = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            raise httpx.ReadTimeout("slow")
        if attempts == 2:
            return httpx.Response(429, headers={"Retry-After": "1"})
        return httpx.Response(
            200,
            json={"data": {"total": 1, "results": [{"uri": "/2026/units/FIT2102", "code": "FIT2102"}]}},
        )

    codes = discover._discover(2026, "units", _instant(4), transport=httpx.MockTransport(handler))
    assert codes == ["FIT2102"]
    assert attempts == 3


@pytest.mark.parametrize(
    "html",
    [
        "",
        "<html><body>No Next payload</body></html>",
        '<html><script id="__NEXT_DATA__">{truncated json</script></html>',
        '<html><script id="__NEXT_DATA__">[1, 2, 3]</script></html>',
        '<html><script id="__NEXT_DATA__">{"props":{"pageProps":{"pageContent":{"unit_code":"FIT2102","implementation_year":2025}}}}</script></html>',
    ],
)
def test_pure_unit_parser_fails_explicitly_on_corrupt_or_mismatched_html(html: str) -> None:
    with pytest.raises(ParseError):
        parse_unit_page(html, "https://handbook.monash.edu/2026/units/FIT2102")


def test_official_fetcher_pauses_host_on_429_and_recovers_other_hosts() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("robots.txt"):
            return httpx.Response(200, text="User-agent: *\nAllow: /\n")
        if request.url.host == "a.monash.invalid":
            return httpx.Response(429, headers={"Retry-After": "2"})
        return httpx.Response(200, headers={"content-type": "text/html"}, text="<html><body><p>OK</p></body></html>")

    client = httpx.Client(transport=httpx.MockTransport(handler))
    fetcher = OfficialFetcher(throttle=_instant(1), transport=HTTP_TRANSPORT)
    fetcher._client = client
    r1 = fetcher.fetch("https://a.monash.invalid/page1")
    r2 = fetcher.fetch("https://a.monash.invalid/page2")
    r_other = fetcher.fetch("https://b.monash.invalid/page1")

    assert r1.status == 429
    assert r2.deferred
    assert r_other.ok


@pytest.mark.parametrize(
    "bad_bytes",
    [
        b"{truncated json",
        json.dumps({"choices": []}).encode(),
    ],
)
def test_llm_translator_rejects_corrupt_replies_without_saving_garbage(bad_bytes: bytes) -> None:
    def opener(request, timeout=0):
        return io.BytesIO(bad_bytes)

    model = LLMModel(
        "zh",
        url="https://api.invalid",
        key="KEY",
        model="glm-4.5-flash",
        opener=opener,
        sleep=lambda _s: None,
    )
    with pytest.raises((ValueError, KeyError, IndexError, RuntimeError)):
        model("Apply before the census date.")


def test_llm_translator_refusal_is_caught_by_quality_gates() -> None:
    def opener(request, timeout=0):
        return io.BytesIO(
            json.dumps({"choices": [{"message": {"content": "很抱歉，我无法为您翻译"}}]}).encode()
        )

    model = LLMModel(
        "zh",
        url="https://api.invalid",
        key="KEY",
        model="glm-4.5-flash",
        opener=opener,
        sleep=lambda _s: None,
    )
    src = "Apply before the census date."
    reply = model(src)
    assert not (facts_kept(src, reply) and acceptable_reply(src, reply))


def test_llm_translator_blocks_on_401_immediately() -> None:
    def opener(request, timeout=0):
        raise urllib.error.HTTPError("https://api.invalid", 401, "Unauthorized", {}, None)

    model = LLMModel(
        "zh",
        url="https://api.invalid",
        key="BADKEY",
        model="glm-4.5-flash",
        opener=opener,
        sleep=lambda _s: None,
    )
    with pytest.raises(Blocked):
        model("Apply before the census date.")
