"""Generate a Markdown report for weekly data updates."""

import argparse
import json
from pathlib import Path

from dsa_sf_baum.consistency import build_consistency_section
from dsa_sf_baum.postprocessing import build_rule_report


def _with_sections(report: str, *sections: str) -> str:
    for section in sections:
        if section:
            report = report.rstrip() + "\n\n" + section
    return report


def _nodes_by_id(graph: dict) -> dict[str, dict]:
    return {node["id"]: node for node in graph.get("nodes", [])}


def _detail_pages(manifest: dict) -> dict[str, dict]:
    return {
        url: entry
        for url, entry in manifest.items()
        if entry.get("type") in {"detail", "talent"}
    }


def _edge_key(edge: dict) -> tuple:
    return (edge.get("source"), edge.get("target"), edge.get("kind"), edge.get("mode"))


def _edge_label(edge: dict, nodes: dict[str, dict]) -> str:
    source = nodes.get(edge["source"], {}).get("label", edge["source"])
    target = nodes.get(edge["target"], {}).get("label", edge["target"])
    return f"{source} → {target} ({edge.get('kind', '?')}, {edge.get('mode', '?')})"


def build_report(
    old_graph: dict,
    new_graph: dict,
    old_manifest: dict,
    new_manifest: dict,
    consistency_section: str = "",
    postprocessing_section: str = "",
) -> str:
    old_nodes = _nodes_by_id(old_graph)
    new_nodes = _nodes_by_id(new_graph)
    added_node_ids = sorted(new_nodes.keys() - old_nodes.keys())
    removed_node_ids = sorted(old_nodes.keys() - new_nodes.keys())

    old_edges = {_edge_key(edge): edge for edge in old_graph.get("edges", [])}
    new_edges = {_edge_key(edge): edge for edge in new_graph.get("edges", [])}
    added_edge_keys = sorted(new_edges.keys() - old_edges.keys())
    removed_edge_keys = sorted(old_edges.keys() - new_edges.keys())

    old_detail = _detail_pages(old_manifest)
    new_detail = _detail_pages(new_manifest)
    added_pages = sorted(new_detail.keys() - old_detail.keys())
    removed_pages = sorted(old_detail.keys() - new_detail.keys())
    changed_pages = sorted(
        url for url in old_detail.keys() & new_detail.keys() if old_detail[url] != new_detail[url]
    )

    total_changes = (
        len(added_node_ids) + len(removed_node_ids)
        + len(added_edge_keys) + len(removed_edge_keys)
        + len(added_pages) + len(removed_pages) + len(changed_pages)
    )
    if total_changes == 0:
        return _with_sections(
            "# Weekly data update\n\nNo data changes detected.\n",
            consistency_section,
            postprocessing_section,
        )

    lines = [
        "# Weekly data update",
        "",
        "## Summary",
        "",
        f"- Detail pages: {len(old_detail)} → {len(new_detail)} (+{len(added_pages)}, -{len(removed_pages)}, {len(changed_pages)} changed)",
        f"- Graph nodes: {len(old_nodes)} → {len(new_nodes)} (+{len(added_node_ids)}, -{len(removed_node_ids)})",
        f"- Graph edges: {len(old_graph.get('edges', []))} → {len(new_graph.get('edges', []))} (+{len(added_edge_keys)}, -{len(removed_edge_keys)})",
        "",
    ]

    def section(title: str, items: list[str]) -> None:
        if not items:
            return
        lines.extend([f"## {title}", ""])
        lines.extend(items[:50])
        if len(items) > 50:
            lines.append(f"- … and {len(items) - 50} more")
        lines.append("")

    section("Added detail pages", [f"- {url} ({new_detail[url].get('title') or url})" for url in added_pages])
    section("Removed detail pages", [f"- {url}" for url in removed_pages])
    section("Changed detail pages", [f"- {url}" for url in changed_pages])
    section("Added nodes", [f"- {new_nodes[node_id].get('label', node_id)} (`{node_id}`)" for node_id in added_node_ids])
    section("Removed nodes", [f"- {old_nodes[node_id].get('label', node_id)} (`{node_id}`)" for node_id in removed_node_ids])
    section("Added edges", [f"- {_edge_label(new_edges[key], new_nodes)}" for key in added_edge_keys])
    section("Removed edges", [f"- {_edge_label(old_edges[key], old_nodes)}" for key in removed_edge_keys])
    return _with_sections(
        "\n".join(lines).rstrip() + "\n",
        consistency_section,
        postprocessing_section,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--old-graph", required=True, type=Path)
    parser.add_argument("--new-graph", required=True, type=Path)
    parser.add_argument("--old-manifest", required=True, type=Path)
    parser.add_argument("--new-manifest", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--review-list", type=Path)
    parser.add_argument("--source-issues", type=Path)
    args = parser.parse_args()

    old_graph = json.loads(args.old_graph.read_text(encoding="utf-8"))
    new_graph = json.loads(args.new_graph.read_text(encoding="utf-8"))
    old_manifest = json.loads(args.old_manifest.read_text(encoding="utf-8"))
    new_manifest = json.loads(args.new_manifest.read_text(encoding="utf-8"))
    consistency_section = ""
    if args.review_list:
        consistency_section = build_consistency_section(
            new_graph, new_manifest, args.review_list.read_text(encoding="utf-8")
        )
    source_issues = (
        json.loads(args.source_issues.read_text(encoding="utf-8"))
        if args.source_issues
        else []
    )
    postprocessing_section = build_rule_report(source_issues=source_issues)
    report = build_report(
        old_graph,
        new_graph,
        old_manifest,
        new_manifest,
        consistency_section,
        postprocessing_section,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
