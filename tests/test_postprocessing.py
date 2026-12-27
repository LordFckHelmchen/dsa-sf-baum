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
        },
        {
            "id": "source-fixed",
            "rule_id": "fixed-rule",
            "url": "https://example.com/fixed",
            "status": "fixed",
            "raw_text": "KK 15",
        },
    ]

    report = build_rule_report([active, fixed], issues)

    assert "Active rules: 1" in report
    assert "Fixed rules: 1" in report
    assert "`active-rule`" in report
    assert "`fixed-rule`" in report
    assert "https://example.com/active" in report
    assert "https://example.com/fixed" in report


def test_source_issue_status_matches_rule_status():
    issues = json.loads((ROOT / "data" / "source_issues.json").read_text(encoding="utf-8"))

    for rule in RULES:
        statuses = {issue["status"] for issue in issues if issue["rule_id"] == rule.id}
        expected = "open" if rule.status == "active" else "fixed"
        assert statuses == {expected}
