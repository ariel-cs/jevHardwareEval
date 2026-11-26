"""Minimal HTTP client for the Jev decision server."""

from __future__ import annotations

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
