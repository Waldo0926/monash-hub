"""Which check left a sentence in English, and what the model had written.

    python -m crawler.translate.rejected
    python -m crawler.translate.rejected --check refusal --target NUR2226

Read only. ``crawler.translate.run`` writes the record next to the
translations, in ``data["rejected"]``, and takes a sentence out again when its
translation gets through.
"""
from __future__ import annotations

import argparse
from collections import Counter
from collections.abc import Iterator

from app.core.db import SessionLocal
from app.models.translation import MACHINE, ContentTranslation
from sqlalchemy import select


def rejected(db, *, locale: str = "zh", check: str = "", target: str = "") -> Iterator[dict]:
    """One dictionary per recorded sentence, in target order."""
    query = select(
        ContentTranslation.target_type, ContentTranslation.target_key, ContentTranslation.data
    ).where(
        ContentTranslation.locale == locale,
        ContentTranslation.field == "content",
        ContentTranslation.provenance == MACHINE,
    ).order_by(ContentTranslation.target_type, ContentTranslation.target_key)
    if target:
        query = query.where(ContentTranslation.target_key == target)
    for target_type, target_key, data in db.execute(query):
        for key, entry in ((data or {}).get("rejected") or {}).items():
            if check and not any(check in name for name in entry["checks"]):
                continue
            tries = ((data or {}).get("failed") or {}).get(key, 0)
            yield {"target_type": target_type, "target_key": target_key, "tries": tries, **entry}


def main() -> None:
    parser = argparse.ArgumentParser(description="Sentences whose translation was turned down")
    parser.add_argument("--locale", default="zh")
    parser.add_argument("--check", default="", help="only this check, e.g. refusal")
    parser.add_argument("--target", default="", help="only this unit code, page slug or course")
    args = parser.parse_args()
    counts: Counter[str] = Counter()
    with SessionLocal() as db:
        for row in rejected(db, locale=args.locale, check=args.check, target=args.target):
            counts[row["checks"][-1]] += 1
            print(f"{row['target_type']} {row['target_key']}, tries {row['tries']}: "
                  f"{' > '.join(row['checks'])}")
            print(f"  en: {row['source']}")
            print(f"  zh: {row['reply'] or '-'}")
    print(f"{sum(counts.values())} in all: {dict(counts.most_common())}")


if __name__ == "__main__":
    main()
