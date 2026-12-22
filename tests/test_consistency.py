from dsa_sf_baum.consistency import (
    build_consistency_section,
    find_uncrawled_external_nodes,
    parse_review_items,
)

REVIEW_MD = """# Review list

Items not processed automatically:

- Matching style not in crawled pages: 'Weg des Offiziers' (https://dsa.ulisses-regelwiki.de/TSF_Weg_des_Offiziers.html)
- Extended ability target not in crawled pages: 'Drehschlag' (https://dsa.ulisses-regelwiki.de/drehschlag.html)
- Ambiguous stage reference without stage number: 'Kernschuss' (on kernschuss)
- Complex reference interpreted as finte: 'Finte I/II/III (je nach Antäuschen-Stufe)'
- No prerequisites given (field missing): Kernschuss (https://dsa.ulisses-regelwiki.de/SF_Kernschuss.html)
"""


def sample_graph_and_manifest():
    graph = {
        "nodes": [
            {"id": "sf:kernschuss", "label": "Kernschuss", "type": "sf", "url": "https://dsa.ulisses-regelwiki.de/SF_Kernschuss.html"},
            {"id": "sfext:weg-des-offiziers", "label": "Weg des Offiziers", "type": "external", "external": True, "url": "https://dsa.ulisses-regelwiki.de/TSF_Weg_des_Offiziers.html"},
            {"id": "sfext:generisch", "label": "Generisch", "type": "external", "external": True},
        ],
        "edges": [],
    }
    manifest = {
        "https://dsa.ulisses-regelwiki.de/SF_Kernschuss.html": {"type": "detail", "title": "Kernschuss"},
    }
    return graph, manifest


def test_parse_review_items_extracts_kind_item_and_url():
    items = parse_review_items(REVIEW_MD)
    assert len(items) == 5
    first = items[0]
    assert first["kind"] == "Matching style not in crawled pages"
    assert first["item"] == "Weg des Offiziers"
    assert first["url"] == "https://dsa.ulisses-regelwiki.de/TSF_Weg_des_Offiziers.html"
    ambiguous = next(i for i in items if i["kind"].startswith("Ambiguous stage"))
    assert ambiguous["item"] == "Kernschuss"
    assert ambiguous["url"] is None


def test_parse_review_items_ignores_header_and_none():
    assert parse_review_items("# Review list\n\n- None\n") == []
    assert parse_review_items("") == []


def test_find_uncrawled_external_nodes():
    graph, manifest = sample_graph_and_manifest()
    found = find_uncrawled_external_nodes(graph, manifest)
    ids = {node["id"] for node in found}
    assert ids == {"sfext:weg-des-offiziers"}


def test_consistency_section_groups_missing_pages_and_parser_conflicts():
    graph, manifest = sample_graph_and_manifest()
    section = build_consistency_section(graph, manifest, REVIEW_MD)

    assert "## Source consistency checks" in section
    assert "### Missing source pages" in section
    assert "### Parser conflicts" in section
    assert "Weg des Offiziers" in section
    assert "https://dsa.ulisses-regelwiki.de/TSF_Weg_des_Offiziers.html" in section
    assert "Drehschlag" in section
    assert "Kernschuss" in section
    assert "Finte I/II/III" in section
    # Graph cross-check: the external node URL is not in the manifest.
    assert "sfext:weg-des-offiziers" in section
    # The crawled page must not be reported as missing.
    missing_section = section.split("### Parser conflicts")[0]
    assert "SF_Kernschuss.html" not in missing_section


def test_consistency_section_without_issues():
    graph, manifest = sample_graph_and_manifest()
    graph["nodes"] = graph["nodes"][:1]
    section = build_consistency_section(graph, manifest, "# Review list\n\n- None\n")
    assert "No consistency issues found." in section
