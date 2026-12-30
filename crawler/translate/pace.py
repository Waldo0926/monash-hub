"""When a run on our own GPU may work, when it waits, and when it stops.

The scheduled passes use a model on a workstation that also renders video and
answers questions. Two things follow that a hosted model never needed:

* The model goes away on purpose. A render stops the model server to have the
  card to itself, so "connection refused" means wait, not fail. Without this the
  engine would record every string of that hour as untranslatable.
* The night ends. A run that is out of time stops between targets, and the next
  night carries on from there, because a finished target is skipped.

Turned on by ``TRANSLATE_LOCAL_GPU=1``. The address is TRANSLATE_LLM_URL, which
has to be an Ollama server: its ``/api/ps`` answers without loading a model.
"""
from __future__ import annotations

import json
import logging
import time
import urllib.request
from http.client import HTTPException

from crawler.translate.errors import OutOfTime

log = logging.getLogger("crawler.translate")

WAIT_SECONDS = 300.0
#: How long one good answer from ``/api/ps`` is trusted.
RECHECK_SECONDS = 20.0


class Pace:
    def __init__(self, *, url: str = "", minutes: float = 0,
                 opener=urllib.request.urlopen, sleep=time.sleep, clock=time.monotonic) -> None:
        # The chat address ends in /v1, Ollama's own calls sit beside it.
        self._root = url.rstrip("/").removesuffix("/v1") if url else ""
        self._open = opener
        self._sleep = sleep
        self._clock = clock
        self._deadline = clock() + minutes * 60 if minutes else None
        self._checked: float | None = None
        #: Whether the model was ever available. A night without it is worth a mail.
        self.was_ready = not self._root

    def wait(self, *, recheck: bool = False) -> bool:
        """Return once work may go on, and whether that took any waiting."""
        waited = False
        while True:
            now = self._clock()
            if self._deadline is not None and now >= self._deadline:
                raise OutOfTime("the time for this run is over")
            fresh = self._checked is not None and now - self._checked < RECHECK_SECONDS
            if not self._root or (fresh and not recheck and not waited):
                return waited
            if self._ready():
                self._checked = self._clock()
                self.was_ready = True
                return waited
            if not waited:
                log.info("the local model is not available, waiting for it")
            waited = True
            pause = WAIT_SECONDS
            if self._deadline is not None:
                pause = min(pause, max(self._deadline - now, 1.0))
            self._sleep(pause)

    def _ready(self) -> bool:
        # Only whether the server answers. Ollama 0.40 also says here how much of
        # a model is on the card, but for gemma4:26b it reported 0.95 of 1.28 GB
        # while the card held 18 GB, so that number decides nothing.
        try:
            with self._open(urllib.request.Request(self._root + "/api/ps"), timeout=15) as reply:
                json.load(reply)
        except (OSError, HTTPException, ValueError):
            return False
        return True
