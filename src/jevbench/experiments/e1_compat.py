"""E1: does the Jev run at all on this machine?"""

from __future__ import annotations

import time

import psutil

from jevbench.experiments import make_envelope, new_run_id, utc_now
from jevbench.process import HealthCheckError


def check_prerequisites(min_free_ram_gb: float = 1.0) -> dict:
    from jevbench.sysinfo import has_avx2, is_apple_silicon

    free_gb = psutil.virtual_memory().available / 1024**3
    avx2 = has_avx2()
    apple = is_apple_silicon()
    ok = (avx2 or apple) and free_gb >= min_free_ram_gb
    return {
        "avx2": avx2,
        "apple_silicon": apple,
        "free_ram_gb": round(free_gb, 2),
        "min_free_ram_gb": min_free_ram_gb,
        "ok": ok,
    }
