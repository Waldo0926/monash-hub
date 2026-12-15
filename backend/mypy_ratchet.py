#!/usr/bin/env python3
"""Run mypy and fail only on type errors that are new.

The code base had type errors before mypy was added to CI. Fixing them all at
once would mean one huge change, so the ones that were there are counted per
file and error code in mypy-baseline.json, and CI fails when any count goes up
or a new file or code appears. Line numbers are left out on purpose: editing a
file moves its errors around without making them new.

    python mypy_ratchet.py            # check, as CI does
    python mypy_ratchet.py --update   # write the current counts as the new baseline

Run --update after fixing errors so the counts can only go down from there.
Any arguments after -- are passed to mypy.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASELINE = HERE / "mypy-baseline.json"
ERROR = re.compile(r"^(?P<file>[^:]+):\d+(?::\d+)?: error: .*\[(?P<code>[a-z0-9-]+)\]$")


def current(extra: list[str]) -> tuple[Counter[str], str]:
    proc = subprocess.run([sys.executable, "-m", "mypy", "--no-pretty", *extra],
                          cwd=HERE, capture_output=True, text=True)
    if proc.returncode not in (0, 1):            # 2 means mypy itself failed
        sys.stdout.write(proc.stdout + proc.stderr)
        raise SystemExit(proc.returncode)
    counts: Counter[str] = Counter()
    for line in proc.stdout.splitlines():
        m = ERROR.match(line)
        if m:
            counts[f"{Path(m['file']).as_posix()} [{m['code']}]"] += 1
    return counts, proc.stdout


def main(argv: list[str]) -> int:
    update = "--update" in argv
    extra = argv[argv.index("--") + 1:] if "--" in argv else []
    now, output = current(extra)
    if update:
        text = json.dumps(dict(sorted(now.items())), indent=2) + "\n"
        BASELINE.write_text(text, encoding="utf-8")
        print(f"baseline written: {sum(now.values())} known errors in {len(now)} groups")
        return 0
    before: Counter[str] = Counter()
    if BASELINE.exists():
        before = Counter(json.loads(BASELINE.read_text(encoding="utf-8")))
    worse = {key: (before[key], n) for key, n in now.items() if n > before[key]}
    better = sum(max(0, before[key] - now[key]) for key in before)
    if worse:
        print(output)
        print("New type errors (file [code]: baseline -> now):")
        for key, (old, new) in sorted(worse.items()):
            print(f"  {key}: {old} -> {new}")
        return 1
    print(f"OK: {sum(now.values())} known type errors, none new.")
    if better:
        print(f"{better} fewer than the baseline. "
              "Run `python mypy_ratchet.py --update` to lock that in.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
