"""E4: accuracy and parity across quantization variants."""

from __future__ import annotations

from pathlib import Path

DEFAULT_REFERENCE = "gguf_q8_0"

VARIANTS = {
    "openvino_int8": {"model_subdir": "openvino-int8", "runtime": "openvino"},
    "gguf_q8_0": {"model_subdir": "gguf-q8_0", "runtime": "llama.cpp"},
    "gguf_q4_k_m": {"model_subdir": "gguf-q4_k_m", "runtime": "llama.cpp"},
}


def select_variant(name: str) -> dict:
    """Return the configuration of a quantization variant.

    How the binary selects a variant is still [VERIFICAR]; the mapping lives
    here so it can be adjusted in one place.
    """
    try:
        return VARIANTS[name]
    except KeyError as exc:
        raise ValueError(f"unknown variant: {name}") from exc


def variant_model_dir(base_dir: str | Path, name: str) -> Path:
    return Path(base_dir) / select_variant(name)["model_subdir"]
