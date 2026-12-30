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

    match = re.search(r"const GRAPH = (\{.*?\});\nconst TECHNIQUE_FILTER", html, re.DOTALL)
    assert match is not None
    assert json.loads(match.group(1)) == graph
    assert "Abhängigkeiten (Liste)" in html
    assert "Alpha" in html
    assert "GE ≥13" in html


def test_legend_separates_node_and_edge_symbols(tmp_path, monkeypatch):
    html = run_generator(tmp_path, monkeypatch, sample_graph())

    legend = html.split('<div class="legend">', 1)[1].split("</header>", 1)[0]
    assert "<strong>Knoten:</strong>" in legend
    assert "<strong>Kanten:</strong>" in legend
    assert legend.count('class="edge-symbol') == 3
    assert 'class="edge-symbol or"' in legend
    assert 'class="edge-symbol enables"' in legend
    assert "Voraussetzung" in legend
    assert "ODER-Alternative (gestrichelt)" in legend
    assert "Enables-Kante (durch Kampfstil freigeschaltet)" in legend
    assert '<span class="legend-item"><span class="dot" style="background:#a371f7"></span>Kampfstil</span>' in legend
    assert "Orange = ODER-Alternative" not in html


def test_or_edges_are_neutral_and_dashed(tmp_path, monkeypatch):
    html = run_generator(tmp_path, monkeypatch, sample_graph())

    assert ".link.or { stroke: #3a4653; stroke-dasharray: 2 2; }" in html
    marker = re.search(r'<marker id="arrow-or".*?</marker>', html, re.DOTALL)
    assert marker is not None
    assert 'fill="#3a4653"' in marker.group(0)
    assert 'fill="#b58900"' not in marker.group(0)


def test_fighting_style_nodes_have_a_distinct_color(tmp_path, monkeypatch):
    graph = sample_graph()
    graph["nodes"] = [
        {
            "id": "sf:style",
            "label": "Style",
            "type": "sf",
            "url": "https://dsa.ulisses-regelwiki.de/SF_Kampfstilsonderfertigkeiten/bewaffnete-kampfstile/style.html",
        },
        {
            "id": "sf:extended",
            "label": "Extended",
            "type": "sf",
            "url": "https://dsa.ulisses-regelwiki.de/SF_Erweitertekampfstilsonderfertigkeiten/extended.html",
        },
    ]
    graph["edges"] = []

    html = run_generator(tmp_path, monkeypatch, graph)

    assert 'const FIGHTING_STYLE_URL_SEGMENT = "SF_Kampfstilsonderfertigkeiten/";' in html
    assert 'const FIGHTING_STYLE_COLOR = "#a371f7";' in html
    assert "function isFightingStyle(d)" in html
    assert "function nodeColor(d)" in html
    assert 'return isFightingStyle(d) ? FIGHTING_STYLE_COLOR : COLORS[d.type] || "#8b949e";' in html
    assert '.attr("fill", nodeColor)' in html


def test_details_use_edge_label_for_attribute_thresholds(tmp_path, monkeypatch):
    html = run_generator(tmp_path, monkeypatch, sample_graph())

    match = re.search(r"function prerequisitesOf\(id\) \{(.*?)\n\}", html, re.DOTALL)
    assert match is not None
    assert "l.label" in match.group(1)
    assert "p.label || p.from" in html


def test_fallback_list_uses_attribute_edge_threshold():
    fallback = generator.fallback_list(sample_graph())

    assert "GE ≥13" in fallback


def implicit_stage_graph():
    graph = sample_graph()
    graph["nodes"] = [
        {"id": "sf:ausfall:1", "label": "Ausfall I", "type": "sf"},
        {"id": "sf:ausfall:2", "label": "Ausfall II", "type": "sf"},
    ]
    graph["edges"] = [
        {
            "source": "sf:ausfall:1",
            "target": "sf:ausfall:2",
            "kind": "stage_chain",
            "mode": "and",
            "implicit": True,
        }
    ]
    return graph


def test_implicit_stage_chain_is_rendered_as_real_prerequisite(tmp_path, monkeypatch):
    graph = implicit_stage_graph()

    html = run_generator(tmp_path, monkeypatch, graph)
    fallback = generator.fallback_list(graph)

    assert '"implicit": true' in html
    assert "stroke-dasharray: 4 3" not in html
    assert "d.implicit" not in html
    assert "Gestrichelte Kanten = implizite Stufenkette" not in html
    assert "(implizite Stufenkette)" not in html
    assert "implizit" not in fallback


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


def test_layout_and_decluttering(tmp_path, monkeypatch):
    html = run_generator(tmp_path, monkeypatch, sample_graph())

    assert "d3.forceCollide(d => (d.type === \"sf\" ? 9 : 6) + 8).iterations(2)" in html
    assert "labels-collapsed" in html
    assert "event.transform.k < 1" in html
    assert 'node.on("mouseover"' in html
    assert 'node.on("mouseout"' in html
    assert 'let layoutMode = "radial";' in html
    assert "setLayout(layoutMode);" in html
    assert '<button id="layout-toggle">Layout: Radial</button>' in html


def test_hierarchical_layout_keeps_relevant_neighbor_labels(tmp_path, monkeypatch):
    html = run_generator(tmp_path, monkeypatch, sample_graph())

    assert ".labels-collapsed .label { visibility: hidden; }" in html
    assert 'container.classed("labels-collapsed", layoutMode === "hierarchical" || layoutMode === "radial" || event.transform.k < 1);' in html
    assert 'container.classed("labels-collapsed", mode === "hierarchical" || mode === "radial" || d3.zoomTransform(svg.node()).k < 1);' in html
    assert ".labels-collapsed .label.highlighted" in html
    assert '.classed("highlighted", n => rel && rel.has(n.id))' in html


def test_details_group_matching_styles_without_suffix(tmp_path, monkeypatch):
    html = run_generator(tmp_path, monkeypatch, sample_graph())

    assert "Passende Kampfstil-Sonderfertigkeit" in html
    assert "matchingStyles" in html
    assert "(durch Kampfstil freigeschaltet)</li>" not in html


def test_normalize_techniques_uses_base_names_and_aliases():
    assert generator.normalize_techniques("Schwerter (nur Kusliker Säbel)") == {"Schwerter"}
    assert generator.normalize_techniques("Zweihänder") == {
        "Zweihandhiebwaffen",
        "Zweihandschwerter",
    }
    assert generator.normalize_techniques("Schleudern oder Wurfwaffen") == {
        "Schleudern",
        "Wurfwaffen",
    }
    assert generator.normalize_techniques("–") == set()
    assert generator.normalize_techniques("alle") == set()
    assert generator.normalize_techniques("alle Nahkampftechniken") == set()
    assert generator.normalize_techniques("alle Fernkampftechniken") == set()
    assert generator.normalize_techniques("alle Zweihandwaffen") == set()
    assert generator.collective_techniques("alle Nahkampftechniken") == {"alle Nahkampftechniken"}
    assert generator.collective_techniques("alle") == {"alle"}
    assert generator.collective_techniques("alle Kampftechniken (außer Lanzen)") == {
        "alle Kampftechniken (außer Lanzen)"
    }
    assert generator.normalize_techniques("je nach Kampfstil") == set()


def test_technique_filter_includes_recursive_prerequisites_and_other():
    graph = {
        "nodes": [
            {"id": "sf:advanced", "label": "Advanced", "type": "sf", "techniques": "Schwerter"},
            {"id": "sf:intermediate", "label": "Intermediate", "type": "sf", "techniques": "Raufen"},
            {"id": "attr:GE", "label": "GE", "type": "attribute"},
            {"id": "attr:KL", "label": "KL", "type": "attribute"},
            {"id": "sf:descendant", "label": "Descendant", "type": "sf", "techniques": "Dolche"},
            {"id": "sf:two-handed", "label": "Two handed", "type": "sf", "techniques": "Zweihänder"},
            {"id": "sf:none", "label": "None", "type": "sf"},
            {"id": "sf:placeholder", "label": "Placeholder", "type": "sf", "techniques": "–"},
        ],
        "edges": [
            {"source": "attr:GE", "target": "sf:intermediate", "kind": "attribute", "mode": "and"},
            {"source": "sf:intermediate", "target": "sf:advanced", "kind": "sf", "mode": "and"},
            {"source": "sf:advanced", "target": "sf:descendant", "kind": "enables", "mode": "and"},
            {"source": "attr:GE", "target": "sf:none", "kind": "attribute", "mode": "and"},
            {"source": "sf:none", "target": "sf:placeholder", "kind": "sf", "mode": "and"},
        ],
    }

    result = generator.technique_filter(graph)

    assert result["Schwerter"] == ["attr:GE", "sf:advanced", "sf:intermediate"]
    assert "sf:descendant" not in result["Schwerter"]
    assert result["Zweihandhiebwaffen"] == ["sf:two-handed"]
    assert result["Zweihandschwerter"] == ["sf:two-handed"]
    assert result["Zweihänder"] == ["sf:two-handed"]
    assert result["Andere"] == ["attr:GE", "sf:none", "sf:placeholder"]
    assert "attr:KL" not in result["Andere"]


def test_collective_technique_options_come_from_raw_data():
    graph = {
        "nodes": [
            {"id": "sf:melee", "label": "Melee", "type": "sf", "techniques": "alle Nahkampftechniken"},
            {"id": "sf:qualified", "label": "Qualified", "type": "sf", "techniques": "alle (nur improvisierte Waffen)"},
            {"id": "sf:two", "label": "Two", "type": "sf", "techniques": "Zweihänder"},
            {"id": "sf:none", "label": "None", "type": "sf"},
        ],
        "edges": [],
    }

    result = generator.technique_filter(graph)

    assert result["alle Nahkampftechniken"] == ["sf:melee"]
    assert result["alle (nur improvisierte Waffen)"] == ["sf:qualified"]
    assert result["Zweihänder"] == ["sf:two"]
    assert result["Andere"] == ["sf:none"]


def test_base_filter_does_not_expand_collective_techniques():
    graph = {
        "nodes": [
            {"id": "sf:blaster", "label": "Blaster", "type": "sf", "techniques": "Blasrohre"},
            {"id": "sf:dragon", "label": "Dragon", "type": "sf", "techniques": "alle"},
            {"id": "sf:birkholt-stil", "label": "Birkholt", "type": "sf", "techniques": "Schwerter"},
        ],
        "edges": [
            {"source": "sf:birkholt-stil", "target": "sf:dragon", "kind": "enables", "mode": "and"},
        ],
    }

    result = generator.technique_filter(graph)

    assert result["Blasrohre"] == ["sf:blaster"]
    assert result["alle"] == ["sf:birkholt-stil", "sf:dragon"]


def test_advanced_search_offers_technique_multi_select(tmp_path, monkeypatch):
    graph = sample_graph()
    graph["nodes"][0]["techniques"] = "Schwerter"

    html = run_generator(tmp_path, monkeypatch, graph)

    assert '<details id="advanced-search">' in html
    assert "Erweiterte Suche" in html
    assert 'input.type = "checkbox"' in html
    assert "const TECHNIQUE_FILTER" in html
    assert "__TECHNIQUE_FILTER__" not in html
    assert "applyTechniqueFilter" in html
    assert "filteredNodeIds" in html
    assert "nodes.filter(n => isNodeVisible(n.id) && n.label.toLowerCase().includes(query))" in html
    match = re.search(r"const TECHNIQUE_FILTER = (\{.*?\});\nconst COLORS", html, re.DOTALL)
    assert match is not None
    assert json.loads(match.group(1))["Schwerter"] == ["attr:GE", "sf:alpha"]


def test_controls_and_details_share_flow_block_above_graph(tmp_path, monkeypatch):
    html = run_generator(tmp_path, monkeypatch, sample_graph())

    assert '<div id="control-panel">' in html
    panel = html.index('<div id="control-panel">')
    toolbar = html.index('<div id="toolbar">')
    details = html.index('<div id="details">')
    graph = html.index('<svg id="graph">')
    assert panel < toolbar < details < graph
    assert "flex-wrap: wrap" in html
    assert "#advanced-search .advanced-menu { position: static;" in html
    assert "#suggestions { position: static;" in html
    assert "#details { position: static;" in html
    assert "position: fixed; right: 12px" not in html


def radial_depth_graph():
    return {
        "meta": {"source": "test", "detail_pages": 1, "nodes": 9, "edges": 8},
        "nodes": [
            {"id": "attr:GE", "label": "GE", "type": "attribute"},
            {"id": "attr:KL", "label": "KL", "type": "attribute"},
            {"id": "sf:first", "label": "First", "type": "sf"},
            {"id": "sf:second", "label": "Second", "type": "sf"},
            {"id": "sf:style", "label": "Style", "type": "sf"},
            {"id": "sf:extended", "label": "Extended", "type": "sf"},
            {"id": "sf:stage:1", "label": "Stage I", "type": "sf"},
            {"id": "sf:stage:2", "label": "Stage II", "type": "sf"},
            {"id": "sfext:external", "label": "External", "type": "external"},
        ],
        "edges": [
            {"source": "attr:GE", "target": "sf:first", "kind": "attribute", "mode": "and"},
            {"source": "attr:KL", "target": "sf:first", "kind": "attribute", "mode": "and"},
            {"source": "sf:first", "target": "sf:second", "kind": "sf", "mode": "and"},
            {"source": "attr:KL", "target": "sf:second", "kind": "attribute", "mode": "and"},
            {"source": "sf:first", "target": "sf:style", "kind": "enables", "mode": "and"},
            {"source": "sf:style", "target": "sf:extended", "kind": "enables", "mode": "and"},
            {"source": "attr:GE", "target": "sf:stage:1", "kind": "attribute", "mode": "and"},
            {"source": "sf:stage:1", "target": "sf:stage:2", "kind": "stage_chain", "mode": "and"},
        ],
    }


def test_radial_depths_include_enables_for_maximum_depth():
    depths = generator.radial_depths(radial_depth_graph())

    assert depths == {
        "attr:GE": 0,
        "attr:KL": 0,
        "sf:first": 2,
        "sf:second": 3,
        "sf:style": 3,
        "sf:extended": 4,
        "sf:stage:1": 2,
        "sf:stage:2": 3,
        "sfext:external": 1,
    }


def test_radial_depths_use_deepest_enables_source():
    graph = {
        "nodes": [
            {"id": "attr:root", "label": "Root", "type": "attribute"},
            {"id": "sf:middle", "label": "Middle", "type": "sf"},
            {"id": "sf:deep", "label": "Deep", "type": "sf"},
            {"id": "sf:shallow", "label": "Shallow", "type": "sf"},
            {"id": "sf:target", "label": "Target", "type": "sf"},
        ],
        "edges": [
            {"source": "attr:root", "target": "sf:middle", "kind": "attribute", "mode": "and"},
            {"source": "sf:middle", "target": "sf:deep", "kind": "sf", "mode": "and"},
            {"source": "attr:root", "target": "sf:shallow", "kind": "attribute", "mode": "and"},
            {"source": "sf:deep", "target": "sf:target", "kind": "enables", "mode": "and"},
            {"source": "sf:shallow", "target": "sf:target", "kind": "enables", "mode": "and"},
        ],
    }

    assert generator.radial_depths(graph)["sf:target"] == 4


def test_radial_depths_start_non_root_nodes_at_ring_two():
    graph = {
        "nodes": [
            {"id": "attr:root", "label": "Attribute", "type": "attribute"},
            {"id": "skill:root", "label": "Skill", "type": "skill"},
            {"id": "sfext:root", "label": "External", "type": "external"},
            {"id": "sf:root", "label": "SF root", "type": "sf"},
            {"id": "sf:child", "label": "SF child", "type": "sf"},
        ],
        "edges": [
            {"source": "sf:root", "target": "sf:child", "kind": "sf", "mode": "and"},
            {"source": "attr:root", "target": "sf:child", "kind": "attribute", "mode": "and"},
        ],
    }

    assert generator.radial_depths(graph) == {
        "attr:root": 0,
        "skill:root": 1,
        "sfext:root": 1,
        "sf:root": 2,
        "sf:child": 3,
    }


def test_radial_layout_is_embedded_and_toggleable(tmp_path, monkeypatch):
    graph = radial_depth_graph()

    html = run_generator(tmp_path, monkeypatch, graph)

    match = re.search(r"const RADIAL_DEPTHS = (\{.*?\});", html, re.DOTALL)
    assert match is not None
    assert json.loads(match.group(1)) == generator.radial_depths(graph)
    assert "function applyRadial()" in html
    assert 'radial: "Radial"' in html
    assert "layoutModes" in html
    assert "__RADIAL_DEPTHS__" not in html


def test_radial_depths_fallback_handles_graph_without_roots():
    graph = {
        "nodes": [
            {"id": "sf:a", "label": "A", "type": "sf"},
            {"id": "sf:b", "label": "B", "type": "sf"},
        ],
        "edges": [
            {"source": "sf:a", "target": "sf:b", "kind": "sf", "mode": "and"},
            {"source": "sf:b", "target": "sf:a", "kind": "sf", "mode": "and"},
        ],
    }

    assert generator.radial_depths(graph) == {"sf:a": 2, "sf:b": 2}


def test_force_remains_available_with_d3_radial_forces(tmp_path, monkeypatch):
    html = run_generator(tmp_path, monkeypatch, sample_graph())

    assert 'const layoutModes = ["radial", "force", "hierarchical"];' in html
    assert "const simulation = d3.forceSimulation()" in html
    assert "function applyForce()" in html
    assert "applyForce();" in html
    assert "simulation.alpha(0.6)" not in html
    assert "d3.forceRadial" in html
    assert ".x(width / 2).y(height / 2)" in html
    assert 'simulation.on("tick", updatePositions);' in html
    assert "d3.forceManyBody" not in html
    assert "d3.forceCenter" not in html
    assert "radialSimulation" not in html


def test_deterministic_radial_layout_remains_available(tmp_path, monkeypatch):
    html = run_generator(tmp_path, monkeypatch, sample_graph())

    assert "function applyRadial()" in html
    assert "const maxNodesPerRing = 36;" in html
    assert "n.x = centerX + radius * Math.cos(angle)" in html
    assert "n.y = centerY + radius * Math.sin(angle)" in html
    assert 'layoutMode === "radial"' in html


def test_deterministic_radial_layout_uses_relationship_angles(tmp_path, monkeypatch):
    html = run_generator(tmp_path, monkeypatch, sample_graph())

    assert "function normalizeAngle" in html
    assert "function angleDistance" in html
    assert "function circularMean" in html
    assert "radialPreferredAngle" in html
    assert 'edge.kind === "stage_chain"' in html
    assert "bestOffset" in html


def test_enables_are_excluded_from_force_and_angular_placement(tmp_path, monkeypatch):
    html = run_generator(tmp_path, monkeypatch, sample_graph())

    assert "function isLayoutLink(edge)" in html
    assert ".links(links.filter(isLayoutLink))" in html
    radial = html.split("function applyRadial()", 1)[1].split("function fitForce()", 1)[0]
    assert 'if (edge.kind === "enables") return;' in radial


def test_enables_visibility_follows_selection_and_always_toggle(tmp_path, monkeypatch):
    html = run_generator(tmp_path, monkeypatch, sample_graph())

    assert '<input id="enables-always" type="checkbox">' in html
    assert "Enables-Kanten immer anzeigen" in html
    assert "let showEnablesAlways = false;" in html
    assert "function applyLinkVisibility()" in html
    assert "if (showEnablesAlways) return true;" in html
    assert "selectedId !== null && (sourceId === selectedId || targetId === selectedId)" in html
    styles = html.split("function applyStyles()", 1)[1].split("function hideDetails()", 1)[0]
    assert "applyLinkVisibility();" in styles
    listener = html.split("enablesAlwaysToggle.addEventListener", 1)[1].split("setLayout(layoutMode);", 1)[0]
    assert "applyStyles();" in listener
    assert "applyVisibility();" not in listener
    assert "applyForce();" not in listener
    assert "applyRadial();" not in listener


def test_all_link_endpoints_are_resolved_for_rendering(tmp_path, monkeypatch):
    html = run_generator(tmp_path, monkeypatch, sample_graph())

    assert "function resolveLinkEndpoints()" in html
    assert "resolveLinkEndpoints();" in html


def test_deterministic_radial_root_ring_uses_type_order(tmp_path, monkeypatch):
    html = run_generator(tmp_path, monkeypatch, sample_graph())

    assert "radialTypeOrder" in html
    assert "typeDifference" in html
    assert "depth === 0 ? []" in html
