"""The nginx sites must not log query strings: a search is /search?q=..., next to an IP address."""
from __future__ import annotations

import re
from pathlib import Path

import pytest

NGINX = Path(__file__).resolve().parents[2] / "deployment" / "nginx"
SITES = ["monash-hub.conf", "monashhub-local-cn.conf", "mumguide.cn.https.conf.template"]


def _servers(text: str) -> list[str]:
    return re.split(r"(?m)^server \{", text)[1:]


@pytest.mark.parametrize("name", SITES)
def test_every_server_sets_its_own_access_log_without_queries(name):
    """A server with no access_log of its own falls back to nginx's default, queries included."""
    for server in _servers((NGINX / name).read_text(encoding="utf-8")):
        logs = re.findall(r"(?m)^    access_log\s+([^;]+);", server)
        assert len(logs) == 1, f"{name}: {logs}"
        assert logs[0] == "off" or logs[0].endswith(" monashhub_no_query"), logs[0]


def test_the_log_format_uses_no_variable_that_carries_a_query():
    text = (NGINX / "monash-hub-log.conf").read_text(encoding="utf-8")
    fields = text[text.index("log_format monashhub_no_query"):]
    used = set(re.findall(r"\$(\w+)", fields))
    assert not used & {"request", "request_uri", "args", "query_string", "http_referer"}
    # What the daily visitor counts read, in the order of nginx's combined format.
    order = ["remote_addr", "time_local", "request_method", "monashhub_log_uri", "status", "http_user_agent"]
    assert [f for f in re.findall(r"\$(\w+)", fields) if f in order] == order
