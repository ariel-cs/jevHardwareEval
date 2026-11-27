"""Generate CSV and LaTeX tables from the aggregated metrics."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

TABLES = {
    "hardware": ["cpu.model", "cpu.logical_cores", "ram.total_gb"],
    "latency": [],
    "memory": ["mem.idle_mb", "mem.cache_full_mb", "mem.peak_mb", "mem.peak_pct_ram"],
    "accuracy": [],
}


def _latest(frame: pd.DataFrame) -> pd.DataFrame:
    last_runs = frame.groupby("machine_id", as_index=False)["run_id"].max()
    return frame.merge(last_runs, on=["machine_id", "run_id"])


def _to_latex(frame: pd.DataFrame) -> str:
    columns = " & ".join(str(column) for column in frame.columns) + r" \\"
    lines = [
        r"\begin{tabular}{" + "l" * len(frame.columns) + "}",
        r"\hline",
        columns,
        r"\hline",
    ]
    for _, row in frame.iterrows():
        lines.append(" & ".join(str(value) for value in row) + r" \\")
    lines.extend([r"\hline", r"\end{tabular}"])
    return chr(10).join(lines) + chr(10)


def _write(frame: pd.DataFrame, name: str, out_dir: Path) -> None:
    csv_path = out_dir / f"{name}.csv"
    tex_path = out_dir / f"{name}.tex"
    frame.to_csv(csv_path, index=False)
    tex_path.write_text(_to_latex(frame), encoding="utf-8")


def make_tables(
    csv_path: str | Path = "reports/tables/all_runs.csv",
    out_dir: str | Path = "reports/tables",
) -> int:
    target = Path(out_dir)
    target.mkdir(parents=True, exist_ok=True)
    frame = pd.read_csv(csv_path)
    if frame.empty:
        print("sem dados para tabelas")
        return 0
    latest = _latest(frame.fillna({"value": ""}))
    written = 0

    hardware = latest[latest["metric_id"].isin(TABLES["hardware"])].pivot_table(
        index="machine_id", columns="metric_id", values="value", aggfunc="first"
    )
    _write(hardware.reset_index(), "hardware", target)
    written += 1

    latency = frame[frame["metric_id"].str.match(r"lat\..*\.(p50_ms|p95_ms)$")].pivot_table(
        index=["machine_id", "run_id"], columns="metric_id", values="value", aggfunc="first"
    )
    _write(latency.reset_index(), "latency", target)
    written += 1

    memory = latest[latest["metric_id"].isin(TABLES["memory"])].pivot_table(
        index="machine_id", columns="metric_id", values="value", aggfunc="first"
    )
    _write(memory.reset_index(), "memory", target)
    written += 1

    accuracy_metrics = latest["metric_id"].str.match(
        r"acc\..*\.(accuracy|ci95_low|ci95_high)$"
    )
    accuracy = latest[accuracy_metrics].pivot_table(
        index="machine_id", columns="metric_id", values="value", aggfunc="first"
    )
    _write(accuracy.reset_index(), "accuracy", target)
    written += 1

    viability_path = target / "viability.csv"
    if viability_path.exists():
        viability = pd.read_csv(viability_path)
        _write(viability, "viability", target)
        written += 1
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="gera tabelas CSV e LaTeX")
    parser.add_argument("--csv", default="reports/tables/all_runs.csv")
    parser.add_argument("--out", default="reports/tables")
    args = parser.parse_args(argv)
    count = make_tables(args.csv, args.out)
    print(f"{count} tabela(s) em {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
