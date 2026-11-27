"""Read the operator notes that accompany a run."""

from __future__ import annotations

from pathlib import Path


def read_notes(run_dir: str | Path) -> str:
    path = Path(run_dir) / "notes.md"
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8").strip()
