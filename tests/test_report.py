import shutil
from pathlib import Path

from jevbench.report.charts import latency_chart
from jevbench.report.compare import build_comparison
from jevbench.report.machine import build_machine_report
from jevbench.report.render import render_report
from jevbench.report.summary import build_summary, load_run

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "tests" / "fixtures" / "run_C1"


def test_report_matches_golden_file():
    expected = (ROOT / "tests" / "golden" / "report_C1.md").read_text(encoding="utf-8")
    assert render_report(RUN) == expected


def test_report_contains_required_sections():
    text = render_report(RUN)
    for heading in (
        "## Ficha da coleta",
        "## 1. Máquina",
        "## 2. E1 — Compatibilidade",
        "## 3. E2 — Latência e vazão",
        "## 4. E3 — Memória",
        "## 5. E4 — Precisão e quantização",
        "## 6. Viabilidade",
        "## Observações do operador",
        "## Rastreabilidade",
    ):
        assert heading in text


def test_report_is_deterministic():
    assert render_report(RUN) == render_report(RUN)


def test_chart_is_mermaid_and_uses_threads():
    chart = latency_chart(load_run(RUN)["e2_latency"])
    assert chart.startswith("```mermaid")
    assert "xychart-beta" in chart
    assert '"2", "4"' in chart


def test_machine_and_comparison_reports_are_built(tmp_path):
    results = tmp_path / "results"
    machine_dir = results / "C1"
    shutil.copytree(RUN, machine_dir / "20261124-190000")
    machine = build_machine_report(machine_dir)
    assert "relatório consolidado" in machine
    assert "Histórico" in machine
    comparison = build_comparison(results)
    assert "Comparação entre máquinas" in comparison
    assert "C1" in comparison


def test_summary_is_flat_and_comparable():
    summary = build_summary(RUN)
    assert all(
        isinstance(value, (int, float, str, bool, type(None)))
        for value in summary["metrics"].values()
    )
