"""Generate grayscale figures for the paper."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

GRAY = ["#000000", "#555555", "#888888", "#bbbbbb"]
MARKERS = ["o", "s", "^", "D"]


def _latency_figure(frame: pd.DataFrame, out_dir: Path) -> None:
    pattern = re.compile(r"lat\.t(\d+)_(short|long)_q1_distinct\.p50_ms$")
    figure, axis = plt.subplots(figsize=(6, 4))
    for index, (machine, subset) in enumerate(frame.groupby("machine_id")):
        points = []
        for _, row in subset.iterrows():
            match = pattern.match(str(row["metric_id"]))
            if match:
                points.append((int(match.group(1)), float(row["value"])))
        if not points:
            continue
        points.sort()
        axis.plot(
            [point[0] for point in points],
            [point[1] for point in points],
            marker=MARKERS[index % len(MARKERS)],
            color=GRAY[index % len(GRAY)],
            label=machine,
        )
    axis.set_xlabel("threads")
    axis.set_ylabel("p50 (ms)")
    axis.set_title("Latência mediana por número de threads")
    axis.legend()
    axis.grid(True, color="#dddddd")
    figure.tight_layout()
    for suffix in ("png", "pdf"):
        figure.savefig(out_dir / f"latency_vs_threads.{suffix}", dpi=300)
    plt.close(figure)


def _memory_figure(frame: pd.DataFrame, out_dir: Path) -> None:
    rows = frame[frame["metric_id"] == "mem.peak_mb"]
    if rows.empty:
        return
    figure, axis = plt.subplots(figsize=(6, 4))
    axis.bar(rows["machine_id"], rows["value"], color="#777777")
    axis.set_ylabel("pico de RSS (MB)")
    axis.set_title("Pico de memória por máquina")
    axis.grid(True, axis="y", color="#dddddd")
    figure.tight_layout()
    for suffix in ("png", "pdf"):
        figure.savefig(out_dir / f"memory_peak.{suffix}", dpi=300)
    plt.close(figure)


def _accuracy_figure(frame: pd.DataFrame, out_dir: Path) -> None:
    rows = frame[frame["metric_id"].str.match(r"acc\..*\.accuracy$")]
    if rows.empty:
        return
    figure, axis = plt.subplots(figsize=(6, 4))
    labels = [str(metric).split(".")[1] for metric in rows["metric_id"]]
    values = [float(value) for value in rows["value"]]
    axis.bar(labels, values, color="#777777")
    axis.set_ylim(0, 1)
    axis.set_ylabel("acurácia")
    axis.set_title("Acurácia por variante de quantização")
    axis.grid(True, axis="y", color="#dddddd")
    figure.tight_layout()
    for suffix in ("png", "pdf"):
        figure.savefig(out_dir / f"accuracy_variants.{suffix}", dpi=300)
    plt.close(figure)


def make_figures(
    csv_path: str | Path = "reports/tables/all_runs.csv",
    out_dir: str | Path = "reports/figures",
) -> int:
    target = Path(out_dir)
    target.mkdir(parents=True, exist_ok=True)
    frame = pd.read_csv(csv_path)
    if frame.empty:
        print("sem dados para figuras")
        return 0
    _latency_figure(frame, target)
    _memory_figure(frame, target)
    _accuracy_figure(frame, target)
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="gera figuras em tons de cinza")
    parser.add_argument("--csv", default="reports/tables/all_runs.csv")
    parser.add_argument("--out", default="reports/figures")
    args = parser.parse_args(argv)
    make_figures(args.csv, args.out)
    print(f"figuras em {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
