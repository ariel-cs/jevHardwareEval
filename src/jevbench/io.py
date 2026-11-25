"""JSON input/output with atomic writes."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any


def dump_json_atomic(path: str | Path, obj: Any, *, indent: int = 2) -> Path:
    """Write ``obj`` to ``path`` atomically, creating parent directories."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(obj, fh, ensure_ascii=False, indent=indent, sort_keys=True)
            fh.write("\n")
        os.replace(tmp_name, path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except FileNotFoundError:
            pass
        raise
    return path


def write_result_json(path: str | Path, obj: Any, *, indent: int = 2) -> Path:
    """Write a result file, refusing to overwrite an existing one."""
    path = Path(path)
    if path.exists():
        raise FileExistsError(f"refusing to overwrite existing result: {path}")
    return dump_json_atomic(path, obj, indent=indent)


def load_json(path: str | Path) -> Any:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def validate_json(obj: Any, schema_path: str | Path) -> Any:
    """Validate ``obj`` against a JSON Schema and return it unchanged."""
    import jsonschema

    schema = load_json(schema_path)
    jsonschema.validate(instance=obj, schema=schema)
    return obj


def load_and_validate(path: str | Path, schema_path: str | Path) -> Any:
    return validate_json(load_json(path), schema_path)
