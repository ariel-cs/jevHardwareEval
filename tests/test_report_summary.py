import json
from pathlib import Path

import jsonschema

from jevbench.report.summary import build_summary

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "tests" / "fixtures" / "run_C1"


def test_build_summary_matches_schema():
    summary = build_summary(RUN)
    schema = json.loads((ROOT / "schemas" / "summary.schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(summary, schema)
    assert summary["machine_id"] == "C1"
    assert summary["metrics"]["acc.ref_variant"] == "gguf_q8_0"
    assert summary["metrics"]["lat.t4_short_q1_distinct.p50_ms"] > 0
    assert summary["viability"]["compatibility"] == "pass"


def test_summary_exposes_headline_metrics():
    metrics = build_summary(RUN)["metrics"]
    assert metrics["lat.best_p50_ms"] <= metrics["lat.worst_p95_ms"]
    assert metrics["mem.peak_pct_ram"] < 50
    assert metrics["parity.gguf_q4_k_m.mad_p"] >= 0
    assert metrics["mcnemar.gguf_q4_k_m.p"] >= 0
