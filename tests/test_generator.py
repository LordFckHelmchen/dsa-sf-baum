import importlib
import json
import re

generator = importlib.import_module("dsa_sf_baum.generator.__main__")


def run_generator(tmp_path, monkeypatch, graph):
    graph_path = tmp_path / "data" / "sf_graph.json"
    graph_path.parent.mkdir(parents=True, exist_ok=True)
    graph_path.write_text(json.dumps(graph, ensure_ascii=False), encoding="utf-8")

    d3_path = tmp_path / "vendor" / "d3.min.js"
    d3_path.parent.mkdir(parents=True, exist_ok=True)
    d3_path.write_text("/* test d3 */", encoding="utf-8")

    out = tmp_path / "dist" / "sf-baum.html"
    monkeypatch.setattr(generator, "GRAPH_IN", graph_path)
    monkeypatch.setattr(generator, "D3_PATH", d3_path)
    monkeypatch.setattr(generator, "OUT", out)
    generator.main()
    return out.read_text(encoding="utf-8")


def sample_graph():
    return {
        "meta": {"source": "test", "detail_pages": 1, "nodes": 2, "edges": 1},
        "nodes": [
            {"id": "sf:alpha", "label": "Alpha", "type": "sf"},
            {"id": "attr:GE", "label": "GE", "type": "attribute"},
        ],
        "edges": [
            {
                "source": "attr:GE",
                "target": "sf:alpha",
                "kind": "attribute",
                "mode": "and",
                "label": "GE ≥13",
            }
        ],
    }


def test_generated_html_is_self_contained_without_placeholders(tmp_path, monkeypatch):
    html = run_generator(tmp_path, monkeypatch, sample_graph())

    assert "/* test d3 */" in html
    assert "<script src=" not in html
    assert "__D3__" not in html
    assert "__DATA__" not in html
    assert "__FALLBACK__" not in html
    assert "__BUILD_VERSION__" not in html
    assert "BUILD_VERSION" in html
    assert "Build " in html
    assert 'id="suggestions"' in html
    assert 'id="arrow-default"' in html


def test_generated_html_embeds_graph_and_fallback_list(tmp_path, monkeypatch):
    graph = sample_graph()
    html = run_generator(tmp_path, monkeypatch, graph)

    match = re.search(r"const GRAPH = (\{.*?\});\nconst COLORS", html, re.DOTALL)
    assert match is not None
    assert json.loads(match.group(1)) == graph
    assert "Abhängigkeiten (Liste)" in html
    assert "Alpha" in html
    assert "GE ≥13" in html


def test_details_use_edge_label_for_attribute_thresholds(tmp_path, monkeypatch):
    html = run_generator(tmp_path, monkeypatch, sample_graph())

    match = re.search(r"function prerequisitesOf\(id\) \{(.*?)\n\}", html, re.DOTALL)
    assert match is not None
    assert "l.label" in match.group(1)
    assert "p.label || p.from" in html


def test_fallback_list_uses_attribute_edge_threshold():
    fallback = generator.fallback_list(sample_graph())

    assert "GE ≥13" in fallback


def test_deselecting_node_and_background_hide_details(tmp_path, monkeypatch):
    html = run_generator(tmp_path, monkeypatch, sample_graph())

    assert "function hideDetails()" in html
    assert "const deselecting = selectedId === d.id;" in html
    assert "if (deselecting)" in html
    assert 'svg.on("click", clearSelection);' in html
    assert 'onclick="clearSelection()"' in html


def test_search_result_selection_selects_graph_node(tmp_path, monkeypatch):
    html = run_generator(tmp_path, monkeypatch, sample_graph())

    assert "function selectSearchResult(target)" in html
    assert "selectedId = target.id;" in html
    assert "searchMatches = null;" in html
    assert "selectSearchResult(target);" in html
    assert "selectSearchResult(currentMatches[matchIndex]);" in html


def test_search_suggestions_are_sorted_alphabetically(tmp_path, monkeypatch):
    html = run_generator(tmp_path, monkeypatch, sample_graph())

    match = re.search(r"function rankMatches\(query\) \{(.*?)\n\}", html, re.DOTALL)
    assert match is not None
    rank_matches = match.group(1)
    assert "a.label.localeCompare(b.label)" in rank_matches
    assert "aLabel.length" not in rank_matches
    assert "startsWith" not in rank_matches


def test_label_aware_layout_and_decluttering(tmp_path, monkeypatch):
    html = run_generator(tmp_path, monkeypatch, sample_graph())

    assert "d3.forceCollide(d => Math.max(28, d.label.length * 4)).iterations(2)" in html
    assert "labels-collapsed" in html
    assert "event.transform.k < 1" in html
    assert 'node.on("mouseover"' in html
    assert 'node.on("mouseout"' in html
    assert 'let layoutMode = "hierarchical";' in html
    assert "setLayout(layoutMode);" in html
    assert '<button id="layout-toggle">Layout: Hierarchisch</button>' in html


def test_hierarchical_layout_keeps_relevant_neighbor_labels(tmp_path, monkeypatch):
    html = run_generator(tmp_path, monkeypatch, sample_graph())

    assert ".labels-collapsed .label { visibility: hidden; }" in html
    assert 'container.classed("labels-collapsed", layoutMode === "hierarchical" || event.transform.k < 1);' in html
    assert 'container.classed("labels-collapsed", mode === "hierarchical" || d3.zoomTransform(svg.node()).k < 1);' in html
    assert ".labels-collapsed .label.highlighted" in html
    assert '.classed("highlighted", n => rel && rel.has(n.id))' in html


def test_details_group_matching_styles_without_suffix(tmp_path, monkeypatch):
    html = run_generator(tmp_path, monkeypatch, sample_graph())

    assert "Passende Kampfstil-Sonderfertigkeit" in html
    assert "matchingStyles" in html
    assert "(durch Kampfstil freigeschaltet)</li>" not in html
