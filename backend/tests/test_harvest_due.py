"""The server says which pages a harvest on another machine should read."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

from crawler.official.due import due_slugs
from crawler.official.seeds import Seed

NOW = datetime(2026, 10, 28, tzinfo=UTC)


def _seed(slug, host="www.monash.edu.my", **kwargs):
    return Seed(slug=slug, url=f"https://{host}/{slug}", title=slug, category="admin",
                tags=(), **kwargs)


def _page(**kwargs):
    defaults = {"status": "ok", "fetch_error": None, "refresh_tier": "stable",
                "last_checked": NOW - timedelta(days=1)}
    return SimpleNamespace(**(defaults | kwargs))


def test_only_due_pages_on_the_host_are_asked_for():
    seeds = [
        _seed("fresh"),
        _seed("old", tier="dynamic"),
        _seed("refused"),
        _seed("never-read"),
        _seed("behind-sign-in", sign_in="the student portal"),
        _seed("other-site", host="www.monash.edu"),
    ]
    pages = {
        "https://www.monash.edu.my/fresh": _page(),
        "https://www.monash.edu.my/old": _page(refresh_tier="dynamic",
                                               last_checked=NOW - timedelta(days=8)),
        "https://www.monash.edu.my/refused": _page(fetch_error="robots.txt unavailable"),
        "https://www.monash.edu/other-site": _page(fetch_error="HTTP 403"),
    }
    assert due_slugs(seeds, pages, "www.monash.edu.my", now=NOW) == [
        "old", "refused", "never-read"]


def test_nothing_due_is_an_empty_list():
    # The relay skips the host then; an empty --slugs would read every page.
    seeds = [_seed("fresh")]
    pages = {"https://www.monash.edu.my/fresh": _page()}
    assert due_slugs(seeds, pages, "www.monash.edu.my", now=NOW) == []


def test_dynamic_and_medium_pages_wait_a_week():
    from crawler.sync.refresh import is_due

    for tier in ("dynamic", "medium"):
        assert not is_due(_page(refresh_tier=tier, last_checked=NOW - timedelta(days=6)), now=NOW)
        assert is_due(_page(refresh_tier=tier, last_checked=NOW - timedelta(days=7)), now=NOW)


def test_pages_an_answer_or_feature_is_built_on_are_read_every_day():
    """2026-12-17: Monash announced free ceremonies on the graduations page, and
    the answers built on it waited up to a week for the page to be read again."""
    from crawler.sync.refresh import DAILY_PAGES, is_due

    assert {"graduations-conferral", "malaysia-graduations", "graduations", "census-dates"} <= DAILY_PAGES
    yesterday = NOW - timedelta(hours=21)
    assert is_due(_page(slug="graduations-conferral", refresh_tier="medium",
                        last_checked=yesterday), now=NOW)
    assert is_due(_page(slug="malaysia-ugfees", refresh_tier="stable",
                        last_checked=yesterday), now=NOW)
    assert not is_due(_page(slug="graduations", last_checked=NOW - timedelta(hours=19)), now=NOW)
    # Every other page keeps its tier.
    assert not is_due(_page(slug="some-policy", refresh_tier="medium",
                            last_checked=yesterday), now=NOW)


def test_a_capped_host_gets_the_important_pages_and_the_oldest_stable_ones():
    """2026-12-02: www.monash.edu.my refused the harvest after 85 of 1,466 due
    pages. Capped, a run asks for the fee pages, then the dynamic and medium
    tiers, then the stable pages longest since their last read."""
    seeds = [
        _seed("stable-recent", tier="stable"),
        _seed("stable-oldest", tier="stable"),
        _seed("medium", tier="medium"),
        _seed("malaysia-ugfees", tier="dynamic"),
        _seed("dynamic", tier="dynamic"),
        _seed("stable-never", tier="stable"),
    ]
    old = NOW - timedelta(days=30)
    pages = {
        "https://www.monash.edu.my/stable-recent": _page(last_checked=NOW - timedelta(days=15)),
        "https://www.monash.edu.my/stable-oldest": _page(last_checked=old - timedelta(days=60)),
        "https://www.monash.edu.my/medium": _page(refresh_tier="medium", last_checked=old),
        "https://www.monash.edu.my/malaysia-ugfees": _page(refresh_tier="dynamic", last_checked=old),
        "https://www.monash.edu.my/dynamic": _page(refresh_tier="dynamic", last_checked=old),
    }
    assert due_slugs(seeds, pages, "www.monash.edu.my", now=NOW, limit=5) == [
        "malaysia-ugfees", "dynamic", "medium", "stable-never", "stable-oldest"]
    # Under the cap, or without one, nothing is dropped and the order is the list's.
    assert len(due_slugs(seeds, pages, "www.monash.edu.my", now=NOW, limit=50)) == 6
    assert due_slugs(seeds, pages, "www.monash.edu.my", now=NOW)[0] == "stable-recent"


def test_only_the_host_that_refused_is_capped():
    from crawler.official.due import HOST_LIMITS

    assert set(HOST_LIMITS) == {"www.monash.edu.my"}
