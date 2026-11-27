"""Build a flat, comparable summary from a run folder."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from jevbench.io import load_json

THRESHOLDS = {
    "latency_p95_ms": 500.0,
    "memory_pct_ram": 50.0,
    "accuracy_loss_pp": 2.0,
}

RUN_FILES = ("machine", "e1_compat", "e2_latency", "e3_memory", "e4_accuracy")


def load_run(run_dir: str | Path) -> dict:
    root = Path(run_dir)
    loaded = {}
    for name in RUN_FILES:
        path = root / f"{name}.json"
        loaded[name] = load_json(path) if path.exists() else None
    if loaded["machine"] is None:
        raise FileNotFoundError(f"machine.json not found in {root}")
    return loaded


def _run_id(run: dict) -> str:
    for name in RUN_FILES[1:]:
        if run.get(name):
            return run[name]["run_id"]
    return "unknown"


def _scenarios(e2: dict | None) -> dict[str, dict]:
    if not e2:
        return {}
    return {
        scenario["key"]: scenario
        for scenario in e2["data"].get("scenarios", [])
        if "summary" in scenario
    }


def _memory_phase(e3: dict | None, name: str) -> dict | None:
    if not e3:
        return None
    for phase in e3["data"].get("phases", []):
        if phase["name"] == name:
            return phase
    return None


def _verdict(value: float | None, ok) -> str:
    if value is None:
        return "unknown"
    return "pass" if ok(value) else "fail"


def assess_viability(metrics: dict, e1: dict | None, e4: dict | None) -> dict:
    compatibility = None
    if e1 is not None:
        compatibility = "pass" if e1["data"].get("status") == "ok" else "fail"
    result = {
        "compatibility": compatibility or "unknown",
        "latency": _verdict(
            metrics.get("lat.worst_p95_ms"),
            lambda value: value < THRESHOLDS["latency_p95_ms"],
        ),
        "memory": _verdict(
            metrics.get("mem.peak_pct_ram"),
            lambda value: value < THRESHOLDS["memory_pct_ram"],
        ),
        "accuracy": _verdict(
            metrics.get("acc.worst_loss_pp"),
            lambda value: value <= THRESHOLDS["accuracy_loss_pp"],
        ),
    }
    values = [result["compatibility"], result["latency"], result["memory"], result["accuracy"]]
    if all(value == "pass" for value in values):
        result["overall"] = "pass"
    elif any(value == "fail" for value in values):
        result["overall"] = "fail"
    else:
        result["overall"] = "unknown"
    return result


def build_summary(run_dir: str | Path) -> dict:
    run = load_run(run_dir)
    machine = run["machine"]
    metrics: dict[str, float | int | str | bool | None] = {
        "cpu.model": machine["cpu"]["model"],
        "cpu.physical_cores": machine["cpu"]["physical_cores"],
        "cpu.logical_cores": machine["cpu"]["logical_cores"],
        "cpu.avx2": machine["cpu"]["avx2"],
        "cpu.apple_silicon": machine["cpu"]["apple_silicon"],
        "ram.total_gb": machine["ram"]["total_gb"],
        "os.name": machine["os"]["name"],
        "os.version": machine["os"]["version"],
    }

    e1 = run["e1_compat"]
    if e1 is not None:
        metrics["e1.status"] = e1["data"].get("status")
        metrics["e1.startup_s"] = e1["data"].get("startup_s")
        metrics["e1.rss_idle_mb"] = e1["data"].get("rss_idle_mb")

    scenarios = _scenarios(run["e2_latency"])
    for key, scenario in sorted(scenarios.items()):
        summary = scenario["summary"]
        metrics[f"lat.{key}.p50_ms"] = round(float(summary["p50"]), 3)
        metrics[f"lat.{key}.p95_ms"] = round(float(summary["p95"]), 3)
        metrics[f"lat.{key}.mean_ms"] = round(float(summary["mean"]), 3)
        metrics[f"lat.{key}.cv"] = (
            round(float(summary["std"]) / float(summary["mean"]), 4)
            if summary["mean"]
            else None
        )
        metrics[f"lat.{key}.rps"] = scenario.get("throughput_rps")

    if scenarios:
        metrics["lat.best_p50_ms"] = min(
            metrics[f"lat.{key}.p50_ms"] for key in scenarios
        )
        metrics["lat.worst_p95_ms"] = max(
            metrics[f"lat.{key}.p95_ms"] for key in scenarios
        )
        rates = [
            metrics[f"lat.{key}.rps"]
            for key in scenarios
            if metrics[f"lat.{key}.rps"] is not None
        ]
        if rates:
            metrics["lat.rps_max"] = max(rates)
        distinct = metrics.get("lat.t2_short_q1_distinct.p50_ms")
        repeat = metrics.get("lat.t2_short_q1_repeat.p50_ms")
        if distinct and repeat:
            metrics["lat.cache_gain_pct"] = round((distinct - repeat) / distinct * 100, 2)

    peak = _memory_phase(run["e3_memory"], "peak")
    for name in ("idle", "first_long_request", "cache_full", "peak"):
        phase = _memory_phase(run["e3_memory"], name)
        if phase is not None:
            metrics[f"mem.{name}_mb"] = phase["rss_mb"]
            if phase.get("pct_total_ram") is not None:
                metrics[f"mem.{name}_pct_ram"] = phase["pct_total_ram"]
    if peak is not None:
        metrics["mem.peak_mb"] = peak["rss_mb"]
        metrics["mem.peak_pct_ram"] = peak.get("pct_total_ram")

    e4 = run["e4_accuracy"]
    if e4 is not None:
        reference = e4["data"]["reference"]
        metrics["acc.ref_variant"] = reference
        for variant in e4["data"].get("variants", []):
            name = variant["variant"]
            metrics[f"acc.{name}.accuracy"] = round(float(variant["accuracy"]), 4)
            metrics[f"acc.{name}.ci95_low"] = variant["accuracy_ci95"][0]
            metrics[f"acc.{name}.ci95_high"] = variant["accuracy_ci95"][1]
            for category in ("stated_fact", "computation"):
                if category in variant.get("by_category", {}):
                    metrics[f"acc.{name}.{category}"] = round(
                        float(variant["by_category"][category]["accuracy"]), 4
                    )
        for comparison in e4["data"].get("comparisons", []):
            other = comparison["b"]
            metrics[f"parity.{other}.mad_p"] = comparison["mean_abs_diff_p"]
            metrics[f"acc.{other}.loss_pp"] = comparison["loss_pp"]
            metrics[f"mcnemar.{other}.p"] = comparison["p_value"]
        losses = [item["loss_pp"] for item in e4["data"].get("comparisons", [])]
        if losses:
            metrics["acc.worst_loss_pp"] = max(losses)

    return {
        "schema_version": "1.0",
        "machine_id": machine["machine_id"],
        "run_id": _run_id(run),
        "generated_utc": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        "metrics": metrics,
        "viability": assess_viability(metrics, e1, e4),
    }


def write_summary(run_dir: str | Path, out_path: str | Path | None = None) -> Path:
    """Write (or refresh) summary.json next to the run. Derived, safe to overwrite."""
    from jevbench.io import dump_json_atomic

    target = Path(out_path) if out_path is not None else Path(run_dir) / "summary.json"
    dump_json_atomic(target, build_summary(run_dir))
    return target
