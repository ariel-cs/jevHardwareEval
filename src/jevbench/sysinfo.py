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


def _run(command: list[str], timeout: float = 5.0) -> str:
    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            check=True,
            text=True,
            timeout=timeout,
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return completed.stdout.strip()


def max_mhz() -> float | None:
    system = platform.system()
    raw = ""
    if system == "Linux":
        raw = read_cpuinfo_linux().get("cpu MHz", "")
    elif system == "Darwin":
        raw = _run(["sysctl", "-n", "hw.cpufrequency_max"])
        if raw.isdigit():
            return round(int(raw) / 1_000_000, 1)
    elif system == "Windows":
        raw = _run(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                "(Get-CimInstance Win32_Processor).MaxClockSpeed",
            ]
        )
    try:
        return float(raw) if raw else None
    except ValueError:
        return None


def distro_name() -> str | None:
    try:
        with open("/etc/os-release", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("PRETTY_NAME="):
                    return line.split("=", 1)[1].strip().strip('"')
    except OSError:
        return None
    return None


def is_apple_silicon() -> bool:
    return platform.system() == "Darwin" and platform.machine().lower() in {"arm64", "aarch64"}


def has_avx2(flags: list[str] | None = None) -> bool:
    if is_apple_silicon():
        return False
    if flags is None:
        flags = cpu_flags()
    return "avx2" in {flag.lower() for flag in flags}


def power_state() -> dict[str, str | None]:
    state = None
    battery = psutil.sensors_battery()
    if battery is not None:
        state = "ac" if battery.power_plugged else "battery"
    plan = None
    try:
        with open("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor", encoding="utf-8") as fh:
            plan = fh.read().strip()
    except OSError:
        pass
    return {"state": state, "plan": plan}


def collect_machine(machine_id: str, notes: str = "") -> dict:
    """Collect a dict valid against schemas/machine.schema.json."""
    basic = collect_basic()
    flags = cpu_flags()
    return {
        "schema_version": "1.0",
        "machine_id": machine_id,
        "timestamp_utc": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        "os": {
            "name": basic["os"]["name"],
            "version": basic["os"]["version"],
            "distro": distro_name(),
        },
        "arch": basic["arch"],
        "cpu": {
            "model": cpu_model(),
            "physical_cores": basic["physical_cores"],
            "logical_cores": basic["logical_cores"],
            "flags": flags,
            "avx2": has_avx2(flags),
            "apple_silicon": is_apple_silicon(),
            "max_mhz": max_mhz(),
        },
        "ram": {"total_gb": basic["ram_total_gb"], "speed_mts": None},
        "power": power_state(),
        "software": {
            "python": basic["python"],
            "jevbench": basic["jevbench"],
            "jev_binary_version": None,
            "jev_model_sha256": None,
        },
        "notes": notes,
    }
