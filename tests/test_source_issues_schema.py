import json
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).parents[1]
SCHEMA_PATH = ROOT / "schemas" / "source_issues.schema.json"
DATA_PATH = ROOT / "data" / "source_issues.json"


def schema_validator() -> Draft202012Validator:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def source_issues() -> list[dict]:
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))


def test_source_issues_match_json_schema():
    errors = list(schema_validator().iter_errors(source_issues()))
    assert not errors, "\n".join(error.message for error in errors)


def test_schema_rejects_invalid_status_and_missing_required_fields():
    value = source_issues()
    value[0]["status"] = "unknown"
    del value[0]["url"]

    assert not schema_validator().is_valid(value)


def test_schema_rejects_invalid_category():
    value = source_issues()
    value[0]["category"] = "unknown"

    assert not schema_validator().is_valid(value)
