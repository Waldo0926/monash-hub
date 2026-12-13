"""Read-only CLI summary of recurring zero-result searches and missing-topic feedback.

    python -m app.search.misses_report --days 30 --min-days 2 --limit 30
"""
from __future__ import annotations

import argparse
import json

from app.core.db import SessionLocal
from app.search import popular


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--min-days", type=int, default=2)
    parser.add_argument("--limit", type=int, default=30)
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args()

    with SessionLocal() as db:
        zero = popular.zero_results(db, days=args.days, min_days=args.min_days, limit=args.limit)
        missing = popular.missing_feedback(db, days=args.days, limit=args.limit)

    payload = {
        "days": args.days,
        "min_days": args.min_days,
        "zero_results": zero,
        "missing_feedback": missing,
    }
    if args.as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return

    print(f"Zero-result searches (last {args.days} days, >= {args.min_days} days):")
    if not zero:
        print("  (none)")
    for row in zero:
        print(f"  {row['hits']:>4}  {row['days']}d  {row['label']}")

    print(f"\nMissing-topic feedback (last {args.days} days):")
    if not missing:
        print("  (none)")
    for row in missing:
        print(f"  {row['hits']:>4}  {row['days']}d  {row['term']}")


if __name__ == "__main__":
    main()
