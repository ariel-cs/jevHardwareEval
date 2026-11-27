"""Aggregate every run summary into a long CSV for the article."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from jevbench.report.summary import build_summary


def find_runs(results_root: str | Path) -> list[Path]:
    root = Path(results_root)
    runs = []
    for machine_dir in sorted(path for path in root.iterdir() if path.is_dir()):
        for run_dir in sorted(path for path in machine_dir.iterdir() if path.is_dir()):
            if (run_dir / "machine.json").exists():
                runs.append(run_dir)
    return runs


def aggregate(
    results_root: str | Path = "results",
    out_csv: str | Path = "reports/tables/all_runs.csv",
) -> int:
    rows = []
    for run_dir in find_runs(results_root):
        summary = build_summary(run_dir)
        for metric_id, value in sorted(summary["metrics"].items()):
            rows.append(
                {
                    "machine_id": summary["machine_id"],
                    "run_id": summary["run_id"],
                    "metric_id": metric_id,
                    "value": value,
                }
            )
    target = Path(out_csv)
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["machine_id", "run_id", "metric_id", "value"])
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="agrega results/ em CSV longo")
    parser.add_argument("--results", default="results")
    parser.add_argument("--out", default="reports/tables/all_runs.csv")
    args = parser.parse_args(argv)
    count = aggregate(args.results, args.out)
    print(f"{count} linha(s) em {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
