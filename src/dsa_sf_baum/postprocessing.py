"""Rule-based normalization for known source data irregularities."""

import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass


@dataclass(frozen=True)
class Rule:
    id: str
    description: str
    transform: Callable[[str], str]
    status: str = "active"


def _normalize_attribute_threshold(text: str) -> str:
    match = re.fullmatch(r"([A-Z]{2})(\d{1,2})", text)
    if not match:
        return text
    return f"{match.group(1)} {match.group(2)}"


RULES = [
    Rule(
        id="normalize-attribute-threshold-spacing",
        description="Normalize compact attribute thresholds such as `KK15` to `KK 15`.",
        transform=_normalize_attribute_threshold,
    )
]


def apply_rules(text: str, rules: Iterable[Rule] | None = None) -> tuple[str, list[str]]:
    applied = []
    for rule in RULES if rules is None else rules:
        if rule.status != "active":
            continue
        updated = rule.transform(text)
        if updated != text:
            text = updated
            applied.append(rule.id)
    return text, applied


def build_rule_report(
    rules: Iterable[Rule] | None = None,
    source_issues: Iterable[dict] | None = None,
) -> str:
    rules_list = sorted(RULES if rules is None else rules, key=lambda rule: rule.id)
    issues_list = sorted(source_issues or [], key=lambda issue: issue.get("id", ""))
    active = [rule for rule in rules_list if rule.status == "active"]
    fixed = [rule for rule in rules_list if rule.status == "fixed"]
    lines = [
        "## Post-processing rules",
        "",
        f"- Active rules: {len(active)}",
        f"- Fixed rules: {len(fixed)}",
        "",
    ]
    for title, items in [("Active", active), ("Fixed", fixed)]:
        lines.extend([f"### {title} rules", ""])
        if not items:
            lines.append("- None")
        for rule in items:
            lines.append(f"- `{rule.id}` — {rule.description}")
            for issue in issues_list:
                if issue.get("rule_id") != rule.id:
                    continue
                lines.append(
                    f"  - {issue.get('url', '')} — `{issue.get('raw_text', '')}` "
                    f"(`{issue.get('id', '')}`, {issue.get('status', '')})"
                )
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
