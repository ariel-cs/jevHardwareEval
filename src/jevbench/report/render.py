"""Render a run folder as a human-readable Markdown report."""

from __future__ import annotations

import hashlib
from pathlib import Path

from jevbench.report.summary import build_summary, load_run

VERDICT_ICON = {"pass": "✅", "fail": "❌", "unknown": "⚠️"}


def _fmt(value, digits: int = 1) -> str:
    if value is None:
        return "n/d"
    if isinstance(value, bool):
        return "sim" if value else "não"
    if isinstance(value, int):
        return str(value)
    return f"{value:.{digits}f}"


def _table(headers: list[str], rows: list[list[object]]) -> str:
    lines = ["| " + " | ".join(headers) + " |"]
    lines.append("|" + "|".join(["---"] * len(headers)) + "|")
    for row in rows:
        lines.append("| " + " | ".join(str(cell) for cell in row) + " |")
    return "\n".join(lines)


def _header(summary: dict, machine: dict) -> str:
    metrics = summary["metrics"]
    viability = summary["viability"]
    overall = viability.get("overall", "unknown")
    icon = VERDICT_ICON.get(overall, "⚠️")
    labels = {
        "pass": "viável — passa em todos os critérios com limiar",
        "fail": "não viável — falha em pelo menos um critério",
        "unknown": "inconclusivo — faltam dados",
    }
    title = (
        f"# {machine['machine_id']} — {machine['cpu']['model']} · "
        f"{_fmt(machine['ram']['total_gb'])} GB · {machine['os']['name']}"
    )
    pieces = []
    if metrics.get("lat.worst_p95_ms") is not None:
        pieces.append(f"p95 {_fmt(metrics['lat.worst_p95_ms'])} ms")
    if metrics.get("lat.rps_max") is not None:
        pieces.append(f"{_fmt(metrics['lat.rps_max'])} req/s")
    if metrics.get("mem.peak_mb") is not None:
        pieces.append(
            f"pico {_fmt(metrics['mem.peak_mb'], 0)} MB "
            f"({_fmt(metrics.get('mem.peak_pct_ram'), 2)}% da RAM)"
        )
    if metrics.get("acc.worst_loss_pp") is not None:
        pieces.append(f"perda {_fmt(metrics['acc.worst_loss_pp'])} p.p.")
    key_numbers = " · ".join(pieces) if pieces else "sem métricas de destaque"
    return "\n".join(
        [
            "<!-- GERADO AUTOMATICAMENTE por jevbench report. Não editar. -->",
            "",
            title,
            "",
            f"**Veredito:** {icon} {labels.get(overall, labels['unknown'])}",
            "",
            f"**Números-chave:** {key_numbers}",
        ]
    )


def _run_sheet(run: dict, summary: dict) -> str:
    experiment = run.get("e1_compat") or run.get("e2_latency") or run.get("e3_memory")
    started = experiment["started_utc"] if experiment else "n/d"
    finished = experiment["finished_utc"] if experiment else "n/d"
    jev = experiment["jev"] if experiment else {}
    rows = [
        ["run_id", summary["run_id"]],
        ["início → fim (UTC)", f"{started} → {finished}"],
        ["variante", jev.get("variant", "n/d")],
        ["modelo (sha256)", (jev.get("model_sha256") or "n/d")[:12]],
        ["seed", experiment.get("seed", "n/d") if experiment else "n/d"],
        [
            "status",
            (run["e1_compat"] or {}).get("data", {}).get("status", "parcial"),
        ],
    ]
    return "## Ficha da coleta\n\n" + _table(["Campo", "Valor"], rows)


def render_report(run_dir: str | Path, notes: str | None = None) -> str:
    run = load_run(run_dir)
    summary = build_summary(run_dir)
    parts = [
        _header(summary, run["machine"]),
        _run_sheet(run, summary),
        _machine(run["machine"]),
        _e1(run["e1_compat"]),
    ]

    parts.extend(
        [
            _traceability(run_dir),
        ]
    )
    return "\n\n".join(parts) + "\n"


def _machine(machine: dict) -> str:
    cpu = machine["cpu"]
    rows = [
        ["CPU", cpu["model"]],
        ["Núcleos físicos / lógicos", f"{cpu['physical_cores']} / {cpu['logical_cores']}"],
        ["Flags relevantes", ", ".join(cpu.get("flags", [])[:8]) or "n/d"],
        ["AVX2", _fmt(cpu.get("avx2"))],
        ["Apple silicon", _fmt(cpu.get("apple_silicon"))],
        ["RAM", f"{_fmt(machine['ram']['total_gb'])} GB"],
        ["SO", f"{machine['os']['name']} {machine['os']['version']}"],
        ["Distribuição", machine["os"].get("distro") or "n/d"],
        ["Energia", (machine.get("power") or {}).get("state") or "n/d"],
        ["Governor / plano", (machine.get("power") or {}).get("plan") or "n/d"],
    ]
    return "## 1. Máquina\n\n" + _table(["Item", "Valor"], rows)


def _e1(e1: dict | None) -> str:
    if e1 is None:
        return "## 2. E1 — Compatibilidade\n\nnão coletado."
    data = e1["data"]
    rows = [
        ["Status", data.get("status")],
        ["Estágio da falha", data.get("failure_stage") or "—"],
        ["Erro", data.get("error") or "—"],
        ["Inicialização", f"{_fmt(data.get('startup_s'), 3)} s"],
        ["RSS ocioso", f"{_fmt(data.get('rss_idle_mb'))} MB"],
        ["Modelo (/health)", ((data.get("health") or {}).get("model_sha256") or "n/d")[:12]],
    ]
    return "## 2. E1 — Compatibilidade\n\n" + _table(["Campo", "Valor"], rows)


def _traceability(run_dir: str | Path) -> str:
    root = Path(run_dir)
    rows = []
    for name in (
        "machine.json",
        "e1_compat.json",
        "e2_latency.json",
        "e3_memory.json",
        "e4_accuracy.json",
        "notes.md",
    ):
        path = root / name
        if path.exists():
            digest = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
            rows.append([name, digest, path.stat().st_size])
    return "## Rastreabilidade\n\n" + _table(["Arquivo", "sha256", "Bytes"], rows)
