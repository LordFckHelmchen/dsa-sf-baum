import json
from pathlib import Path

from dsa_sf_baum.postprocessing import RULES, Rule, apply_rules, build_rule_report

ROOT = Path(__file__).parents[1]
RULE_ID = "normalize-attribute-threshold-spacing"


def test_compact_attribute_rule_contract():
    rule = next(rule for rule in RULES if rule.id == RULE_ID)

    assert rule.status == "active"
    assert apply_rules("KK15") == ("KK 15", [RULE_ID])
    assert apply_rules("KK 15") == ("KK 15", [])


def test_nahkampfkampftechniken_rule_contract():
    rule = next(rule for rule in RULES if rule.id == "normalize-nahkampfkampftechniken")
    text = "alle Nahkampfkampftechniken, die über einen PA-Wert verfügen"

    assert rule.scope == "technique_text"
    assert apply_rules(text, scope="technique_text") == (
        "alle Nahkampftechniken, die über einen PA-Wert verfügen",
        [rule.id],
    )
    assert apply_rules("alle Nahkampftechniken", scope="technique_text") == (
        "alle Nahkampftechniken",
        [],
    )
    assert apply_rules(text) == (text, [])


def test_vinsalt_stil_technique_label_rule_contract():
    rule = next(rule for rule in RULES if rule.id == "normalize-vinsalt-stil-technique-label")
    text = "Armbrüste, Fechtwaffen, Zweihänder"

    assert rule.scope == "technique_text"
    assert apply_rules(text, scope="technique_text") == (
        "Armbrüste, Fechtwaffen, Zweihandschwerter",
        [rule.id],
    )
    assert apply_rules("Armbrüste, Fechtwaffen, Zweihandschwerter", scope="technique_text") == (
        "Armbrüste, Fechtwaffen, Zweihandschwerter",
        [],
    )
    assert apply_rules(text) == (text, [])
    assert apply_rules("Zweihänder", scope="technique_text") == ("Zweihänder", [])


def test_vinsalt_stil_source_issue_is_recorded():
    issues = json.loads((ROOT / "data" / "source_issues.json").read_text(encoding="utf-8"))
    issue = next(issue for issue in issues if issue["rule_id"] == "normalize-vinsalt-stil-technique-label")

    assert issue["category"] == "error"
    assert issue["url"] == "https://dsa.ulisses-regelwiki.de/SF_Kampfstilsonderfertigkeiten/bewaffnete-kampfstile/vinsalt-stil.html"
    assert issue["field"] == "Kampftechniken"
    assert issue["raw_text"] == "Armbrüste, Fechtwaffen, Zweihänder"
    assert issue["status"] == "open"
    assert "Kodex des Schwertes" in issue["description"]
    assert "331" in issue["description"]


def test_praeziser_schuss_short_name_rule_contract():
    rule = next(rule for rule in RULES if rule.id == "normalize-praeziser-schuss-reference")
    text = "IN 15, Präziser Schuss I; Stufe III: IN 17, Präziser Schuss II"

    assert rule.scope == "condition_text"
    assert apply_rules(text) == (
        "IN 15, Präziser Schuss/Wurf I; Stufe III: IN 17, Präziser Schuss/Wurf II",
        [rule.id],
    )
    assert apply_rules("Präziser Schuss/Wurf I") == ("Präziser Schuss/Wurf I", [])


def test_stage_marker_rule_contract():
    rule = next(rule for rule in RULES if rule.id == "normalize-stage-marker-semicolon")
    text = "Stufe I: IN 13; Stufe II; IN 15"

    assert rule.scope == "prerequisite_text"
    assert apply_rules(text, scope="prerequisite_text") == (
        "Stufe I: IN 13; Stufe II: IN 15",
        [rule.id],
    )
    assert apply_rules(text, scope="condition_text") == (text, [])


def test_stage_marker_comma_rule_contract():
    rule = next(rule for rule in RULES if rule.id == "normalize-stage-marker-comma")
    text = "Stufe I: KO 13; Stufe II, KO 15"

    assert rule.scope == "prerequisite_text"
    assert apply_rules(text, scope="prerequisite_text") == (
        "Stufe I: KO 13; Stufe II: KO 15",
        [rule.id],
    )
    assert apply_rules(text, scope="condition_text") == (text, [])


def test_rule_report_lists_active_and_fixed_rules():
    active = Rule("active-rule", "Active description", lambda text: text.upper())
    fixed = Rule("fixed-rule", "Fixed description", lambda text: text, status="fixed")
    issues = [
        {
            "id": "source-active",
            "rule_id": "active-rule",
            "url": "https://example.com/active",
            "status": "open",
            "raw_text": "KK15",
            "category": "error",
        },
        {
            "id": "source-fixed",
            "rule_id": "fixed-rule",
            "url": "https://example.com/fixed",
            "status": "fixed",
            "raw_text": "KK 15",
            "category": "variant",
        },
    ]

    report = build_rule_report([active, fixed], issues)

    assert "Active rules: 1" in report
    assert "Fixed rules: 1" in report
    assert "`active-rule`" in report
    assert "`fixed-rule`" in report
    assert "https://example.com/active" in report
    assert "https://example.com/fixed" in report
    assert "error" in report
    assert "variant" in report


def test_source_issue_status_matches_rule_status():
    issues = json.loads((ROOT / "data" / "source_issues.json").read_text(encoding="utf-8"))

    for rule in RULES:
        statuses = {issue["status"] for issue in issues if issue["rule_id"] == rule.id}
        expected = "open" if rule.status == "active" else "fixed"
        assert statuses == {expected}


def test_source_issues_are_sorted_by_id():
    issues = json.loads((ROOT / "data" / "source_issues.json").read_text(encoding="utf-8"))
    ids = [issue["id"] for issue in issues]

    assert ids == sorted(ids)


def test_rule_report_sorts_source_issues_by_id():
    rule = Rule("rule", "Description", lambda text: text)
    issues = [
        {"id": "z-issue", "rule_id": "rule", "url": "https://example.com/z"},
        {"id": "a-issue", "rule_id": "rule", "url": "https://example.com/a"},
    ]

    report = build_rule_report([rule], issues)

    assert report.index("a-issue") < report.index("z-issue")


def test_link_suffix_rule_contract():
    rule = next(rule for rule in RULES if rule.id == "strip-trailing-parenthetical-for-link-resolution")
    text = "Finte I/II/III (je nach Antäuschen-Stufe)"

    assert rule.scope == "link_resolution"
    assert apply_rules(text, scope="link_resolution") == ("Finte I/II/III", [rule.id])
    assert apply_rules(text, scope="condition_text") == (text, [])


def test_adersin_matching_style_link_rule_contract():
    rule = next(rule for rule in RULES if rule.id == "normalize-adersin-matching-style-link")
    html = '<a href="SF_Kampfstilsonderfertigkeiten/al-drakorhim-stil.html">Alter Adersin-Stil</a>'
    expected = html.replace("al-drakorhim-stil.html", "alter-adersin-stil.html")

    assert rule.scope == "matching_style_field"
    assert apply_rules(html, scope="matching_style_field") == (expected, [rule.id])
    assert apply_rules(expected, scope="matching_style_field") == (expected, [])
    assert apply_rules(html, scope="condition_text") == (html, [])


def test_sefirasab_truncated_label_rule_contract():
    rule = next(rule for rule in RULES if rule.id == "normalize-sefirasab-matching-style-label")
    html = '<a href="SF_Kampfstilsonderfertigkeiten/bewaffnete-kampfstile/sefirasab-stil.html">Sefirasab-Sti</a>'
    expected = html.replace("Sefirasab-Sti", "Sefirasab-Stil")

    assert rule.scope == "matching_style_field"
    assert apply_rules(html, scope="matching_style_field") == (expected, [rule.id])
    assert apply_rules(expected, scope="matching_style_field") == (expected, [])
    assert apply_rules(html, scope="condition_text") == (html, [])


def test_html_title_rule_contract():
    rule = next(rule for rule in RULES if rule.id == "extract-html-title-for-missing-heading")
    html = "<html><head><title>Eidechsenkrieger-Stil - DSA Regel-Wiki</title></head></html>"
    empty = "<html><head></head></html>"

    assert rule.scope == "page_title"
    assert apply_rules(html, scope="page_title") == ("Eidechsenkrieger-Stil", [rule.id])
    assert apply_rules(empty, scope="page_title") == (empty, [])
    assert apply_rules(html, scope="condition_text") == (html, [])


def test_matching_style_rule_contract():
    rule = next(rule for rule in RULES if rule.id == "normalize-matching-style-field")
    html = '<p><strong>Passende Kampfstile:</strong> <a href="StyleA.html">Test-Stil</a></p>'

    assert rule.scope == "matching_style_field"
    assert apply_rules(html, scope="matching_style_field") == (
        '<a href="StyleA.html">Test-Stil</a>',
        [rule.id],
    )
    assert apply_rules(html, scope="condition_text") == (html, [])
