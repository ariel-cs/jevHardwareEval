import json
from pathlib import Path

import jsonschema
import pytest

from jevbench.io import dump_json_atomic, load_and_validate, load_json, write_result_json

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"


def test_dump_json_atomic_writes_valid_json(tmp_path):
    target = tmp_path / "nested" / "result.json"
    dump_json_atomic(target, {"b": 1, "a": 2})
    assert json.loads(target.read_text(encoding="utf-8")) == {"a": 2, "b": 1}


def test_write_result_json_refuses_overwrite(tmp_path):
    target = tmp_path / "e1.json"
    write_result_json(target, {"status": "ok"})
    with pytest.raises(FileExistsError):
        write_result_json(target, {"status": "fail"})
    assert load_json(target) == {"status": "ok"}


def test_load_and_validate_result_fixture():
    schema = ROOT / "schemas" / "result.schema.json"
    obj = load_and_validate(FIXTURES / "result_valid.json", schema)
    assert obj["experiment"] == "e1_compat"


def test_load_and_validate_rejects_bad_machine(tmp_path):
    schema = ROOT / "schemas" / "machine.schema.json"
    with pytest.raises(jsonschema.ValidationError):
        load_and_validate(FIXTURES / "machine_invalid.json", schema)
