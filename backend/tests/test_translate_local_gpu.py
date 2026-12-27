"""Translating on our own GPU: waiting, stopping, and not losing better work."""
from __future__ import annotations

import io
import json
import urllib.error

import pytest
from app.models.translation import MACHINE, UNIT, ContentTranslation

from crawler.translate import run
from crawler.translate.errors import OutOfTime
from crawler.translate.llm import LLMModel
from crawler.translate.pace import Pace
from crawler.translate.restore import restore

GEMMA = "machine:llm:gemma4:26b+glossary"
URL = "http://gpu:11439/v1"


class Server:
    """Answers each request with the next item: a dict, or an error to raise."""

    def __init__(self, *answers):
        self.answers = list(answers)
        self.paths: list[str] = []

    def __call__(self, request, timeout=None):
        self.paths.append(request.full_url.removeprefix("http://gpu:11439"))
        answer = self.answers.pop(0)
        if isinstance(answer, BaseException):
            raise answer
        return io.BytesIO(json.dumps(answer).encode())


class Clock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds


def ps(on_gpu=100):
    return {"models": [{"name": "gemma4:26b", "size": 100, "size_vram": on_gpu}]}


def pace(server, clock, minutes=0):
    return Pace(url=URL, model="gemma4:26b", minutes=minutes,
                opener=server, sleep=clock.sleep, clock=clock)


REFUSED = urllib.error.URLError("connection refused")
REPLY = {"choices": [{"message": {"content": "你好"}}]}


def test_waits_until_the_render_is_over():
    clock = Clock()
    assert pace(Server(REFUSED, REFUSED, {"models": []}), clock).wait()
    assert clock.now == 600


def test_a_model_pushed_off_the_gpu_is_unloaded():
    server = Server(ps(on_gpu=40), {}, {"models": []})
    assert pace(server, Clock()).wait()
    assert server.paths == ["/api/ps", "/api/generate", "/api/ps"]


def test_stops_when_the_night_is_over():
    clock = Clock()
    waiting = pace(Server(*[REFUSED] * 5), clock, minutes=12)
    with pytest.raises(OutOfTime):
        waiting.wait()
    assert clock.now == 720 and not waiting.was_ready


def test_without_a_local_gpu_nothing_is_asked():
    assert not Pace().wait(recheck=True)


def test_a_render_in_the_middle_does_not_lose_the_sentence():
    clock = Clock()
    gate = pace(Server(REFUSED, {"models": []}), clock)
    chat = Server(REFUSED, REPLY)
    model = LLMModel("zh", url=URL, key="ollama", model="gemma4:26b",
                     opener=chat, sleep=clock.sleep, pace=gate)
    assert model("hello") == "你好"
    assert model._failures == 0


def test_a_server_that_is_up_but_failing_still_gives_up():
    clock = Clock()
    gate = pace(Server(*[ps()] * 4), clock)
    model = LLMModel("zh", url=URL, key="ollama", model="gemma4:26b",
                     opener=Server(*[TimeoutError()] * 4), sleep=clock.sleep, pace=gate)
    with pytest.raises(RuntimeError):
        model("hello")


def test_the_offline_model_leaves_a_chat_models_work_alone(monkeypatch):
    meta = ("hash", None, GEMMA)
    monkeypatch.setattr(run, "TRANSLATOR_NAME", run.OFFLINE)
    assert run._keep(meta)
    assert not run._keep(("hash", None, run.OFFLINE)) and not run._keep(None)
    monkeypatch.setattr(run, "ALLOW_DOWNGRADE", True)
    assert not run._keep(meta)
    monkeypatch.setattr(run, "ALLOW_DOWNGRADE", False)
    monkeypatch.setattr(run, "TRANSLATOR_NAME", GEMMA)
    assert not run._keep(("hash", None, "machine:llm:glm-4.5-flash+glossary"))


def _unit(db, translator, strings):
    row = ContentTranslation(
        locale="zh", target_type=UNIT, target_key="FIT2102", field="content",
        provenance=MACHINE, translator=translator, source_hash="h", data={"strings": strings},
    )
    db.add(row)
    db.commit()
    return row


def test_sentences_of_another_engine_are_remembered(db, monkeypatch):
    monkeypatch.setattr(run, "TRANSLATOR_NAME", GEMMA)
    _unit(db, run.OFFLINE, {"a": "旧甲", "b": "旧乙", "c": "旧丙"})
    for source in ("a", "b"):
        run.store(db, locale="zh", target_type=UNIT, target_key="FIT2102",
                  strings={source: "新"}, source_hash="h")
        db.commit()
    assert run._stored_strings(db, "zh", UNIT, "FIT2102") == {"a": "新", "b": "新", "c": "旧丙"}
    assert run._stored_strings(db, "zh", UNIT, "FIT2102", own=True) == {"a": "新", "b": "新"}


def test_restore_puts_saved_sentences_back_and_marks_the_rest(db):
    row = _unit(db, run.OFFLINE, {"a": "差甲", "new": "差新"})
    saved = {"locale": "zh", "target_type": UNIT, "target_key": "FIT2102",
             "translator": GEMMA, "strings": {"a": "好甲"}}
    rows = [saved, {**saved, "target_key": "GONE1"}, {**saved, "translator": "machine:x"}]
    counts = restore(db, rows, translator=GEMMA)
    db.commit()
    db.refresh(row)
    assert (counts["restored"], counts["missing"], counts["other"]) == (1, 1, 1)
    assert row.data["strings"] == {"a": "好甲", "new": "差新"}
    assert row.translator == GEMMA and row.source_hash is None
    assert run._stored_strings(db, "zh", UNIT, "FIT2102", own=True) == {"a": "好甲"}
    assert restore(db, [saved], translator=GEMMA)["already"] == 1


def test_restore_never_touches_a_persons_translation(db):
    row = _unit(db, "waldo", {"a": "人工"})
    row.provenance = "human"
    db.commit()
    saved = {"locale": "zh", "target_type": UNIT, "target_key": "FIT2102",
             "translator": GEMMA, "strings": {"a": "好甲"}}
    assert restore(db, [saved], translator=GEMMA)["missing"] == 1
    db.refresh(row)
    assert row.data["strings"] == {"a": "人工"}
