import json
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).parents[1]
SCHEMA_PATH = ROOT / "schemas" / "graph.schema.json"
GRAPH_PATH = ROOT / "data" / "sf_graph.json"


def schema_validator() -> Draft202012Validator:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def graph() -> dict:
    return json.loads(GRAPH_PATH.read_text(encoding="utf-8"))


def test_graph_matches_json_schema():
    errors = list(schema_validator().iter_errors(graph()))
    assert not errors, "\n".join(error.message for error in errors)


def test_schema_rejects_invalid_node_type_and_edge_mode():
    value = graph()
    value["nodes"][0]["type"] = "unknown"
    value["edges"][0]["mode"] = "invalid"

    assert not schema_validator().is_valid(value)


def test_schema_requires_node_and_edge_identifiers():
    value = graph()
    del value["nodes"][0]["id"]
    del value["edges"][0]["source"]

    assert not schema_validator().is_valid(value)


def test_unterwasserkampf_includes_demon_alternative():
    edges = [
        edge for edge in graph()["edges"]
        if edge["target"] == "sf:unterwasserkampf"
    ]

    assert any(
        "Wasserlebewesen" in edge["label"] and edge["mode"] == "and"
        for edge in edges
    )
    assert any(
        "Dämon" in edge["label"] and edge["mode"] == "or"
        for edge in edges
    )
