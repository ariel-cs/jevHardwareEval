"""Text-only charts (Mermaid) embedded in the Markdown report."""

from __future__ import annotations

import math


def latency_chart(
    e2: dict,
    text_size: str = "short",
    n_questions: int = 1,
    cache_mode: str = "distinct",
) -> str:
    points = []
    for scenario in e2["data"].get("scenarios", []):
        if (
            scenario.get("text_size") == text_size
            and scenario.get("n_questions") == n_questions
            and scenario.get("cache_mode") == cache_mode
            and scenario.get("summary")
        ):
            points.append((scenario["threads"], scenario["summary"]["p50"]))
    if not points:
        return ""
    points.sort()
    labels = ", ".join(f'"{threads}"' for threads, _value in points)
    values = ", ".join(f"{value:.1f}" for _threads, value in points)
    ceiling = math.ceil(max(value for _threads, value in points) * 1.15)
    title = f"p50 por threads — texto {text_size}, {n_questions} pergunta(s)"
    return "\n".join(
        [
            "```mermaid",
            "xychart-beta",
            f'    title "{title}"',
            f"    x-axis [{labels}]",
            f'    y-axis "ms" 0 --> {ceiling}',
            f"    line [{values}]",
            "```",
        ]
    )
