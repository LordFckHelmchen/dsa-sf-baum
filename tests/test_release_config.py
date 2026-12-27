import json
import tomllib
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).parents[1]


def project_metadata() -> dict:
    return tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))[
        "project"
    ]


def test_release_please_manifest_matches_project_version():
    manifest = json.loads(
        (ROOT / ".release-please-manifest.json").read_text(encoding="utf-8")
    )

    assert manifest["."] == project_metadata()["version"]


def test_release_please_configures_python_package():
    config = json.loads(
        (ROOT / "release-please-config.json").read_text(encoding="utf-8")
    )
    package = config["packages"]["."]

    assert package["release-type"] == "python"
    assert package["package-name"] == project_metadata()["name"]


def test_release_workflow_uses_dedicated_token():
    workflow = (ROOT / ".github/workflows/release-please.yml").read_text(
        encoding="utf-8"
    )

    assert "googleapis/release-please-action@v4" in workflow
    assert "${{ secrets.RELEASE_PLEASE_TOKEN }}" in workflow


def test_release_json_files_match_schemas():
    for filename, schema_filename in [
        ("release-please-config.json", "release_please_config.schema.json"),
        (".release-please-manifest.json", "release_please_manifest.schema.json"),
    ]:
        value = json.loads((ROOT / filename).read_text(encoding="utf-8"))
        schema = json.loads(
            (ROOT / "schemas" / schema_filename).read_text(encoding="utf-8")
        )
        Draft202012Validator.check_schema(schema)

        errors = list(Draft202012Validator(schema).iter_errors(value))
        assert not errors, "\n".join(error.message for error in errors)
