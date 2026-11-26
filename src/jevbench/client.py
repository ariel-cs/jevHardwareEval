"""Minimal HTTP client for the Jev decision server."""

from __future__ import annotations

import os
import time
from typing import Any

import httpx

DEFAULT_BASE_URL = "http://127.0.0.1:8017"


def build_question(q: str | dict[str, Any]) -> dict[str, Any]:
    """Translate an internal question into the Jev API format.

    The exact payload is marked [VERIFICAR] in the specification; keeping the
    translation in one function makes it cheap to adjust after checking the
    official README.
    """
    if isinstance(q, str):
        return {"type": "yesno", "text": q}
    return {
        "type": q.get("type", "yesno"),
        "text": q.get("question", q.get("text", "")),
    }


class JevClient:
    """Persistent HTTP client so TCP handshakes stay out of the measurements."""

    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 30.0,
        api_key: str | None = None,
    ) -> None:
        key = api_key if api_key is not None else os.environ.get("JEV_API_KEY")
        headers = {"Authorization": f"Bearer {key}"} if key else {}
        self._client = httpx.Client(
            base_url=base_url.rstrip("/"), timeout=timeout, headers=headers
        )

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> "JevClient":
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()

    def health(self) -> dict[str, Any]:
        response = self._client.get("/health")
        response.raise_for_status()
        return response.json()

    def decide(
        self,
        state: str,
        questions: list[str | dict[str, Any]],
        timeout: float | None = None,
    ) -> tuple[float, dict[str, Any]]:
        payload = {
            "state": state,
            "questions": [build_question(q) for q in questions],
        }
        started = time.perf_counter()
        response = self._client.post("/v1/systemone", json=payload, timeout=timeout)
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        response.raise_for_status()
        return elapsed_ms, response.json()
