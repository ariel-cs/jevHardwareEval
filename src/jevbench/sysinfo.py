"""Collect hardware and software metadata for a run."""

from __future__ import annotations

import platform
import subprocess
from datetime import UTC, datetime

import psutil

from jevbench import __version__


def collect_basic() -> dict:
    """Collect the portable, always-available part of the metadata."""
    return {
        "os": {"name": platform.system(), "version": platform.release(), "distro": None},
        "arch": platform.machine(),
        "physical_cores": psutil.cpu_count(logical=False) or 1,
        "logical_cores": psutil.cpu_count(logical=True) or 1,
        "ram_total_gb": round(psutil.virtual_memory().total / 1024**3, 1),
        "python": platform.python_version(),
        "jevbench": __version__,
    }
