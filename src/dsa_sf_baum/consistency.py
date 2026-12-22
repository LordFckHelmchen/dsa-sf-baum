"""Source consistency checks for the weekly update report.

Compares the parsed graph and crawled-page manifest against the parser review
list to surface source inconsistencies worth reporting upstream (rule wiki):
references to pages that were never crawled and parser conflicts.
"""

import re

_URL_RE = re.compile(r"https?://[^\s)]+")
_ITEM_RE = re.compile(r"'([^']*)'")
_MAX_ENTRIES = 50


def parse_review_items(markdown: str) -> list[dict]:
    """Parse review list bullets into structured items.

    Each item has ``kind`` (text before the first colon), ``item`` (first
    single-quoted span), ``url`` (first URL, if any) and ``raw`` (full line).
    """
    items = []
    for line in markdown.splitlines():
        if not line.startswith("- "):
            continue
        raw = line[2:].strip()
        if not raw or raw == "None":
            continue
        kind, _, rest = raw.partition(":")
        if not rest:
            kind, rest = "Other", raw
        match = _ITEM_RE.search(rest)
        url_match = _URL_RE.search(rest)
        items.append(
            {
                "kind": kind.strip(),
                "item": match.group(1) if match else "",
                "url": url_match.group(0) if url_match else None,
                "raw": raw,
            }
        )
    return items


def find_uncrawled_external_nodes(graph: dict, manifest: dict) -> list[dict]:
    """Return external graph nodes whose URL is not in the crawled manifest."""
    return [
        node
        for node in graph.get("nodes", [])
        if node.get("external") and node.get("url") and node["url"] not in manifest
    ]


def _list(lines: list[str]) -> list[str]:
    rendered = [f"- {line}" for line in lines[:_MAX_ENTRIES]]
    if len(lines) > _MAX_ENTRIES:
        rendered.append(f"- … and {len(lines) - _MAX_ENTRIES} more")
    return rendered


def build_consistency_section(graph: dict, manifest: dict, review_markdown: str) -> str:
    """Build the Markdown consistency section for the update report."""
    items = parse_review_items(review_markdown)
    missing = [item for item in items if "not in crawled pages" in item["kind"]]
    conflicts = [item for item in items if item not in missing]
    uncrawled = find_uncrawled_external_nodes(graph, manifest)

    if not items and not uncrawled:
        return "## Source consistency checks\n\nNo consistency issues found.\n"

    lines = [
        "## Source consistency checks",
        "",
        f"- Parser review items: {len(items)}",
        f"- External nodes without crawled page: {len(uncrawled)}",
        "",
    ]
    if missing or uncrawled:
        lines.extend(["### Missing source pages", ""])
        lines.extend(_list([item["raw"] for item in missing]))
        lines.extend(
            _list(
                [
                    f"{node.get('label', node['id'])} (`{node['id']}`) references uncrawled page {node['url']}"
                    for node in uncrawled
                ]
            )
        )
        lines.append("")
    if conflicts:
        lines.extend(["### Parser conflicts", ""])
        lines.extend(_list([item["raw"] for item in conflicts]))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
