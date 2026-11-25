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


def read_cpuinfo_linux() -> dict[str, str]:
    """Parse /proc/cpuinfo into a flat dict (first processor block)."""
    info: dict[str, str] = {}
    try:
        with open("/proc/cpuinfo", encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    break
                key, _, value = line.partition(":")
                info[key.strip()] = value.strip()
    except OSError:
        return {}
    return info


def cpu_model() -> str:
    system = platform.system()
    if system == "Linux":
        return read_cpuinfo_linux().get("model name", platform.processor() or "unknown")
    if system == "Darwin":
        return _run(["sysctl", "-n", "machdep.cpu.brand_string"])
    if system == "Windows":
        return _run(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                "(Get-CimInstance Win32_Processor).Name",
            ]
        )
    return platform.processor() or "unknown"


def cpu_flags() -> list[str]:
    if platform.system() == "Linux":
        raw = read_cpuinfo_linux().get("flags", "")
        return raw.split()
    return []
