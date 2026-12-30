from dsa_sf_baum.update_report import build_report


def sample_inputs():
    old_graph = {
        "nodes": [{"id": "sf:alpha", "label": "Alpha", "type": "sf"}],
        "edges": [],
    }
    new_graph = {
        "nodes": [
            {"id": "sf:alpha", "label": "Alpha", "type": "sf"},
            {"id": "sf:beta", "label": "Beta", "type": "sf"},
        ],
        "edges": [
            {"source": "sf:alpha", "target": "sf:beta", "kind": "sf", "mode": "and", "label": "Alpha"}
        ],
    }
    old_manifest = {
        "https://example.com/Alpha.html": {"type": "detail", "title": "Alpha", "file": "data/raw/Alpha.html"}
    }
    new_manifest = {
        **old_manifest,
        "https://example.com/Beta.html": {"type": "detail", "title": "Beta", "file": "data/raw/Beta.html"},
    }
    return old_graph, new_graph, old_manifest, new_manifest


def test_build_report_summarizes_changes():
    old_graph, new_graph, old_manifest, new_manifest = sample_inputs()
    report = build_report(old_graph, new_graph, old_manifest, new_manifest)

    assert "Detail pages: 1 → 2" in report
    assert "Graph nodes: 1 → 2" in report
    assert "Graph edges: 0 → 1" in report
    assert "Added detail pages" in report
    assert "https://example.com/Beta.html" in report
    assert "Added nodes" in report
    assert "Beta" in report
    assert "Added edges" in report
    assert "Alpha → Beta" in report


def test_build_report_no_changes():
    old_graph, _, old_manifest, _ = sample_inputs()
    report = build_report(old_graph, old_graph, old_manifest, old_manifest)
    assert "No data changes detected." in report


def test_build_report_appends_consistency_section():
    old_graph, _, old_manifest, _ = sample_inputs()
    section = "## Source consistency checks\n\nNo consistency issues found.\n"
    report = build_report(old_graph, old_graph, old_manifest, old_manifest, section)
    assert "No data changes detected." in report
    assert section.strip() in report


def test_build_report_appends_postprocessing_section():
    old_graph, _, old_manifest, _ = sample_inputs()
    section = "## Post-processing rules\n\n- Active rules: 1\n"
    report = build_report(
        old_graph,
        old_graph,
        old_manifest,
        old_manifest,
        postprocessing_section=section,
    )
    assert section.strip() in report


def test_build_report_includes_talent_pages():
    old_graph, new_graph, old_manifest, new_manifest = sample_inputs()
    talent_url = "https://example.com/talent.html?talent=K%C3%B6rperbeherrschung"
    new_manifest[talent_url] = {
        "type": "talent",
        "title": "Körperbeherrschung",
        "file": "data/raw/talent-koerperbeherrschung.html",
    }

    report = build_report(old_graph, new_graph, old_manifest, new_manifest)

    assert "Detail pages: 1 → 3" in report
    assert talent_url in report
