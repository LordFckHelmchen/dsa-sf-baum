import importlib
import json

import pytest

parser = importlib.import_module("dsa_sf_baum.parser.__main__")


def run_parser(tmp_path, monkeypatch, pages):
    manifest = {}
    for page in pages:
        name = page["name"]
        title = page["title"]
        page_type = page.get("type", "detail")
        url = page.get("url", f"https://dsa.ulisses-regelwiki.de/{name}.html")
        relative_file = page.get("file", f"data/raw/{name}.html")
        path = tmp_path / relative_file
        path.parent.mkdir(parents=True, exist_ok=True)
        if "html" in page:
            path.write_text(page["html"], encoding="utf-8")
        else:
            fields = ""
            if page.get("prereq") is not None:
                fields += f"<p><strong>Voraussetzungen:</strong> {page['prereq']}</p>"
            fields += page.get("fields", "")
            fields += "<p><strong>AP-Wert:</strong> 10 Abenteuerpunkte</p>"
            path.write_text(f"<html><h2>{title}</h2>{fields}</html>", encoding="utf-8")
        manifest[url] = {"type": page_type, "file": relative_file, "title": title}

    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "pages.json").write_text(json.dumps(manifest), encoding="utf-8")
    monkeypatch.setattr(parser, "ROOT", tmp_path)
    monkeypatch.setattr(parser, "MANIFEST", data_dir / "pages.json")
    monkeypatch.setattr(parser, "GRAPH_OUT", data_dir / "sf_graph.json")
    monkeypatch.setattr(parser, "REVIEW_OUT", data_dir / "review_list.md")
    parser.main()
    return json.loads((data_dir / "sf_graph.json").read_text(encoding="utf-8"))


def test_graph_output_ends_with_newline(tmp_path, monkeypatch):
    run_parser(tmp_path, monkeypatch, [])
    output = (tmp_path / "data" / "sf_graph.json").read_text(encoding="utf-8")
    assert output.endswith("\n")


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


def test_extract_field_ignores_technique_word_in_rule_text():
    page_html = (
        "<p><strong>Regel:</strong> Die Kampftechnik Armbrüste kann ignoriert werden.</p>"
        "<p><strong>AP-Wert:</strong> 12 Abenteuerpunkte</p>"
    )

    assert parser.extract_field(page_html, "Kampftechnik") is None


def test_parse_title_keeps_slash_in_ability_name():
    assert parser.parse_title("Präziser Schuss/Wurf I-III") == (
        "Präziser Schuss/Wurf",
        [1, 2, 3],
    )


@pytest.mark.parametrize(
    ("filename", "expected"),
    [
        ("eidechsenkrieger-stil", "Eidechsenkrieger-Stil"),
        ("geisterkrieger-stil", "Geisterkrieger-Stil"),
    ],
)
def test_page_title_uses_html_title_without_heading_or_manifest_title(filename, expected):
    html = f"<html><head><title>{expected} - DSA Regel-Wiki</title></head></html>"

    assert parser.page_title(
        html,
        {"title": None},
        f"https://dsa.ulisses-regelwiki.de/{filename}.html",
    ) == expected


def test_praeziser_schuss_source_variant_uses_stage_chain(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {
                "name": "KSF_PraeziserSchussWurf",
                "title": "Präziser Schuss/Wurf I-III",
                "prereq": (
                    "Stufe I: IN 13; Stufe II; IN 15, Präziser Schuss I; "
                    "Stufe III: IN 17, Präziser Schuss II"
                ),
            }
        ],
    )

    assert not any(node["id"] == "sfext:praeziser-schuss" for node in graph["nodes"])
    assert {(edge["source"], edge["target"], edge["kind"]) for edge in graph["edges"]} == {
        ("attr:IN", "sf:praeziser-schuss-wurf:1", "attribute"),
        ("attr:IN", "sf:praeziser-schuss-wurf:2", "attribute"),
        ("sf:praeziser-schuss-wurf:1", "sf:praeziser-schuss-wurf:2", "stage_chain"),
        ("attr:IN", "sf:praeziser-schuss-wurf:3", "attribute"),
        ("sf:praeziser-schuss-wurf:2", "sf:praeziser-schuss-wurf:3", "stage_chain"),
    }
    assert {
        edge["label"] for edge in graph["edges"] if edge["kind"] == "stage_chain"
    } == {"Präziser Schuss/Wurf I", "Präziser Schuss/Wurf II"}
    assert not any(edge.get("implicit") for edge in graph["edges"])


def test_belastungsgewoehnung_comma_stage_marker_uses_stage_chain(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {
                "name": "KSF_Belastungsgewoehnung",
                "title": "Belastungsgewöhnung I-II",
                "prereq": "Stufe I: KO 13; Stufe II, KO 15, Belastungsgewöhnung I",
            }
        ],
    )

    assert not any(node["id"] == "sfext:ko-13-stufe" for node in graph["nodes"])
    assert {(edge["source"], edge["target"], edge["kind"]) for edge in graph["edges"]} == {
        ("attr:KO", "sf:belastungsgewoehnung:1", "attribute"),
        ("attr:KO", "sf:belastungsgewoehnung:2", "attribute"),
        ("sf:belastungsgewoehnung:1", "sf:belastungsgewoehnung:2", "stage_chain"),
    }
    assert {
        edge["label"] for edge in graph["edges"] if edge["kind"] == "stage_chain"
    } == {"Belastungsgewöhnung I"}
    assert not any(edge.get("implicit") for edge in graph["edges"])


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
    assert edges[0]["label"] == "Präziser Schuss/Wurf I"
    assert not any(node["label"].startswith("SF Präziser") for node in graph["nodes"])


def test_prerequisite_link_decodes_html_entities(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {"name": "StyleA", "title": "Test-Stil", "prereq": "keine"},
            {
                "name": "Source",
                "title": "Source",
                "prereq": '<a href="StyleA.html">Fischotter &amp; Vielfraß</a>',
            },
        ],
    )

    edge = next(edge for edge in graph["edges"] if edge["target"] == "sf:source")
    assert edge["source"] == "sf:test-stil"
    assert edge["label"] == "Fischotter & Vielfraß"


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


def test_natural_language_or_prerequisite_stays_one_node(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {
                "name": "KFS_Unterwasserkampf",
                "title": "Unterwasserkampf",
                "prereq": (
                    'Das Wesen verfügt über den Vorteil <a href="vorteil.html?vorteil=Wasserlebewesen%20%28%2A%29">Wasserlebewesen</a> '
                    'oder ist ein <a href="grundregeln/daemonen.html">Dämon</a>.'
                ),
            }
        ],
    )

    edges = [edge for edge in graph["edges"] if edge["target"] == "sf:unterwasserkampf"]
    assert len(edges) == 1
    assert edges[0]["label"] == "Das Wesen verfügt über den Vorteil Wasserlebewesen oder ist ein Dämon"
    assert edges[0]["source"] == "sfext:das-wesen-verfuegt-ueber-den-vorteil-wasserlebewesen-oder-ist-ein-daemon"
    assert not any(node["id"] == "sfext:ist-ein-daemon" for node in graph["nodes"])


def test_kurze_prerequisites_create_no_edges(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [{"name": "Source", "title": "Source", "prereq": "keine"}],
    )

    assert graph["edges"] == []
    assert not any(node["label"].lower() == "keine" for node in graph["nodes"])


def test_unlinked_sf_prefix_resolves_unique_short_name(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {"name": "KSF_Ungeheuer_Taktik", "title": "Ungeheuer-Taktik (einzelne Spezies)"},
            {"name": "Source", "title": "Source", "prereq": "SF Ungeheuer-Taktik"},
        ],
    )

    edges = [edge for edge in graph["edges"] if edge["target"] == "sf:source"]
    assert len(edges) == 1
    assert edges[0]["source"] == "sf:ungeheuer-taktik-einzelne-spezies"
    assert not any(node["label"] == "SF Ungeheuer-Taktik" for node in graph["nodes"])


def test_enables_edge_resolves_articles_fallback(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {"name": "ESK_Ziel", "title": "Ziel"},
            {
                "name": "Test-Stil",
                "title": "Test-Stil",
                "prereq": "keine",
                "fields": (
                    '<p><strong>Erweiterte Kampfsonderfertigkeiten:</strong> '
                    '<a href="ESK_Ziel/articles/ziel.html">Ziel</a></p>'
                ),
            },
        ],
    )

    edge = next(edge for edge in graph["edges"] if edge["kind"] == "enables")
    assert edge["source"] == "sf:test-stil"
    assert edge["target"] == "sf:ziel"


def test_non_specific_style_prerequisite_uses_generic_placeholder(tmp_path, monkeypatch):
    text = "ein Kampfstil; Voraussetzungen für den zweiten Kampfstil müssen erfüllt sein"
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {
                "name": "KSF_kampfstilKombination",
                "title": "Kampfstil-Kombination",
                "prereq": text,
            }
        ],
    )

    assert not any("zweiten Kampfstil" in node["label"] for node in graph["nodes"])
    assert any(
        node["id"] == "sfext:passende-kampfstilsonderfertigkeit"
        and node["label"] == "passende Kampfstilsonderfertigkeit"
        for node in graph["nodes"]
    )
    assert {(edge["source"], edge["target"], edge["label"]) for edge in graph["edges"]} == {
        (
            "sfext:passende-kampfstilsonderfertigkeit",
            "sf:kampfstil-kombination",
            "passende Kampfstilsonderfertigkeit",
        )
    }
    review = (tmp_path / "data" / "review_list.md").read_text(encoding="utf-8")
    assert text in review


def test_generic_placeholder_removed_when_enables_exists(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {"name": "Extended", "title": "Extended", "prereq": "passende Kampfstilsonderfertigkeit"},
            {
                "name": "Style",
                "title": "Test-Stil",
                "prereq": "keine",
                "fields": (
                    '<p><strong>Erweiterte Kampfsonderfertigkeiten:</strong> '
                    '<a href="Extended.html">Extended</a></p>'
                ),
            },
        ],
    )

    assert not any("passende Kampfstilsonderfertigkeit" in edge["label"] for edge in graph["edges"])
    assert not any(node["label"] == "passende Kampfstilsonderfertigkeit" for node in graph["nodes"])
    assert any(edge["kind"] == "enables" for edge in graph["edges"])


def test_generic_placeholder_kept_without_enables_and_noted(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [{"name": "Extended", "title": "Extended", "prereq": "passende Kampfstilsonderfertigkeit"}],
    )

    assert any(edge["label"] == "passende Kampfstilsonderfertigkeit" for edge in graph["edges"])
    review = (tmp_path / "data" / "review_list.md").read_text(encoding="utf-8")
    assert "Generic style prerequisite without concrete style link" in review


def test_adersin_source_rule_corrects_matching_style_links(tmp_path, monkeypatch):
    table = (
        '<table><tr><td><strong>Passender Kampfstil: </strong></td>'
        '<td><a href="al-drakorhim-stil.html">Alter Adersin-Stil</a></td></tr></table>'
    )
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {"name": "al-drakorhim-stil", "title": "Al’Drakorhim-Stil", "prereq": "keine"},
            {"name": "alter-adersin-stil", "title": "Alter Adersin-Stil", "prereq": "keine"},
            {"name": "Vorbeiziehen", "title": "Vorbeiziehen", "prereq": "keine", "fields": table},
            {"name": "Windmuehle", "title": "Windmühle", "prereq": "keine", "fields": table},
        ],
    )

    enables = [edge for edge in graph["edges"] if edge["kind"] == "enables"]
    assert {(edge["source"], edge["target"], edge["label"]) for edge in enables} == {
        ("sf:alter-adersin-stil", "sf:vorbeiziehen", "Alter Adersin-Stil"),
        ("sf:alter-adersin-stil", "sf:windmuehle", "Alter Adersin-Stil"),
    }
    assert not any(edge["source"] == "sf:al-drakorhim-stil" for edge in enables)


def test_sefirasab_source_rule_corrects_truncated_matching_style_label(tmp_path, monkeypatch):
    table = (
        '<table><tr><td><strong>Passender Kampfstil: </strong></td>'
        '<td><a href="SF_Kampfstilsonderfertigkeiten/bewaffnete-kampfstile/sefirasab-stil.html">Sefirasab-Sti</a></td></tr></table>'
    )
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {
                "name": "SF_Kampfstilsonderfertigkeiten/bewaffnete-kampfstile/sefirasab-stil",
                "title": "Sefirasab-Stil",
                "prereq": "keine",
            },
            {
                "name": "ESF_Versteckte_Klinge",
                "title": "Versteckte Klinge",
                "prereq": "keine",
                "fields": table,
            },
        ],
    )

    edge = next(edge for edge in graph["edges"] if edge["kind"] == "enables")
    assert edge["source"] == "sf:sefirasab-stil"
    assert edge["target"] == "sf:versteckte-klinge"
    assert edge["label"] == "Sefirasab-Stil"


def test_matching_style_label_decodes_html_entities(tmp_path, monkeypatch):
    table = (
        '<table><tr><td><strong>Passender Kampfstil: </strong></td>'
        '<td><a href="StyleA.html">Fischotter &amp; Vielfraß</a></td></tr></table>'
    )
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {"name": "StyleA", "title": "Test-Stil", "prereq": "keine"},
            {"name": "Extended", "title": "Extended", "prereq": "KK 13", "fields": table},
        ],
    )

    edge = next(edge for edge in graph["edges"] if edge["kind"] == "enables")
    assert edge["label"] == "Fischotter & Vielfraß"


def test_matching_style_table_adds_enables_edges_without_duplicates(tmp_path, monkeypatch):
    table = (
        '<table><tr><td><strong>Passender Kampfstil: </strong></td>'
        '<td><a href="StyleA.html">Test-Stil</a></td></tr>'
        '<tr><td></td><td><a href="StyleB.html">Other-Stil</a></td></tr>'
        '<tr><td></td><td><a href="Missing.html">Missing-Stil</a></td></tr></table>'
    )
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {
                "name": "StyleA",
                "title": "Test-Stil",
                "prereq": "keine",
                "fields": (
                    '<p><strong>Erweiterte Kampfsonderfertigkeiten:</strong> '
                    '<a href="Extended.html">Extended</a></p>'
                ),
            },
            {"name": "StyleB", "title": "Other-Stil"},
            {"name": "Extended", "title": "Extended", "prereq": "KK 13", "fields": table},
        ],
    )

    enables = [edge for edge in graph["edges"] if edge["kind"] == "enables"]
    assert len([edge for edge in enables if edge["source"] == "sf:test-stil" and edge["target"] == "sf:extended"]) == 1
    assert len([edge for edge in enables if edge["source"] == "sf:other-stil" and edge["target"] == "sf:extended"]) == 1
    assert any(edge["label"] == "Missing-Stil" and edge["target"] == "sf:extended" for edge in enables)
    review = (tmp_path / "data" / "review_list.md").read_text(encoding="utf-8")
    assert "Matching style not in crawled pages" in review


def test_graph_edges_use_canonical_order(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {"name": "Alpha", "title": "Alpha", "prereq": "Beta"},
            {"name": "Beta", "title": "Beta"},
            {"name": "Zulu", "title": "Zulu", "prereq": "Alpha"},
        ],
    )

    keys = [
        (
            edge["source"],
            edge["target"],
            edge["kind"],
            edge["mode"],
            edge.get("label", ""),
            bool(edge.get("implicit")),
        )
        for edge in graph["edges"]
    ]
    assert keys == sorted(keys)


def test_matching_style_paragraph_adds_enables_edges(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {"name": "StyleA", "title": "Test-Stil", "prereq": "keine"},
            {
                "name": "Extended",
                "title": "Extended",
                "prereq": "KK 13",
                "fields": (
                    '<p><strong>Passende Kampfstile:</strong> '
                    '<a href="StyleA.html">Test-Stil</a></p>'
                ),
            },
        ],
    )

    edge = next(edge for edge in graph["edges"] if edge["kind"] == "enables")
    assert edge["source"] == "sf:test-stil"
    assert edge["target"] == "sf:extended"
    assert edge["label"] == "Test-Stil"


def test_multi_stage_reference_without_stage_creates_edges_for_each_stage(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {"name": "KSF_Ausfall", "title": "Ausfall I-II"},
            {
                "name": "Machtvoller_Ausfall",
                "title": "Machtvoller Ausfall",
                "prereq": '<a href="KSF_Ausfall.html">Ausfall</a>',
            },
        ],
    )

    edges = [edge for edge in graph["edges"] if edge["target"] == "sf:machtvoller-ausfall"]
    assert {edge["source"] for edge in edges} == {"sf:ausfall:1", "sf:ausfall:2"}
    assert not any(node["id"] == "sf:ausfall" for node in graph["nodes"])
    review = (tmp_path / "data" / "review_list.md").read_text(encoding="utf-8")
    assert "Ambiguous stage reference without stage number: 'Ausfall'" not in review


def test_linked_multi_stage_reference_with_suffix_creates_edges_for_each_stage(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {"name": "KSF_Finte", "title": "Finte I-III"},
            {
                "name": "ESF_Antaeuschen",
                "title": "Antäuschen",
                "prereq": '<a href="KSF_Finte.html">Finte I/II/III</a> (je nach Antäuschen-Stufe)',
            },
        ],
    )

    edges = [edge for edge in graph["edges"] if edge["target"] == "sf:antaeuschen"]
    assert {edge["source"] for edge in edges} == {"sf:finte:1", "sf:finte:2", "sf:finte:3"}
    assert not any(node["id"] == "sf:finte" for node in graph["nodes"])
    review = (tmp_path / "data" / "review_list.md").read_text(encoding="utf-8")
    assert "Ambiguous stage reference without stage number: 'Finte" not in review
    assert "Complex reference interpreted as finte" not in review


def test_compact_attribute_threshold_is_parsed(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {
                "name": "Windmuehle",
                "title": "Windmühle",
                "prereq": "GE 15 oder KK15",
            },
        ],
    )

    edges = [edge for edge in graph["edges"] if edge["target"] == "sf:windmuehle"]
    assert {(edge["source"], edge["mode"]) for edge in edges} == {
        ("attr:GE", "and"),
        ("attr:KK", "or"),
    }
    assert {edge["source"]: edge["label"] for edge in edges} == {
        "attr:GE": "GE ≥15",
        "attr:KK": "KK ≥15",
    }
    assert not any(node["id"] == "sfext:kk15" for node in graph["nodes"])


def test_gegenhalten_uses_canonical_parade_technique_label(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {
                "name": "KSF_Gegenhalten",
                "title": "Gegenhalten",
                "prereq": "keine",
                "fields": (
                    "<p><strong>Kampftechniken:</strong> "
                    "alle Nahkampfkampftechniken, die über einen PA-Wert verfügen</p>"
                ),
            }
        ],
    )

    node = next(node for node in graph["nodes"] if node["id"] == "sf:gegenhalten")
    assert node["techniques"] == "alle Nahkampftechniken mit Parade"


def test_weapon_restriction_labels_are_canonicalized(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {
                "name": "ESF_Meister_elfischer_Waffen",
                "title": "Meister elfischer Waffen",
                "prereq": "keine",
                "fields": (
                    "<p><strong>Kampftechniken:</strong> "
                    "alle - aber nur für Elfenwaffen</p>"
                ),
            },
            {
                "name": "SF_Kampfstilsonderfertigkeiten/bewaffnete-kampfstile/ederion-stil",
                "title": "Ederion-Stil",
                "prereq": "keine",
                "fields": (
                    "<p><strong>Kampftechniken:</strong> "
                    "alle Elfenwaffen</p>"
                ),
            },
            {
                "name": "ESF_Meister_zwergischer_Waffen",
                "title": "Meister zwergischer Waffen",
                "prereq": "keine",
                "fields": (
                    "<p><strong>Kampftechniken:</strong> "
                    "alle - aber nur für Zwergenwaffen</p>"
                ),
            },
        ],
    )

    expected = {
        "sf:meister-elfischer-waffen": "alle (nur Elfenwaffen)",
        "sf:ederion-stil": "alle (nur Elfenwaffen)",
        "sf:meister-zwergischer-waffen": "alle (nur Zwergenwaffen)",
    }
    for node_id, techniques in expected.items():
        node = next(node for node in graph["nodes"] if node["id"] == node_id)
        assert node["techniques"] == techniques


def test_composite_weapon_label_is_normalized(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {
                "name": "KSF_Schnellladen",
                "title": "Schnellladen (Kampftechnik)",
                "prereq": "FF 13",
                "fields": (
                    "<p><strong>Kampftechniken:</strong> "
                    "Armbrüste, Blasrohre, Bögen, Diskusse, Schleudern oder Wurfwaffen</p>"
                ),
            }
        ],
    )

    node = next(node for node in graph["nodes"] if node["id"] == "sf:schnellladen-kampftechnik")
    assert node["techniques"] == "Armbrüste, Blasrohre, Bögen, Diskusse, Schleudern, Wurfwaffen"


def test_singular_technique_field_is_parsed(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {
                "name": "EKS_Frontalangriff",
                "title": "Frontalangriff",
                "prereq": "keine",
                "fields": "<p><strong>Kampftechnik: </strong>Lanzen</p>",
            }
        ],
    )

    node = next(node for node in graph["nodes"] if node["id"] == "sf:frontalangriff")
    assert node["techniques"] == "Lanzen"


def test_meisterliches_ausweichen_dash_is_normalized_to_all_techniques(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {
                "name": "KSF_MeisterlichesAusweichen",
                "title": "Meisterliches Ausweichen",
                "prereq": "keine",
                "fields": "<p><strong>Kampftechniken:</strong> –</p>",
            }
        ],
    )

    node = next(node for node in graph["nodes"] if node["id"] == "sf:meisterliches-ausweichen")
    assert node["techniques"] == "alle"


def test_vinsalt_stil_uses_canonical_two_handed_swords_technique(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {
                "name": "SF_Kampfstilsonderfertigkeiten/bewaffnete-kampfstile/vinsalt-stil",
                "title": "Vinsalt-Stil",
                "prereq": "GE 13",
                "fields": (
                    "<p><strong>Kampftechniken:</strong> "
                    "Armbrüste, Fechtwaffen, Zweihänder</p>"
                ),
            }
        ],
    )

    node = next(node for node in graph["nodes"] if node["id"] == "sf:vinsalt-stil")
    assert node["techniques"] == "Armbrüste, Fechtwaffen, Zweihandschwerter"


def test_attribute_and_skill_levels_share_base_nodes(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {"name": "First", "title": "First", "prereq": "GE 13"},
            {"name": "Second", "title": "Second", "prereq": "GE 15"},
            {"name": "SkillFirst", "title": "Skill First", "prereq": "Körperbeherrschung 4"},
            {"name": "SkillSecond", "title": "Skill Second", "prereq": "Körperbeherrschung 8"},
        ],
    )

    assert {
        (node["id"], node["label"])
        for node in graph["nodes"]
        if node["type"] in {"attribute", "skill"}
    } == {
        ("attr:GE", "GE"),
        ("skill:koerperbeherrschung", "Körperbeherrschung"),
    }
    assert {
        (edge["source"], edge["target"], edge["label"])
        for edge in graph["edges"]
        if edge["kind"] in {"attribute", "skill"}
    } == {
        ("attr:GE", "sf:first", "GE ≥13"),
        ("attr:GE", "sf:second", "GE ≥15"),
        ("skill:koerperbeherrschung", "sf:skill-first", "Körperbeherrschung ≥4"),
        ("skill:koerperbeherrschung", "sf:skill-second", "Körperbeherrschung ≥8"),
    }


def test_conjunctive_attributes_create_separate_edges(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [{"name": "Meister", "title": "Meister", "prereq": "GE 13 und KK 13"}],
    )

    edges = [edge for edge in graph["edges"] if edge["target"] == "sf:meister"]
    assert {(edge["source"], edge["mode"]) for edge in edges} == {
        ("attr:GE", "and"),
        ("attr:KK", "and"),
    }
    assert not any(node["id"] == "sfext:ge-13-und-kk-13" for node in graph["nodes"])


def test_conjunctive_sf_references_create_separate_edges(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {"name": "Anführer", "title": "Anführer"},
            {"name": "Formation", "title": "Formation"},
            {
                "name": "Gefechtsformation",
                "title": "Gefechtsformation",
                "prereq": (
                    'Sonderfertigkeit <a href="Anführer.html">Anführer</a> und '
                    '<a href="Formation.html">Formation</a>'
                ),
            },
        ],
    )

    edges = [edge for edge in graph["edges"] if edge["target"] == "sf:gefechtsformation"]
    assert {edge["source"] for edge in edges} == {"sf:anfuehrer", "sf:formation"}
    assert not any(node["id"] == "sfext:anfuehrer-und-formation" for node in graph["nodes"])


@pytest.mark.parametrize("prefix", ["Sonderfertigkeit", "SF"])
def test_external_conjunctive_sf_reference_omits_prefix_from_node_label(
    tmp_path, monkeypatch, prefix
):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {"name": "Formation", "title": "Formation"},
            {
                "name": "Source",
                "title": "Source",
                "prereq": (
                    f'{prefix} <a href="Missing.html">Anführer</a> und '
                    '<a href="Formation.html">Formation</a>'
                ),
            },
        ],
    )

    node = next(node for node in graph["nodes"] if node["id"] == "sfext:anfuehrer")
    assert node["label"] == "Anführer"
    edge = next(edge for edge in graph["edges"] if edge["source"] == "sfext:anfuehrer")
    assert edge["label"] == "Anführer"


@pytest.mark.parametrize(
    ("anchor_text", "expected_label"),
    [
        ("Ungeheuer-Taktik (gleiche Spezies)", "Ungeheuer-Taktik (gleiche Spezies)"),
        ("Ungeheuer-Taktik", "Ungeheuer-Taktik"),
    ],
)
def test_sf_reference_label_preserves_source_qualifier(
    tmp_path, monkeypatch, anchor_text, expected_label
):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {"name": "KSF_Ungeheuer_Taktik", "title": "Ungeheuer-Taktik (einzelne Spezies)"},
            {
                "name": "Ungeheuer_Schlaechter",
                "title": "Ungeheuer-Schlächter (einzelne Spezies)",
                "prereq": f'SF <a href="KSF_Ungeheuer_Taktik.html">{anchor_text}</a>',
            },
        ],
    )

    edge = next(edge for edge in graph["edges"] if edge["target"] == "sf:ungeheuer-schlaechter-einzelne-spezies")
    assert edge["label"] == expected_label


def test_reference_label_preserves_weapon_technique_qualifier(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {"name": "KSF_Schnellladen", "title": "Schnellladen (Kampftechnik)"},
            {
                "name": "Eisenhagel",
                "title": "Eisenhagel I-II",
                "prereq": (
                    'Stufe I: FF 15, <a href="KSF_Schnellladen.html">'
                    'Schnellladen (Wurfwaffen)</a>'
                ),
            },
        ],
    )

    edge = next(
        edge
        for edge in graph["edges"]
        if edge["source"] == "sf:schnellladen-kampftechnik"
        and edge["target"] == "sf:eisenhagel:1"
    )
    assert edge["label"] == "Schnellladen (Wurfwaffen)"


def test_single_external_sf_reference_uses_canonical_edge_label(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {
                "name": "Source",
                "title": "Source",
                "prereq": 'SF <a href="Missing.html">Anführer</a>',
            },
        ],
    )

    edge = next(edge for edge in graph["edges"] if edge["target"] == "sf:source")
    assert edge["label"] == "Anführer"


def test_ability_name_with_und_is_not_split(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {"name": "Anführer_und_Formation", "title": "Anführer und Formation"},
            {"name": "Source", "title": "Source", "prereq": "Anführer und Formation"},
        ],
    )

    edges = [edge for edge in graph["edges"] if edge["target"] == "sf:source"]
    assert len(edges) == 1
    assert edges[0]["source"] == "sf:anfuehrer-und-formation"
    assert not any(node["id"] == "sfext:formation" for node in graph["nodes"])


def test_talent_pages_add_wiki_urls_and_unique_attribute_dependencies(tmp_path, monkeypatch):
    talent_url = "https://dsa.ulisses-regelwiki.de/talent.html?talent=K%C3%B6rperbeherrschung"
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {"name": "Source", "title": "Source", "prereq": "Körperbeherrschung 4"},
            {
                "name": "talent",
                "title": "Körperbeherrschung",
                "type": "talent",
                "url": talent_url,
                "file": "data/raw/talent-koerperbeherrschung.html",
                "html": (
                    '<div class="header">Körperbeherrschung</div>'
                    '<div class="spalte1">Probe: </div><div>GE/GE/KO</div>'
                ),
            },
        ],
    )

    skill = next(node for node in graph["nodes"] if node["id"] == "skill:koerperbeherrschung")
    assert skill["url"] == talent_url
    edges = [edge for edge in graph["edges"] if edge["target"] == "skill:koerperbeherrschung"]
    assert len(edges) == 2
    assert {
        (edge["source"], edge["kind"], edge["mode"], edge["label"])
        for edge in edges
    } == {
        ("attr:GE", "attribute", "and", "GE"),
        ("attr:KO", "attribute", "and", "KO"),
    }


def test_talent_page_without_prerequisite_reference_creates_no_skill_node(tmp_path, monkeypatch):
    graph = run_parser(
        tmp_path,
        monkeypatch,
        [
            {"name": "Source", "title": "Source", "prereq": "GE 12"},
            {
                "name": "talent",
                "title": "Überreden",
                "type": "talent",
                "url": "https://dsa.ulisses-regelwiki.de/talent.html?talent=%C3%9Cberreden",
                "file": "data/raw/talent-ueberreden.html",
                "html": (
                    '<div class="header">Überreden</div>'
                    '<div class="spalte1">Probe: </div><div>MU/IN/CH</div>'
                ),
            },
        ],
    )

    assert not any(node["id"] == "skill:ueberreden" for node in graph["nodes"])
    assert not any(edge["target"] == "skill:ueberreden" for edge in graph["edges"])
