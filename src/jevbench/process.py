"""Start, stop and sample the Jev server process."""

from __future__ import annotations

import subprocess
import time
from pathlib import Path

import httpx


class HealthCheckError(RuntimeError):
    """Raised when the server does not answer /health in time."""


def wait_for_health(base_url: str, timeout: float = 120.0) -> dict:
    deadline = time.monotonic() + timeout
    last_error: Exception | None = None
    while time.monotonic() < deadline:
        try:
            response = httpx.get(f"{base_url.rstrip('/')}/health", timeout=2.0)
            if response.status_code == 200:
                return response.json()
        except httpx.HTTPError as exc:
            last_error = exc
        time.sleep(0.25)
    raise HealthCheckError(f"server did not become healthy in {timeout}s: {last_error}")


def start_server(
    binary: str | Path,
    model_dir: str | Path | None = None,
    threads: int | None = None,
    port: int = 8017,
    timeout: float = 120.0,
) -> tuple[subprocess.Popen, dict]:
    command = [str(binary)]
    if model_dir is not None:
        command += ["--model-dir", str(model_dir)]
    if threads is not None:
        command += ["--threads", str(threads)]
    command += ["--port", str(port)]
    proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        health = wait_for_health(f"http://127.0.0.1:{port}", timeout=timeout)
    except Exception:
        stop_server(proc)
        raise
    return proc, health
