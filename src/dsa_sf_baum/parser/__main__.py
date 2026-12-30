"""Parses crawled special ability detail pages into a dependency graph.

Usage: python -m parser
Input:  data/pages.json + data/raw/*.html (from the crawler)
Output: data/sf_graph.json (nodes/edges) and data/review_list.md (unparsed items)

Prerequisite texts are split into stage groups and conditions. Each condition is
classified as an attribute threshold, a skill threshold, or a reference to another
special ability. "oder" connections are kept as alternative (or-mode) edges.
"""

import html as html_lib
import json
import re
import urllib.parse
from pathlib import Path

from dsa_sf_baum.paths import find_root
from dsa_sf_baum.postprocessing import apply_rules
from dsa_sf_baum.talents import parse_talent_page, talent_url

BASE = "https://dsa.ulisses-regelwiki.de/"
ROOT = find_root()
MANIFEST = ROOT / "data" / "pages.json"
GRAPH_OUT = ROOT / "data" / "sf_graph.json"
REVIEW_OUT = ROOT / "data" / "review_list.md"

TAG_RE = re.compile(r"<[^>]+>")
ANCHOR_RE = re.compile(r'<a\s+[^>]*href="([^"]+)"[^>]*>(.*?)</a>', re.DOTALL | re.IGNORECASE)
HEADING_RE = re.compile(r"<h[12][^>]*>(.*?)</h[12]>", re.DOTALL | re.IGNORECASE)
STAGE_RE = re.compile(r"Stufe\s+([IVX]+)\s*:", re.IGNORECASE)
TITLE_STAGE_RE = re.compile(r"^(.*?)\s+(I{1,3})(?:-(I{1,3}))?$")
ATTR_RE = re.compile(r"^([A-Z]{2})\s+(\d{1,2})$")
SKILL_RE = re.compile(r"^([A-Za-zÄÖÜäöü][A-Za-zÄÖÜäöü\s/-]*?)\s+(\d{1,2})$")
SF_STAGE_RE = re.compile(r"^(.*?)(?:\s+(I{1,3}))?$")
ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50}


def roman_to_int(roman: str) -> int:
    values = [ROMAN[c] for c in roman.upper()]
    total = 0
    for i, value in enumerate(values):
        if i + 1 < len(values) and values[i + 1] > value:
            total -= value
        else:
            total += value
    return total


def int_to_roman(number: int) -> str:
    result = ""
    for value, numeral in [(10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]:
        while number >= value:
            result += numeral
            number -= value
    return result


def slugify(text: str) -> str:
    text = text.lower()
    for source, target in [("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")]:
        text = text.replace(source, target)
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def strip_tags(fragment: str) -> str:
    return TAG_RE.sub("", fragment)


def html_to_text(fragment: str) -> tuple[str, dict[str, str]]:
    # <br> separators must become whitespace, otherwise adjacent text runs together
    fragment = re.sub(r"<br\s*/?>", " ", fragment, flags=re.IGNORECASE)
    links: dict[str, str] = {}

    def replace_anchor(match: re.Match) -> str:
        text = html_lib.unescape(strip_tags(match.group(2)))
        text = re.sub(r"\s+", " ", text).strip()
        if text and text not in links:
            links[text] = urllib.parse.urljoin(BASE, match.group(1))
        return text

    fragment = ANCHOR_RE.sub(replace_anchor, fragment)
    text = html_lib.unescape(strip_tags(fragment))
    return re.sub(r"\s+", " ", text).strip(), links


# Known field labels. Some wiki pages separate fields with <br><br> instead of
# </p><p>, so a field must end at the next known field label as well as at </p>.
FIELD_NAMES = [
    "Regel", "Erschwernis", "Voraussetzungen", "Voraussetzung",
    "Erweiterte Kampfsonderfertigkeiten", "Kampftechniken", "AP-Wert",
    "Anmerkung", "Errata", "Publikation(en)", "Publikationen",
]
FIELD_BOUNDARY = (
    r"(?:</p>|<strong>\s*(?:" + "|".join(re.escape(name) for name in FIELD_NAMES) + r")\s*:)"
)


def extract_field(page_html: str, field: str) -> str | None:
    pattern = re.compile(
        r"<strong>\s*" + re.escape(field) + r"\s*:\s*</strong>(.*?)(?=" + FIELD_BOUNDARY + r")",
        re.DOTALL | re.IGNORECASE,
    )
    match = pattern.search(page_html)
    if match:
        return match.group(1)
    # fallback: plain text search between this field and the next known field
    text, _ = html_to_text(page_html)
    field_match = re.search(r"\b" + re.escape(field) + r"\s*:", text, re.IGNORECASE)
    if field_match is None:
        return None
    next_field = re.search(
        r"(?:" + "|".join(re.escape(name) for name in FIELD_NAMES) + r")\s*:",
        text[field_match.end():],
    )
    if next_field is None:
        return None
    start = field_match.end()
    return text[start:start + next_field.start()].lstrip(" :")


def extract_matching_styles(page_html: str) -> str | None:
    match = re.search(
        r"<strong>\s*Passender Kampfstil\s*:\s*</strong>(.*?)</table>",
        page_html,
        re.DOTALL | re.IGNORECASE,
    )
    fragment = match.group(1) if match else page_html
    normalized, _ = apply_rules(fragment, scope="matching_style_field")
    if match:
        return normalized
    return normalized if normalized != page_html else None


def page_title(page_html: str, entry: dict, url: str) -> str:
    heading = HEADING_RE.search(page_html)
    if heading:
        text = strip_tags(heading.group(1)).strip()
        if text:
            return html_lib.unescape(text)
    if entry.get("title"):
        return html_lib.unescape(entry["title"])
    normalized, applied = apply_rules(page_html, scope="page_title")
    if applied:
        return normalized
    # fallback: derive the name from the URL file name (some pages have no heading)
    name = urllib.parse.unquote(urllib.parse.urlparse(url).path.rsplit("/", 1)[-1])
    name = re.sub(r"\.html$", "", name)
    name = re.sub(r"^(KSF|KSDF|eKSF|EKS|ESF|ESK|KFS|SF)_", "", name, flags=re.IGNORECASE)
    return name.replace("_", " ")


def parse_title(title: str) -> tuple[str, list[int]]:
    match = TITLE_STAGE_RE.match(title.strip())
    if not match:
        return title.strip(), []
    base = match.group(1).strip()
    first = roman_to_int(match.group(2))
    last = roman_to_int(match.group(3)) if match.group(3) else first
    return base, list(range(first, last + 1))


def split_stage_groups(text: str) -> list[tuple[str | None, str]]:
    matches = list(STAGE_RE.finditer(text))
    if not matches:
        return [(None, text)]
    groups = []
    for i, match in enumerate(matches):
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        groups.append((match.group(1).upper(), text[start:end].strip(" ;,")))
    return groups


def main() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    detail_pages = {url: entry for url, entry in manifest.items() if entry.get("type") == "detail"}
    talent_pages = {url: entry for url, entry in manifest.items() if entry.get("type") == "talent"}

    # first pass: build the index of all known special abilities
    sf_index: dict[str, dict] = {}
    url_to_slug: dict[str, str] = {}
    for url, entry in sorted(detail_pages.items()):
        page_html = (ROOT / entry["file"]).read_text(encoding="utf-8")
        title = page_title(page_html, entry, url)
        base, stages = parse_title(title)
        slug = slugify(base)
        sf_index[slug] = {"slug": slug, "base": base, "stages": stages, "url": url, "title": title}
        url_to_slug[url] = slug

    nodes: dict[str, dict] = {}
    edges: list[dict] = []
    review: list[str] = []

    def add_node(node_id: str, label: str, node_type: str, **extra) -> None:
        if node_id not in nodes:
            nodes[node_id] = {"id": node_id, "label": label, "type": node_type}
        node = nodes[node_id]
        for key, value in extra.items():
            if value is not None:
                node[key] = value

    def resolve_sf_reference(
        raw: str, links: dict[str, str], current_slug: str
    ) -> list[tuple[str, str, str]]:
        """Resolve a condition to stage-specific node references."""
        text = re.sub(r"^(?:Sonderfertigkeit|SF)\s+", "", raw, flags=re.IGNORECASE).strip()
        match = SF_STAGE_RE.match(text)
        base = match.group(1).strip()
        stage = match.group(2).upper() if match.group(2) else None

        target_url = links.get(raw) or links.get(text) or links.get(base)
        if target_url is None:
            anchor_text, _ = apply_rules(text, scope="link_resolution")
            target_url = links.get(anchor_text)
        slug = None
        stages: list[int] = []
        if target_url and target_url in url_to_slug:
            slug = url_to_slug[target_url]
            stages = sf_index[slug]["stages"]
        elif slugify(base) in sf_index:
            slug = slugify(base)
            stages = sf_index[slug]["stages"]
        if slug is None:
            # complex references like "Finte I/II/III (je nach Antäuschen-Stufe)":
            # resolve by the longest known ability name at the start of the text
            text_slug = slugify(text)
            candidates = [s for s in sf_index if text_slug == s or text_slug.startswith(s + "-")]
            if not candidates and "-" in text_slug:
                reverse = [s for s in sf_index if s.startswith(text_slug + "-")]
                if len(reverse) == 1:
                    candidates = reverse
            if candidates:
                slug = max(candidates, key=len)
                stages = sf_index[slug]["stages"]
                review.append(f"Complex reference interpreted as {slug}: '{raw}'")

        if slug is None:
            node_id = f"sfext:{slugify(base)}"
            add_node(node_id, text, "external", external=True)
            return [(node_id, text, "sf")]

        base_label = sf_index[slug]["base"]
        edge_kind = "stage_chain" if slug == current_slug else "sf"
        if stage:
            return [(f"sf:{slug}:{roman_to_int(stage)}", f"{base_label} {stage}", edge_kind)]
        if len(stages) > 1:
            return [
                (f"sf:{slug}:{number}", f"{base_label} {int_to_roman(number)}", edge_kind)
                for number in stages
            ]
        return [(f"sf:{slug}", base_label, edge_kind)]

    def is_standalone_condition(raw: str, links: dict[str, str]) -> bool:
        text = raw.strip().rstrip(".;").strip()
        if not text:
            return False
        if re.search(r"\s+und\s+", text, flags=re.IGNORECASE):
            return all(
                is_standalone_condition(part, links)
                for part in re.split(r"\s+und\s+", text, flags=re.IGNORECASE)
            )
        normalized, _ = apply_rules(text, scope="condition_text")
        if ATTR_RE.match(normalized) or SKILL_RE.match(normalized):
            return True
        without_prefix = re.sub(
            r"^(?:Sonderfertigkeit|SF)\s+", "", text, flags=re.IGNORECASE
        ).strip()
        anchor, _ = apply_rules(text, scope="link_resolution")
        candidates = {text, without_prefix, anchor}
        if any(candidate in links for candidate in candidates):
            return True
        if any(slugify(candidate) in sf_index for candidate in candidates if candidate):
            return True
        return not re.search(r"\s", text)

    def classify_condition(raw: str, links: dict[str, str], current_slug: str) -> list[dict] | None:
        text = raw.strip().rstrip(".;").strip()
        text, _ = apply_rules(text, scope="condition_text")
        if not text:
            return None
        if (
            ";" in text
            and re.search(r"\bKampfstil\b", text, flags=re.IGNORECASE)
            and re.search(r"\bVoraussetzungen\b", text, flags=re.IGNORECASE)
        ):
            review.append(f"Non-specific style prerequisite normalized: '{raw}'")
            text = "passende Kampfstilsonderfertigkeit"
        attr = ATTR_RE.match(text)
        if attr:
            key, value = attr.group(1), attr.group(2)
            node_id = f"attr:{key}"
            add_node(node_id, key, "attribute")
            return [{"node": node_id, "kind": "attribute", "label": f"{key} ≥{value}"}]
        skill = SKILL_RE.match(text)
        if skill and not re.fullmatch(r"(I|II|III)", skill.group(2)):
            name, value = skill.group(1).strip(), skill.group(2)
            node_id = f"skill:{slugify(name)}"
            add_node(node_id, name, "skill")
            return [{"node": node_id, "kind": "skill", "label": f"{name} ≥{value}"}]
        if re.search(r"[A-Za-zÄÖÜäöü]", text):
            conditions = []
            resolved = resolve_sf_reference(text, links, current_slug)
            source_label = re.sub(
                r"^(?:Sonderfertigkeit|SF)\s+", "", text, flags=re.IGNORECASE
            ).strip()
            for node_id, label, edge_kind in resolved:
                node_type = "external" if node_id.startswith("sfext:") else "sf"
                add_node(node_id, label, node_type)
                conditions.append({
                    "node": node_id,
                    "kind": edge_kind,
                    "label": source_label if len(resolved) == 1 else label,
                })
            return conditions
        return None

    def conjunctive_conditions(
        raw: str, links: dict[str, str], current_slug: str
    ) -> list[dict] | None:
        if not re.search(r"\s+und\s+", raw, flags=re.IGNORECASE):
            return None
        parts = re.split(r"\s+und\s+", raw, flags=re.IGNORECASE)
        for part in parts:
            text = re.sub(
                r"^(?:Sonderfertigkeit|SF)\s+", "", part.strip(), flags=re.IGNORECASE
            ).strip()
            normalized, _ = apply_rules(text, scope="condition_text")
            attr = ATTR_RE.match(normalized)
            skill = SKILL_RE.match(normalized)
            if attr or (skill and not re.fullmatch(r"(I|II|III)", skill.group(2))):
                continue
            match = SF_STAGE_RE.match(text)
            base = match.group(1).strip() if match else text
            anchor, _ = apply_rules(text, scope="link_resolution")
            if not any(key in links for key in (part.strip(), text, base, anchor)):
                return None
        groups = [classify_condition(part, links, current_slug) or [] for part in parts]
        if not all(groups):
            return None
        return [condition for group in groups for condition in group]

    # second pass: parse every detail page
    for url, entry in sorted(detail_pages.items()):
        page_html = (ROOT / entry["file"]).read_text(encoding="utf-8")
        page_html, _ = apply_rules(page_html, scope="page_html")
        title = page_title(page_html, entry, url)
        base, stages = parse_title(title)
        slug = slugify(base)

        prereq_html = extract_field(page_html, "Voraussetzungen") or extract_field(page_html, "Voraussetzung")
        if prereq_html is None:
            # still register the ability so it shows up in the graph
            if stages:
                for number in stages:
                    add_node(f"sf:{slug}:{number}", f"{base} {int_to_roman(number)}", "sf", url=url)
            else:
                add_node(f"sf:{slug}", base, "sf", url=url)
            review.append(f"No prerequisites given (field missing): {title} ({url})")
            prereq_text = ""
            links = {}
            groups = []
            page_stages = []
        else:
            prereq_text, links = html_to_text(prereq_html)
            prereq_text, _ = apply_rules(prereq_text, scope="prerequisite_text")
            groups = split_stage_groups(prereq_text)
            page_stages = [roman_to_int(g[0]) for g in groups if g[0]] if len(groups) > 1 or groups[0][0] else stages

        ap_html = extract_field(page_html, "AP-Wert")
        ap_text = html_to_text(ap_html)[0] if ap_html else None
        tech_html = extract_field(page_html, "Kampftechniken")
        tech_text = html_to_text(tech_html)[0] if tech_html else None
        if tech_text:
            tech_text, _ = apply_rules(tech_text, scope="technique_text")

        def target_node(stage_roman: str | None) -> tuple[str, str]:
            if stage_roman:
                number = roman_to_int(stage_roman)
                return f"sf:{slug}:{number}", f"{base} {stage_roman.upper()}"
            if len(stages) > 1 and page_stages:
                # single group without stage marker on a multi-stage page: use first stage
                number = page_stages[0]
                return f"sf:{slug}:{number}", f"{base} {int_to_roman(number)}"
            return f"sf:{slug}", base

        explicit_chains: set[tuple[str, str]] = set()
        for stage_roman, group_text in groups:
            node_id, label = target_node(stage_roman)
            add_node(node_id, label, "sf", url=url, ap=ap_text, techniques=tech_text)
            if group_text.strip().lower().rstrip(".") in {"keine", "n/a", "—"}:
                continue  # explicitly no prerequisites
            for part in re.split(r"\s*,\s*", group_text):
                part = part.strip()
                if not part:
                    continue
                part_links = {
                    anchor: url for anchor, url in links.items() if anchor in part
                }
                alternatives = re.split(r"\s+oder\s+|\s+/\s+|/(?=\s*SF\s+)", part, flags=re.IGNORECASE)
                if len(alternatives) > 1 and part_links and not all(
                    is_standalone_condition(alternative, part_links) for alternative in alternatives
                ):
                    alternatives = [part]
                for alt_index, alternative in enumerate(alternatives):
                    mode = "or" if alt_index > 0 else "and"
                    conditions = conjunctive_conditions(alternative, links, slug)
                    if conditions is not None:
                        mode = "and"
                    else:
                        conditions = classify_condition(alternative, links, slug)
                    if not conditions and re.search(r"\s+und\s+", alternative, re.IGNORECASE):
                        # try splitting conjunctive conditions that did not classify as a whole
                        for sub in re.split(r"\s+und\s+", alternative, flags=re.IGNORECASE):
                            sub_conditions = classify_condition(sub, links, slug) or []
                            for sub_condition in sub_conditions:
                                label = sub_condition.get("label", sub.strip())
                                edges.append({"source": sub_condition["node"], "target": node_id,
                                              "kind": sub_condition["kind"], "mode": "and", "label": label})
                                if sub_condition["kind"] == "stage_chain":
                                    explicit_chains.add((sub_condition["node"], node_id))
                        continue
                    if not conditions:
                        review.append(f"Unparseable: '{alternative.strip()}' in {title} ({url})")
                        continue
                    for condition in conditions:
                        label = condition.get("label", alternative.strip())
                        edges.append({"source": condition["node"], "target": node_id,
                                      "kind": condition["kind"], "mode": mode, "label": label})
                        if condition["kind"] == "stage_chain":
                            explicit_chains.add((condition["node"], node_id))

        # implicit stage chains where the previous stage is not named explicitly
        if len(page_stages) > 1:
            for i in range(1, len(page_stages)):
                prev_id = f"sf:{slug}:{page_stages[i - 1]}"
                next_id = f"sf:{slug}:{page_stages[i]}"
                if prev_id in nodes and next_id in nodes and (prev_id, next_id) not in explicit_chains:
                    edges.append({"source": prev_id, "target": next_id, "kind": "stage_chain",
                                  "mode": "and", "implicit": True})

        # Extended combat abilities listed on fighting style pages are unlocked
        # by the style: model them as "enables" edges from the style (the
        # prerequisite) to the extended ability (the dependent SF).
        enables_html = extract_field(page_html, "Erweiterte Kampfsonderfertigkeiten")
        if enables_html:
            _, enables_links = html_to_text(enables_html)
            source_ids = [f"sf:{slug}:{number}" for number in stages] if stages else [f"sf:{slug}"]
            for anchor_text, target_url in sorted(enables_links.items()):
                label = anchor_text.replace("++", "").strip()
                target_slug = url_to_slug.get(target_url)
                if not target_slug:
                    # some links point to /articles/ subpages; fall back to the
                    # top-level page of the same prefix (ESK_X/articles/y -> ESK_X.html)
                    path = urllib.parse.urlparse(target_url).path.strip("/")
                    first_segment = path.split("/")[0]
                    if "/" in path and not first_segment.endswith(".html"):
                        target_slug = url_to_slug.get(BASE + first_segment + ".html")
                if target_slug:
                    target_stages = sf_index[target_slug]["stages"]
                    target_base = sf_index[target_slug]["base"]
                    if len(target_stages) > 1:
                        target_id = f"sf:{target_slug}"
                        add_node(target_id, target_base, "sf", url=target_url)
                        review.append(f"Ambiguous extended ability reference without stage: '{label}' on {title}")
                    elif target_stages:
                        target_id = f"sf:{target_slug}:{target_stages[0]}"
                        add_node(target_id, f"{target_base} {int_to_roman(target_stages[0])}", "sf", url=target_url)
                    else:
                        target_id = f"sf:{target_slug}"
                        add_node(target_id, target_base, "sf", url=target_url)
                else:
                    target_id = f"sfext:{slugify(label)}"
                    add_node(target_id, label, "external", external=True, url=target_url)
                    review.append(f"Extended ability target not in crawled pages: '{label}' ({target_url})")
                for source_id in source_ids:
                    if source_id in nodes:
                        edges.append({"source": source_id, "target": target_id,
                                      "kind": "enables", "mode": "and", "label": label})

        matching_styles_html = extract_matching_styles(page_html)
        if matching_styles_html:
            _, matching_style_links = html_to_text(matching_styles_html)
            target_ids = [f"sf:{slug}:{number}" for number in stages] if stages else [f"sf:{slug}"]
            for target_id in target_ids:
                if target_id not in nodes:
                    if stages:
                        number = int(target_id.rsplit(":", 1)[1])
                        add_node(target_id, f"{base} {int_to_roman(number)}", "sf", url=url)
                    else:
                        add_node(target_id, base, "sf", url=url)
            for anchor_text, style_url in sorted(matching_style_links.items()):
                style_slug = url_to_slug.get(style_url)
                if not style_slug:
                    path = urllib.parse.urlparse(style_url).path.strip("/")
                    first_segment = path.split("/")[0]
                    if "/" in path and not first_segment.endswith(".html"):
                        style_slug = url_to_slug.get(BASE + first_segment + ".html")
                if not style_slug:
                    review.append(f"Matching style not in crawled pages: '{anchor_text}' ({style_url})")
                    style_id = f"sfext:{slugify(style_url)}"
                    if style_id not in nodes:
                        add_node(style_id, anchor_text, "external", external=True, url=style_url)
                else:
                    style_stages = sf_index[style_slug]["stages"]
                    style_base = sf_index[style_slug]["base"]
                    if len(style_stages) > 1:
                        style_id = f"sf:{style_slug}"
                        if style_id not in nodes:
                            add_node(style_id, style_base, "sf", url=style_url)
                        review.append(f"Ambiguous matching style reference without stage: '{anchor_text}' on {title}")
                    elif style_stages:
                        style_id = f"sf:{style_slug}:{style_stages[0]}"
                        if style_id not in nodes:
                            add_node(style_id, f"{style_base} {int_to_roman(style_stages[0])}", "sf", url=style_url)
                    else:
                        style_id = f"sf:{style_slug}"
                        if style_id not in nodes:
                            add_node(style_id, style_base, "sf", url=style_url)
                for target_id in target_ids:
                    edges.append({"source": style_id, "target": target_id,
                                  "kind": "enables", "mode": "and", "label": anchor_text})

    talent_requirements: dict[str, set[str]] = {}
    talent_names: dict[str, str] = {}
    for url, entry in sorted(talent_pages.items()):
        page_html = (ROOT / entry["file"]).read_text(encoding="utf-8")
        parsed = parse_talent_page(page_html, url)
        if parsed is None:
            review.append(f"Talent page could not be parsed: {url}")
            continue
        name, attributes = parsed
        node_id = f"skill:{slugify(name)}"
        talent_names[node_id] = name
        talent_requirements.setdefault(node_id, set()).update(attributes)

    for node_id, name in sorted(talent_names.items()):
        if node_id not in nodes:
            continue
        add_node(node_id, name, "skill", url=talent_url(name))
        for attribute in sorted(talent_requirements[node_id]):
            source_id = f"attr:{attribute}"
            add_node(source_id, attribute, "attribute")
            edges.append({
                "source": source_id,
                "target": node_id,
                "kind": "attribute",
                "mode": "and",
                "label": attribute,
            })

    seen_enables = set()
    unique_edges = []
    for edge in edges:
        if edge["kind"] == "enables":
            key = (edge["source"], edge["target"])
            if key in seen_enables:
                continue
            seen_enables.add(key)
        unique_edges.append(edge)
    edges = unique_edges

    # Generic style placeholders (e.g. "passende Kampfstilsonderfertigkeit")
    # are redundant where a concrete "enables" edge from a fighting style
    # already exists. Drop those edges, keep the others and note them in the
    # review list so no information is silently lost.
    enables_targets = {e["target"] for e in edges if e["kind"] == "enables"}

    def is_generic_style_placeholder(node_id: str) -> bool:
        node = nodes.get(node_id)
        if not node or node["type"] != "external":
            return False
        label = node["label"].lower()
        return ("kampfstil" in label or "kampf-" in label) and (
            "passend" in label or "ein kampfstil" in label
        )

    kept_edges = []
    for edge in edges:
        source = edge["source"]
        if is_generic_style_placeholder(source):
            if edge["target"] in enables_targets:
                continue  # redundant: a concrete style link already exists
            review.append(
                f"Generic style prerequisite without concrete style link: "
                f"'{nodes[source]['label']}' -> {nodes[edge['target']]['label']}"
            )
        kept_edges.append(edge)
    edges = sorted(
        kept_edges,
        key=lambda edge: (
            edge["source"],
            edge["target"],
            edge["kind"],
            edge["mode"],
            edge.get("label", ""),
            bool(edge.get("implicit")),
        ),
    )

    connected = {e["source"] for e in edges} | {e["target"] for e in edges}
    nodes = {
        node_id: node
        for node_id, node in nodes.items()
        if not (is_generic_style_placeholder(node_id) and node_id not in connected)
    }

    graph = {
        "meta": {
            "source": "DSA Regel-Wiki (dsa.ulisses-regelwiki.de)",
            "detail_pages": len(detail_pages),
            "nodes": len(nodes),
            "edges": len(edges),
        },
        "nodes": sorted(nodes.values(), key=lambda n: n["id"]),
        "edges": edges,
    }
    GRAPH_OUT.write_text(json.dumps(graph, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    lines = ["# Review list", "", "Items not processed automatically:", ""]
    lines += [f"- {item}" for item in sorted(dict.fromkeys(review))] or ["- None"]
    REVIEW_OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Graph: {len(nodes)} nodes, {len(edges)} edges from {len(detail_pages)} detail pages")
    print(f"Review list: {len(review)} items -> {REVIEW_OUT}")


if __name__ == "__main__":
    main()
