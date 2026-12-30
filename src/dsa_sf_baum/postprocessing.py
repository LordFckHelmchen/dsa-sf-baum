"""Rule-based normalization for known source data irregularities."""

import html as html_lib
import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass


@dataclass(frozen=True)
class Rule:
    id: str
    description: str
    transform: Callable[[str], str]
    status: str = "active"
    scope: str = "condition_text"


def _normalize_attribute_threshold(text: str) -> str:
    match = re.fullmatch(r"([A-Z]{2})(\d{1,2})", text)
    if not match:
        return text
    return f"{match.group(1)} {match.group(2)}"


_TALENT_NAME_ALIASES = {"Selbestbeherrschung": "Selbstbeherrschung"}


def _normalize_talent_name(text: str) -> str:
    return _TALENT_NAME_ALIASES.get(text.strip(), text)


def _normalize_nahkampfkampftechniken(text: str) -> str:
    return re.sub(r"\balle Nahkampfkampftechniken\b", "alle Nahkampftechniken", text)


def _normalize_nahkampftechniken_mit_parade(text: str) -> str:
    return text.replace(
        "alle Nahkampftechniken, die über einen PA-Wert verfügen",
        "alle Nahkampftechniken mit Parade",
    )


_COMPOSITE_WEAPON_LABEL_RE = re.compile(r"\bSchleudern oder Wurfwaffen?\b")


def _normalize_composite_weapon_techniques(text: str) -> str:
    return _COMPOSITE_WEAPON_LABEL_RE.sub("Schleudern, Wurfwaffen", text)


_WEAPON_RESTRICTION_LABELS = {
    "alle - aber nur für Elfenwaffen": "alle (nur Elfenwaffen)",
    "alle Elfenwaffen": "alle (nur Elfenwaffen)",
    "alle - aber nur für Zwergenwaffen": "alle (nur Zwergenwaffen)",
}


def _normalize_weapon_restriction_techniques(text: str) -> str:
    for raw, canonical in _WEAPON_RESTRICTION_LABELS.items():
        text = text.replace(raw, canonical)
    return text


def _normalize_meisterliches_ausweichen_technique_label(text: str) -> str:
    return "alle" if text.strip() == "–" else text


def _normalize_vinsalt_stil_technique_label(text: str) -> str:
    return text.replace(
        "Armbrüste, Fechtwaffen, Zweihänder",
        "Armbrüste, Fechtwaffen, Zweihandschwerter",
    )


def _strip_trailing_parenthetical(text: str) -> str:
    return re.sub(r"\s*\([^)]*\)\s*$", "", text).strip()


def _normalize_praeziser_schuss_reference(text: str) -> str:
    return re.sub(
        r"\bPräziser Schuss(?=\s+I{1,3}\b)",
        "Präziser Schuss/Wurf",
        text,
    )


def _normalize_stage_marker_semicolon(text: str) -> str:
    return re.sub(r"(\bStufe\s+[IVX]+)\s*;", r"\1:", text, flags=re.IGNORECASE)


def _normalize_stage_marker_comma(text: str) -> str:
    return re.sub(r"(\bStufe\s+[IVX]+)\s*,", r"\1:", text, flags=re.IGNORECASE)


_HTML_TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.DOTALL | re.IGNORECASE)
_HTML_TAG_RE = re.compile(r"<[^>]+>")
_SINGULAR_TECHNIQUE_FIELD_RE = re.compile(
    r"(<strong>\s*)Kampftechnik(\s*:\s*</strong>)",
    re.IGNORECASE,
)


def _extract_html_title_for_missing_heading(page_html: str) -> str:
    match = _HTML_TITLE_RE.search(page_html)
    if not match:
        return page_html
    title = html_lib.unescape(_HTML_TAG_RE.sub("", match.group(1))).strip()
    title = re.sub(r"\s+-\s+DSA Regel-Wiki$", "", title, flags=re.IGNORECASE).strip()
    return title or page_html


_ADERSIN_LINK_RE = re.compile(
    r'<a\s+[^>]*href="[^"]*al-drakorhim-stil\.html"[^>]*>Alter Adersin-Stil</a>',
    re.IGNORECASE,
)
_SEFIRASAB_TRUNCATED_LABEL_RE = re.compile(
    r'(<a\s+[^>]*href="[^"]*sefirasab-stil\.html"[^>]*>)Sefirasab-Sti(?=</a>)',
    re.IGNORECASE,
)


def _normalize_singular_technique_field(page_html: str) -> str:
    return _SINGULAR_TECHNIQUE_FIELD_RE.sub(r"\g<1>Kampftechniken\2", page_html)


def _normalize_sefirasab_matching_style_label(page_html: str) -> str:
    return _SEFIRASAB_TRUNCATED_LABEL_RE.sub(r"\g<1>Sefirasab-Stil", page_html)


def _normalize_adersin_matching_style_link(page_html: str) -> str:
    return _ADERSIN_LINK_RE.sub(
        lambda match: match.group(0).replace(
            "al-drakorhim-stil.html", "alter-adersin-stil.html"
        ),
        page_html,
    )


def _normalize_matching_style_field(page_html: str) -> str:
    match = re.search(
        r"<strong>\s*Passende Kampfstile\s*:\s*</strong>(.*?)</p>",
        page_html,
        re.DOTALL | re.IGNORECASE,
    )
    return match.group(1).strip() if match else page_html


RULES = [
    Rule(
        id="normalize-attribute-threshold-spacing",
        description="Normalize compact attribute thresholds such as `KK15` to `KK 15`.",
        transform=_normalize_attribute_threshold,
    ),
    Rule(
        id="normalize-talent-name",
        description="Normalize known talent name aliases to their canonical wiki names.",
        transform=_normalize_talent_name,
        scope="talent_name",
    ),
    Rule(
        id="normalize-nahkampfkampftechniken",
        description="Correct the duplicated word in `alle Nahkampfkampftechniken` to `alle Nahkampftechniken`.",
        transform=_normalize_nahkampfkampftechniken,
        scope="technique_text",
    ),
    Rule(
        id="normalize-nahkampftechniken-mit-parade",
        description="Use the canonical `alle Nahkampftechniken mit Parade` label for the PA-value variant.",
        transform=_normalize_nahkampftechniken_mit_parade,
        scope="technique_text",
    ),
    Rule(
        id="normalize-composite-weapon-techniques",
        description="Normalize OR forms of Schleudern/Wurfwaffen to the comma-separated canonical label.",
        transform=_normalize_composite_weapon_techniques,
        scope="technique_text",
    ),
    Rule(
        id="normalize-weapon-restriction-techniques",
        description="Normalize restricted collective weapon labels to the `alle (nur ...)` form.",
        transform=_normalize_weapon_restriction_techniques,
        scope="technique_text",
    ),
    Rule(
        id="normalize-meisterliches-ausweichen-technique-label",
        description="Normalize the en-dash technique label for Meisterliches Ausweichen to `alle`.",
        transform=_normalize_meisterliches_ausweichen_technique_label,
        scope="technique_text",
    ),
    Rule(
        id="normalize-vinsalt-stil-technique-label",
        description="Correct the Vinsalt-Stil technique label to `Zweihandschwerter` as confirmed by Kodex des Schwertes, page 331.",
        transform=_normalize_vinsalt_stil_technique_label,
        scope="technique_text",
    ),
    Rule(
        id="normalize-praeziser-schuss-reference",
        description="Expand the abbreviated `Präziser Schuss` stage references to the canonical `Präziser Schuss/Wurf` name.",
        transform=_normalize_praeziser_schuss_reference,
    ),
    Rule(
        id="normalize-stage-marker-semicolon",
        description="Normalize a stage marker followed by a semicolon to the colon form expected by the parser.",
        transform=_normalize_stage_marker_semicolon,
        scope="prerequisite_text",
    ),
    Rule(
        id="normalize-stage-marker-comma",
        description="Normalize a stage marker followed by a comma to the colon form expected by the parser.",
        transform=_normalize_stage_marker_comma,
        scope="prerequisite_text",
    ),
    Rule(
        id="strip-trailing-parenthetical-for-link-resolution",
        description="Normalize linked references with a trailing parenthetical suffix for exact anchor lookup.",
        transform=_strip_trailing_parenthetical,
        scope="link_resolution",
    ),
    Rule(
        id="extract-html-title-for-missing-heading",
        description="Use the HTML title element when a detail page has no usable h1/h2 heading or manifest title.",
        transform=_extract_html_title_for_missing_heading,
        scope="page_title",
    ),
    Rule(
        id="normalize-singular-technique-field",
        description="Normalize the singular `Kampftechnik` field label to `Kampftechniken`.",
        transform=_normalize_singular_technique_field,
        scope="page_html",
    ),
    Rule(
        id="normalize-adersin-matching-style-link",
        description="Correct the Alter Adersin-Stil link target when the wiki pairs its label with the Al’Drakorhim-Stil URL.",
        transform=_normalize_adersin_matching_style_link,
        scope="matching_style_field",
    ),
    Rule(
        id="normalize-sefirasab-matching-style-label",
        description="Correct the truncated Sefirasab-Stil link text in the matching fighting style table.",
        transform=_normalize_sefirasab_matching_style_label,
        scope="matching_style_field",
    ),
    Rule(
        id="normalize-matching-style-field",
        description="Normalize the paragraph form of the matching fighting style field.",
        transform=_normalize_matching_style_field,
        scope="matching_style_field",
    ),
]


def apply_rules(
    text: str,
    rules: Iterable[Rule] | None = None,
    scope: str = "condition_text",
) -> tuple[str, list[str]]:
    applied = []
    for rule in RULES if rules is None else rules:
        if rule.status != "active" or rule.scope != scope:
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
                    f"(`{issue.get('id', '')}`, {issue.get('category', '')}, {issue.get('status', '')})"
                )
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
