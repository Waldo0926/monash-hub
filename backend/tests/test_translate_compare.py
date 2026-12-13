"""Tests for JSON + Markdown report and baseline delta output in crawler.translate.compare."""
from __future__ import annotations

import json
import sys
import types

# Avoid pulling live DB / SQLAlchemy engine dependencies into pure report-builder unit tests.
if "app.core.db" not in sys.modules:
    db_mod = types.ModuleType("app.core.db")
    db_mod.SessionLocal = object
    sys.modules["app.core.db"] = db_mod
if "app.models.knowledge" not in sys.modules:
    know_mod = types.ModuleType("app.models.knowledge")
    know_mod.OfficialPage = object
    sys.modules["app.models.knowledge"] = know_mod

from crawler.translate import compare


def test_summarize_model_and_build_report_with_baseline_delta():
    texts = ["First paragraph.", "Second paragraph.", "Third paragraph."]
    columns = {
        "m1": [("第一段。", 0.2), ("(kept in English)", 0.1), ("(failed: timeout)", 0.5)],
        "m2": [("第一段改。", 0.1), ("第二段。", 0.3), ("第三段。", 0.2)],
    }
    baseline = {
        "models": {
            "m1": {"failed": 2, "kept_english": 0, "p50_s": 0.4},
        }
    }
    report = compare.build_report(["m1", "m2"], "zh", texts, columns, seed=7, baseline=baseline)

    m1 = report["models"]["m1"]
    assert m1["count"] == 3 and m1["translated"] == 1
    assert m1["kept_english"] == 1 and m1["failed"] == 1
    assert m1["p50_s"] == 0.2 and m1["p95_s"] == 0.5
    assert m1["baseline_delta"] == {"failed_delta": -1, "kept_english_delta": 1, "p50_s_delta": -0.2}
    assert "baseline_delta" not in report["models"]["m2"]

    md = compare.render_markdown(report)
    assert "P50 0.200s, P95 0.500s" in md
    assert "vs baseline: failed -1, kept +1, P50 -0.200s" in md
    assert "| First paragraph. | 第一段。 | 第一段改。 |" in md


def test_compare_main_writes_markdown_json_and_reads_baseline(tmp_path, monkeypatch):
    baseline_path = tmp_path / "base.json"
    baseline_path.write_text(json.dumps({"models": {"m1": {"failed": 1, "kept_english": 0, "p50_s": 0.5}}}), encoding="utf-8")
    out_md = tmp_path / "compare.md"
    out_json = tmp_path / "compare.json"

    monkeypatch.setattr(compare, "quieten", lambda: None)
    monkeypatch.setattr(compare, "paragraphs", lambda sample, seed: ["Sample text | with pipe\nand newline"])
    monkeypatch.setattr(compare, "run", lambda model, locale, texts: [("翻译 | 结果", 0.25)])
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "compare.py",
            "--models",
            "m1,m2",
            "--locale",
            "zh",
            "--sample",
            "1",
            "--out",
            str(out_md),
            "--json-out",
            str(out_json),
            "--baseline",
            str(baseline_path),
        ],
    )

    compare.main()
    md = out_md.read_text(encoding="utf-8")
    data = json.loads(out_json.read_text(encoding="utf-8"))
    assert "Sample text \\| with pipe<br>and newline" in md
    assert data["locale"] == "zh" and data["sample"] == 1
    assert data["models"]["m1"]["baseline_delta"]["failed_delta"] == -1
