"""Put back translations saved in an older database backup.

    python -m crawler.translate.restore rows.jsonl            # says what it would do
    python -m crawler.translate.restore rows.jsonl --apply

One JSON object a line: locale, target_type, target_key, translator, strings.
They come from ``content_translations`` in the backup, machine rows only.

Only machine rows of the same target are touched, never a person's. A saved
sentence replaces the stored one. Sentences the backup does not have keep what
they have now and are marked as another engine's, so the next ``--upgrade`` pass
translates exactly those.
"""
from __future__ import annotations

import argparse
import json
from collections.abc import Iterable

from app.core.db import SessionLocal
from app.models.translation import MACHINE, ContentTranslation
from sqlalchemy import select

from crawler.translate.engine import stored_ok
from crawler.translate.run import string_id


def restore(db, rows: Iterable[dict], *, translator: str) -> dict[str, int]:
    counts = {"restored": 0, "strings": 0, "already": 0, "missing": 0, "other": 0}
    for saved in rows:
        if saved["translator"] != translator:
            counts["other"] += 1
            continue
        row = db.scalar(
            select(ContentTranslation).where(
                ContentTranslation.locale == saved["locale"],
                ContentTranslation.target_type == saved["target_type"],
                ContentTranslation.target_key == saved["target_key"],
                ContentTranslation.field == "content",
                ContentTranslation.provenance == MACHINE,
            )
        )
        if row is None:
            # The page is gone, or a pass will translate it from scratch.
            counts["missing"] += 1
            continue
        if row.translator == translator:
            counts["already"] += 1
            continue
        good = {k: v for k, v in (saved["strings"] or {}).items() if v and stored_ok(k, v)}
        if not good:
            counts["missing"] += 1
            continue
        current = (row.data or {}).get("strings") or {}
        data: dict = {"strings": {**current, **good}}
        if others := sorted(string_id(key) for key in current if key not in good):
            data["others"] = others
        row.data = data
        row.translator = translator
        # Not up to date with any English until a pass has looked at it.
        row.source_hash = None
        counts["restored"] += 1
        counts["strings"] += len(good)
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description="Restore saved machine translations")
    parser.add_argument("file")
    parser.add_argument("--translator", default="machine:llm:gemma4:26b+glossary")
    parser.add_argument("--apply", action="store_true", help="write; without it nothing changes")
    args = parser.parse_args()
    with SessionLocal() as db, open(args.file, encoding="utf-8") as lines:
        counts = restore(db, (json.loads(line) for line in lines if line.strip()),
                         translator=args.translator)
        if args.apply:
            db.commit()
        else:
            db.rollback()
    print(("applied" if args.apply else "dry run"), counts)


if __name__ == "__main__":
    main()
