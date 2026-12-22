import importlib
import json

import pytest

parser = importlib.import_module("dsa_sf_baum.parser.__main__")


def run_parser(tmp_path, monkeypatch, pages):
    manifest = {}
    for page in pages:
        name = page["name"]
        title = page["title"]
        url = f"https://dsa.ulisses-regelwiki.de/{name}.html"
        relative_file = f"data/raw/{name}.html"
        path = tmp_path / relative_file
        path.parent.mkdir(parents=True, exist_ok=True)
        fields = ""
        if page.get("prereq") is not None:
            fields += f"<p><strong>Voraussetzungen:</strong> {page['prereq']}</p>"
        fields += "<p><strong>AP-Wert:</strong> 10 Abenteuerpunkte</p>"
        path.write_text(f"<html><h2>{title}</h2>{fields}</html>", encoding="utf-8")
        manifest[url] = {"type": "detail", "file": relative_file, "title": title}

    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "pages.json").write_text(json.dumps(manifest), encoding="utf-8")
    monkeypatch.setattr(parser, "ROOT", tmp_path)
    monkeypatch.setattr(parser, "MANIFEST", data_dir / "pages.json")
    monkeypatch.setattr(parser, "GRAPH_OUT", data_dir / "sf_graph.json")
    monkeypatch.setattr(parser, "REVIEW_OUT", data_dir / "review_list.md")
    parser.main()
    return json.loads((data_dir / "sf_graph.json").read_text(encoding="utf-8"))


def test_html_to_text_treats_br_as_whitespace():
    text, _ = parser.html_to_text("KK 13<br><br><strong>Kampftechniken:</strong> Wurfwaffen")
    assert text == "KK 13 Kampftechniken: Wurfwaffen"


def test_extract_field_stops_at_next_field_with_br():
    page_html = (
        "<p><strong>Voraussetzungen:</strong> KK 13<br><br>"
        "<strong>Kampftechniken:</strong> Wurfwaffen</p>"
    )
    field = parser.extract_field(page_html, "Voraussetzungen")
    assert field is not None
    assert "KK 13" in field
    assert "Kampftechniken" not in field


def test_parse_title_keeps_slash_in_ability_name():
    assert parser.parse_title("Präziser Schuss/Wurf I-III") == (
        "Präziser Schuss/Wurf",
        [1, 2, 3],
    )


def test_sf_prefix_reference_resolves_to_stage_node(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {"name": "KSF_Praeziser", "title": "Präziser Schuss/Wurf I-III"},
            {
                "name": "betaeubendes-geschoss",
                "title": "Betäubendes Geschoss",
                "prereq": 'SF <a href="KSF_Praeziser.html">Präziser Schuss/Wurf I</a>',
            },
        ],
    )

    edges = [edge for edge in graph["edges"] if edge["target"] == "sf:betaeubendes-geschoss"]
    assert len(edges) == 1
    assert edges[0]["source"] == "sf:praeziser-schuss-wurf:1"
    assert edges[0]["mode"] == "and"
    assert not any(node["label"].startswith("SF Präziser") for node in graph["nodes"])


@pytest.mark.parametrize("prereq", ["Alpha / Beta", "Alpha/SF Beta"])
def test_slash_or_separator(tmp_path, monkeypatch, prereq):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {"name": "Alpha", "title": "Alpha"},
            {"name": "Beta", "title": "Beta"},
            {"name": "Source", "title": "Source", "prereq": prereq},
        ],
    )

    edges = [edge for edge in graph["edges"] if edge["target"] == "sf:source"]
    assert {edge["source"] for edge in edges} == {"sf:alpha", "sf:beta"}
    assert {edge["mode"] for edge in edges} == {"and", "or"}
