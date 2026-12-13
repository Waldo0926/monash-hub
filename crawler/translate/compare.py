"""Put two chat models side by side on the site's own text before switching.

    python -m crawler.translate.compare --models glm-4.5-flash,glm-4-flash \\
        --locale zh --sample 20 --out /out/compare-zh.md --json-out /out/compare-zh.json

Takes paragraphs from stored official pages (Monash Malaysia first, since
that is who reads the site), runs each through the full pipeline (glossary,
masking, the reply checks) once per model, and writes a Markdown table with
optional JSON metrics and baseline deltas for human review.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import time
from pathlib import Path
from typing import Any

from app.core.db import SessionLocal
from app.models.knowledge import OfficialPage
from sqlalchemy import select

from crawler.translate import llm
from crawler.translate.engine import Translator, quieten


def paragraphs(sample: int, seed: int) -> list[str]:
    """Paragraphs of 80 to 600 characters, Malaysia's pages first."""
    with SessionLocal() as db:
        pages = db.execute(
            select(OfficialPage.applies_to, OfficialPage.clean_text)
            .where(OfficialPage.status == "ok", OfficialPage.clean_text.is_not(None))
        ).all()
    pages.sort(key=lambda row: row[0] != "malaysia")
    found = [p.strip() for _, text in pages for p in text.split("\n\n")
             if 80 <= len(p.strip()) <= 600]
    rng = random.Random(seed)
    head = found[: max(sample * 5, 50)]
    return rng.sample(head, min(sample, len(head)))


def run(model: str, locale: str, texts: list[str]) -> list[tuple[str, float]]:
    translator = Translator(locale, engine="llm", workers=1)
    base = translator._translate
    translator._translate = llm.LLMModel(locale, url=base.url.removesuffix("/chat/completions"),
                                         key=base._key, model=model)
    results = []
    for text in texts:
        started = time.monotonic()
        try:
            result = translator.text(text) or "(kept in English)"
        except Exception as exc:
            result = f"(failed: {exc})"
        results.append((result, time.monotonic() - started))
    return results


def _cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", "<br>")


def _percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, math.ceil((pct / 100.0) * len(ordered)) - 1))
    return round(ordered[idx], 4)


def summarize_model(rows: list[tuple[str, float]]) -> dict[str, Any]:
    latencies = [float(t) for _, t in rows]
    failed = sum(1 for r, _ in rows if r.startswith("(failed"))
    kept_english = sum(1 for r, _ in rows if r == "(kept in English)")
    return {
        "count": len(rows),
        "translated": len(rows) - failed - kept_english,
        "kept_english": kept_english,
        "failed": failed,
        "total_s": round(sum(latencies), 3),
        "p50_s": _percentile(latencies, 50),
        "p95_s": _percentile(latencies, 95),
    }


def build_report(
    models: list[str],
    locale: str,
    texts: list[str],
    columns: dict[str, list[tuple[str, float]]],
    *,
    seed: int = 1,
    baseline: dict[str, Any] | None = None,
) -> dict[str, Any]:
    base_models = (baseline or {}).get("models", {})
    model_stats: dict[str, dict[str, Any]] = {}
    for model in models:
        stats = summarize_model(columns[model])
        if model in base_models and isinstance(base_models[model], dict):
            prev = base_models[model]
            stats["baseline_delta"] = {
                "failed_delta": stats["failed"] - int(prev.get("failed", 0)),
                "kept_english_delta": stats["kept_english"] - int(prev.get("kept_english", 0)),
                "p50_s_delta": round(stats["p50_s"] - float(prev.get("p50_s", 0.0)), 4),
            }
        model_stats[model] = stats

    rows = [
        {
            "index": i,
            "source": text,
            "outputs": {
                m: {"text": columns[m][i][0], "seconds": round(float(columns[m][i][1]), 4)}
                for m in models
            },
        }
        for i, text in enumerate(texts)
    ]
    return {
        "locale": locale,
        "seed": seed,
        "sample": len(texts),
        "models": model_stats,
        "rows": rows,
    }


def render_markdown(report: dict[str, Any]) -> str:
    models = list(report["models"].keys())
    lines = [f"# {report['locale']}: {' vs '.join(models)}", ""]
    for model, stats in report["models"].items():
        line = (
            f"- {model}: {stats['total_s']:.1f}s for {stats['count']} paragraphs "
            f"(P50 {stats['p50_s']:.3f}s, P95 {stats['p95_s']:.3f}s), "
            f"{stats['failed']} failed, {stats['kept_english']} kept in English"
        )
        if "baseline_delta" in stats:
            d = stats["baseline_delta"]
            line += (
                f" [vs baseline: failed {d['failed_delta']:+d}, "
                f"kept {d['kept_english_delta']:+d}, P50 {d['p50_s_delta']:+.3f}s]"
            )
        lines.append(line)

    lines += ["", "| English | " + " | ".join(models) + " |",
              "|---|" + "---|" * len(models)]
    for row in report["rows"]:
        cells = [_cell(row["outputs"][m]["text"]) for m in models]
        lines.append(f"| {_cell(row['source'])} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--models", required=True, help="comma separated model names")
    parser.add_argument("--locale", default="zh")
    parser.add_argument("--sample", type=int, default=20)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--out", required=True)
    parser.add_argument("--json-out", help="optional machine-readable JSON report path")
    parser.add_argument("--baseline", help="optional prior JSON report path for delta comparison")
    args = parser.parse_args()
    quieten()

    baseline_data = None
    if args.baseline:
        baseline_data = json.loads(Path(args.baseline).read_text(encoding="utf-8"))

    models = [m.strip() for m in args.models.split(",") if m.strip()]
    texts = paragraphs(args.sample, args.seed)
    columns = {model: run(model, args.locale, texts) for model in models}
    report = build_report(
        models, args.locale, texts, columns, seed=args.seed, baseline=baseline_data
    )
    md = render_markdown(report)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(md, encoding="utf-8")

    if args.json_out:
        json_path = Path(args.json_out)
        json_path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        json_path.write_text(payload, encoding="utf-8")

    print("\n".join(md.splitlines()[: len(models) + 2]))


if __name__ == "__main__":
    main()
