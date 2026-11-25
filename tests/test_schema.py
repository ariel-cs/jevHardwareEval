import json
from pathlib import Path

import jsonschema
import pytest

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.mark.parametrize(
    "schema_name, fixture_name",
    [
        ("machine.schema.json", "machine_valid.json"),
        ("result.schema.json", "result_valid.json"),
        ("questions.schema.json", "question_valid.json"),
    ],
)
def test_valid_fixtures(schema_name, fixture_name):
    schema = load(ROOT / "schemas" / schema_name)
    jsonschema.validate(load(FIXTURES / fixture_name), schema)


def test_machine_missing_required_field_fails():
    schema = load(ROOT / "schemas" / "machine.schema.json")
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(load(FIXTURES / "machine_invalid.json"), schema)
