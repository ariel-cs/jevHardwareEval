"""Cross-machine comparison report."""

from __future__ import annotations

from pathlib import Path

from jevbench.report.render import VERDICT_ICON, _fmt, _table
from jevbench.report.summary import build_summary

HEADLINE_ROWS = [
    ("CPU", "cpu.model", None),
    ("Núcleos lógicos", "cpu.logical_cores", None),
    ("RAM (GB)", "ram.total_gb", 1),
    ("Menor p50 (ms)", "lat.best_p50_ms", 2),
    ("Maior p95 (ms)", "lat.worst_p95_ms", 2),
    ("Vazão máxima (req/s)", "lat.rps_max", 2),
    ("Pico de RSS (MB)", "mem.peak_mb", 0),
    ("Pico (% da RAM)", "mem.peak_pct_ram", 2),
    ("Acurácia de referência", "acc.ref_variant", None),
    ("Pior perda (p.p.)", "acc.worst_loss_pp", 1),
]


def _machine_summaries(results_root: Path) -> dict[str, dict]:
    summaries = {}
    for machine_dir in sorted(path for path in results_root.iterdir() if path.is_dir()):
        runs = sorted(path for path in machine_dir.iterdir() if path.is_dir())
        if not runs:
            continue
        try:
            summaries[machine_dir.name] = build_summary(runs[-1])
        except Exception:
            continue
    return summaries


def build_comparison(results_root: str | Path = "results") -> str:
    summaries = _machine_summaries(Path(results_root))
    if not summaries:
        return "# Comparação entre máquinas" + chr(10) * 2 + "Sem execuções em `results/`."

    machines = sorted(summaries)
    hardware_rows = []
    for label, metric, digits in HEADLINE_ROWS[:3]:
        values = [
            _fmt(summaries[machine]["metrics"].get(metric), digits or 1)
            for machine in machines
        ]
        hardware_rows.append([label] + values)
    headline_rows = []
    for label, metric, digits in HEADLINE_ROWS[3:]:
        values = [
            _fmt(summaries[machine]["metrics"].get(metric), digits or 1)
            for machine in machines
        ]
        headline_rows.append([label] + values)
    viability_rows = []
    for criterion in ("compatibility", "latency", "memory", "accuracy", "overall"):
        viability_rows.append(
            [criterion]
            + [
                VERDICT_ICON.get(summaries[machine]["viability"].get(criterion), "⚠️")
                for machine in machines
            ]
        )

    header = "# Comparação entre máquinas" + chr(10) * 2
    header += "Gerado a partir dos `summary.json` mais recentes de cada máquina."
    return (
        header
        + chr(10) * 2
        + "## Hardware"
        + chr(10) * 2
        + _table(["Item"] + machines, hardware_rows)
        + chr(10) * 2
        + "## Métricas-chave"
        + chr(10) * 2
        + _table(["Métrica"] + machines, headline_rows)
        + chr(10) * 2
        + "## Viabilidade"
        + chr(10) * 2
        + _table(["Critério"] + machines, viability_rows)
        + chr(10)
    )


def write_comparison(
    results_root: str | Path = "results",
    out_path: str | Path = "reports/comparacao.md",
) -> Path:
    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(build_comparison(results_root), encoding="utf-8")
    return target
