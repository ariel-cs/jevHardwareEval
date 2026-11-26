"""Experiment implementations."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any


def utc_now() -> str:
    return datetime.now(UTC).isoformat().replace("+00:00", "Z")


def new_run_id() -> str:
    return datetime.now(UTC).strftime("%Y%m%d-%H%M%S")


def make_envelope(
    experiment: str,
    machine_id: str,
    run_id: str,
    seed: int,
    config: dict[str, Any],
    jev: dict[str, Any],
    started_utc: str,
    data: dict[str, Any],
) -> dict[str, Any]:
    return {
        "schema_version": "1.0",
        "experiment": experiment,
        "machine_id": machine_id,
        "run_id": run_id,
        "started_utc": started_utc,
        "finished_utc": utc_now(),
        "seed": seed,
        "config": config,
        "jev": jev,
        "data": data,
    }
