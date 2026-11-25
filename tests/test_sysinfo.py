import json
from pathlib import Path

import jsonschema

from jevbench.sysinfo import collect_basic, collect_machine, has_avx2, is_apple_silicon

ROOT = Path(__file__).resolve().parents[1]


def test_collect_basic_has_required_keys():
    basic = collect_basic()
    assert basic["logical_cores"] >= basic["physical_cores"] >= 1
    assert basic["ram_total_gb"] > 0
    assert basic["python"].startswith("3.")


def test_avx2_detection_from_flags():
    assert has_avx2(["sse4_2", "avx2", "avx512f"]) is True
    assert has_avx2(["sse4_2"]) is False
    assert isinstance(is_apple_silicon(), bool)


def test_collect_machine_matches_schema():
    schema = json.loads((ROOT / "schemas" / "machine.schema.json").read_text(encoding="utf-8"))
    machine = collect_machine("C1", notes="teste")
    jsonschema.validate(machine, schema)
    assert machine["machine_id"] == "C1"
    assert machine["notes"] == "teste"
