"""Apply the viability criteria and export a machine x criterion table."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from jevbench.report.summary import THRESHOLDS, build_summary


def find_runs(results_root: str | Path) -> list[Path]:
    root = Path(results_root)
    runs = []
    for machine_dir in sorted(path for path in root.iterdir() if path.is_dir()):
        for run_dir in sorted(path for path in machine_dir.iterdir() if path.is_dir()):
            if (run_dir / "machine.json").exists():
                runs.append(run_dir)
    return runs

VALUES = {
    "compatibility": None,
    "latency": ("lat.worst_p95_ms", f"{THRESHOLDS['latency_p95_ms']:.0f} ms"),
    "memory": ("mem.peak_pct_ram", f"{THRESHOLDS['memory_pct_ram']:.0f}% da RAM"),
    "accuracy": ("acc.worst_loss_pp", f"{THRESHOLDS['accuracy_loss_pp']:.0f} p.p."),
    "overall": None,
}


def build_viability(
    results_root: str | Path = "results",
    out_csv: str | Path = "reports/tables/viability.csv",
) -> int:
    rows = []
    for run_dir in find_runs(results_root):
        summary = build_summary(run_dir)
        for criterion, verdict in summary["viability"].items():
            entry = VALUES.get(criterion)
            metric, threshold = entry if entry is not None else (None, None)
            rows.append(
                {
                    "machine_id": summary["machine_id"],
                    "run_id": summary["run_id"],
                    "criterion": criterion,
                    "verdict": verdict,
                    "threshold": threshold or "",
                    "value": summary["metrics"].get(metric) if metric else "",
                }
            )
    target = Path(out_csv)
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=["machine_id", "run_id", "criterion", "verdict", "threshold", "value"],
        )
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="aplica os critérios de viabilidade")
    parser.add_argument("--results", default="results")
    parser.add_argument("--out", default="reports/tables/viability.csv")
    args = parser.parse_args(argv)
    count = build_viability(args.results, args.out)
    print(f"{count} linha(s) em {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
