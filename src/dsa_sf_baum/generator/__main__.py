"""Generates a self-contained interactive HTML visualization of the dependency graph.

Usage: python -m generator
Input:  data/sf_graph.json (from the parser), vendor/d3.min.js
Output: dist/sf-baum.html (single file, works offline)
"""

import json
import re
from collections import deque
from pathlib import Path

from dsa_sf_baum.paths import find_root
from dsa_sf_baum.version import build_version

ROOT = find_root()
GRAPH_IN = ROOT / "data" / "sf_graph.json"
D3_PATH = ROOT / "vendor" / "d3.min.js"
OUT = ROOT / "dist" / "sf-baum.html"

BASE_TECHNIQUES = (
    "Armbrüste",
    "Blasrohre",
    "Bögen",
    "Diskusse",
    "Dolche",
    "Fechtwaffen",
    "Fächer",
    "Hiebwaffen",
    "Kettenwaffen",
    "Lanzen",
    "Peitschen",
    "Raufen",
    "Schilde",
    "Schleudern",
    "Schwerter",
    "Spießwaffen",
    "Stangenwaffen",
    "Wurfwaffen",
    "Zweihandhiebwaffen",
    "Zweihandschwerter",
)
TECHNIQUE_ALIASES = {
    "Schwert": ("Schwerter",),
    "Zweihänder": ("Zweihandhiebwaffen", "Zweihandschwerter"),
    "Schleudern oder Wurfwaffen": ("Schleudern", "Wurfwaffen"),
}


def normalize_techniques(value: str | None) -> set[str]:
    if not value or not value.strip() or value.strip() == "–":
        return set()
    techniques = set()
    for item in re.split(r"\s*,\s*", value):
        base = re.sub(r"\s*\(.*$", "", item.strip()).strip()
        if base in TECHNIQUE_ALIASES:
            techniques.update(TECHNIQUE_ALIASES[base])
        elif base in BASE_TECHNIQUES:
            techniques.add(base)
    return techniques


def collective_techniques(value: str | None) -> set[str]:
    if not value:
        return set()
    labels = set()
    for item in re.split(r"\s*,\s*", value):
        raw = item.strip()
        base = re.sub(r"\s*\(.*$", "", raw).strip()
        if base.startswith("alle") or base in {"Zweihänder", "Schleudern oder Wurfwaffen"}:
            labels.add(raw)
    return labels


def prerequisite_closure(graph: dict, starts: set[str]) -> set[str]:
    incoming = {}
    for edge in graph["edges"]:
        incoming.setdefault(edge["target"], []).append(edge["source"])
    visible = set(starts)
    pending = list(starts)
    while pending:
        target = pending.pop()
        for source in incoming.get(target, []):
            if source not in visible:
                visible.add(source)
                pending.append(source)
    return visible


def radial_depths(graph: dict) -> dict[str, int]:
    start_depth = 2
    node_ids = [node["id"] for node in graph["nodes"]]
    node_types = {node["id"]: node["type"] for node in graph["nodes"]}
    base_depths = {"attribute": 0, "skill": 1, "external": 1}
    outgoing = {node_id: [] for node_id in node_ids}
    indegree = {node_id: 0 for node_id in node_ids}
    for edge in graph["edges"]:
        outgoing[edge["source"]].append(edge["target"])
        indegree[edge["target"]] += 1

    depths = {
        node_id: base_depths.get(node_types[node_id], start_depth)
        for node_id in node_ids
    }
    queue = deque(node_id for node_id in node_ids if indegree[node_id] == 0)
    processed = set()
    while queue:
        source = queue.popleft()
        processed.add(source)
        for target in outgoing[source]:
            if node_types[target] not in base_depths:
                candidate = max(start_depth, depths[source] + 1)
                depths[target] = max(depths[target], candidate)
            indegree[target] -= 1
            if indegree[target] == 0:
                queue.append(target)

    if len(processed) != len(node_ids):
        fallback_depth = max(
            (depths[node_id] for node_id in processed), default=start_depth - 1
        ) + 1
        for node_id in node_ids:
            if node_id in processed:
                continue
            if node_types[node_id] in base_depths:
                depths[node_id] = base_depths[node_types[node_id]]
            else:
                depths[node_id] = max(start_depth, fallback_depth)
    return depths


def technique_filter(graph: dict) -> dict[str, list[str]]:
    collective_options = sorted({
        label
        for node in graph["nodes"]
        if node["type"] in {"sf", "external"}
        for label in collective_techniques(node.get("techniques"))
    })
    options = sorted(set(BASE_TECHNIQUES) | set(collective_options))
    starts = {option: set() for option in (*options, "Andere")}
    for node in graph["nodes"]:
        if node["type"] not in {"sf", "external"}:
            continue
        labels = normalize_techniques(node.get("techniques")) | collective_techniques(node.get("techniques"))
        if not labels:
            if node["type"] == "sf":
                starts["Andere"].add(node["id"])
            continue
        for label in labels:
            starts[label].add(node["id"])
    return {
        option: sorted(prerequisite_closure(graph, node_ids))
        for option, node_ids in starts.items()
    }


TEMPLATE = r"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DSA SF-Baum – Abhängigkeiten der Kampf-Sonderfertigkeiten</title>
<style>
  :root { color-scheme: dark; }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: system-ui, sans-serif; background: #14181d; color: #e8eaed; }
  header { padding: 12px 16px; background: #1d232a; border-bottom: 1px solid #2c353f; }
  h1 { font-size: 18px; margin: 0 0 4px; }
  .stats, .legend { font-size: 12px; color: #9aa4b0; }
  .legend-row { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 14px; margin-top: 4px; }
  .legend-item { display: inline-flex; align-items: center; gap: 5px; }
  .dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; }
  .edge-symbol { position: relative; display: inline-block; width: 28px; height: 10px; flex: 0 0 28px; }
  .edge-symbol::before { content: ""; position: absolute; left: 0; right: 7px; top: 4px; border-top: 2px solid #3a4653; }
  .edge-symbol::after { content: ""; position: absolute; right: 0; top: 1px; border-left: 7px solid #3a4653; border-top: 4px solid transparent; border-bottom: 4px solid transparent; }
  .edge-symbol.or::before { border-top-style: dashed; }
  .edge-symbol.enables::before { border-top-color: #a371f7; }
  .edge-symbol.enables::after { border-left-color: #a371f7; }
  #control-panel { background: #1d232a; border-bottom: 1px solid #2c353f; }
  #toolbar { padding: 8px 16px; background: #1d232a; display: flex; flex-wrap: wrap; gap: 12px; align-items: center; }
  #search { background: #14181d; color: #e8eaed; border: 1px solid #2c353f; border-radius: 4px; padding: 6px 10px; width: 100%; }
  #search-wrap { position: relative; flex: 1 1 280px; min-width: 0; }
  #advanced-search { position: relative; flex: 1 1 320px; min-width: 0; }
  #advanced-search summary { cursor: pointer; font-size: 13px; }
  #advanced-search .advanced-menu { position: static; width: 100%;
                                   background: #1d232a; border: 1px solid #2c353f; border-radius: 4px; padding: 8px; }
  #advanced-search fieldset { border: 0; margin: 0; padding: 0; }
  #technique-options { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 6px 12px;
                       max-height: 240px; overflow-y: auto; }
  #technique-options label { font-size: 13px; }
  #clear-technique-filter { margin-top: 8px; background: #14181d; color: #e8eaed; border: 1px solid #2c353f;
                            border-radius: 4px; padding: 5px 8px; cursor: pointer; }
  #suggestions { position: static; width: 100%; max-height: 320px; overflow-y: auto;
                 background: #1d232a; border: 1px solid #2c353f; border-radius: 4px; display: none; }
  #suggestions .suggestion { padding: 6px 10px; cursor: pointer; font-size: 13px; }
  #suggestions .suggestion:hover, #suggestions .suggestion.active { background: #2c353f; }
  #suggestions .suggestion .type { color: #9aa4b0; font-size: 11px; margin-left: 6px; }
  #layout-toggle { background: #14181d; color: #e8eaed; border: 1px solid #2c353f; border-radius: 4px; padding: 6px 10px; cursor: pointer; }
  #enables-toggle { display: flex; align-items: center; gap: 5px; font-size: 12px; color: #9aa4b0; }
  #graph { width: 100%; height: calc(100vh - 190px); background: #14181d; }
  #details { position: static; width: auto; max-height: 40vh; overflow: auto; margin: 0 16px 12px;
             background: #1d232a; border: 1px solid #2c353f; border-radius: 8px; padding: 12px; font-size: 13px; display: none; }
  #details h2 { font-size: 15px; margin: 0 0 8px; }
  #details .close { float: right; cursor: pointer; color: #9aa4b0; }
  #details ul { padding-left: 18px; margin: 6px 0; }
  #details a { color: #7ab7f7; }
  .node { cursor: pointer; stroke: #14181d; stroke-width: 1.5px; }
  .node.dim { opacity: 0.15; }
  .link { stroke: #3a4653; stroke-opacity: 0.7; }
  .link.or { stroke: #3a4653; stroke-dasharray: 2 2; }
  .link.enables { stroke: #a371f7; }
  .node.selected { stroke: #ffffff; stroke-width: 2.5px; }
  .link.dim { stroke-opacity: 0.08; }
  .link.hl { stroke: #4f9cf9; stroke-opacity: 1; stroke-width: 2px; }
  .link.hl.enables { stroke: #a371f7; }
  .label { font-size: 10px; fill: #c7ced6; pointer-events: none; text-anchor: middle; }
  .labels-collapsed .label { visibility: hidden; }
  .labels-collapsed .label.selected,
  .labels-collapsed .label.highlighted,
  .labels-collapsed .label.hovered { visibility: visible; opacity: 1; }
  #fallback { padding: 16px; font-size: 13px; }
  #fallback li { margin-bottom: 4px; }
</style>
</head>
<body>
<header>
  <h1>DSA SF-Baum – Abhängigkeiten der Kampf-Sonderfertigkeiten</h1>
  <div class="stats" id="stats"></div>
  <div class="legend">
    <div class="legend-row">
      <strong>Knoten:</strong>
      <span class="legend-item"><span class="dot" style="background:#4f9cf9"></span>Sonderfertigkeit</span>
      <span class="legend-item"><span class="dot" style="background:#a371f7"></span>Kampfstil</span>
      <span class="legend-item"><span class="dot" style="background:#3fb950"></span>Attribut</span>
      <span class="legend-item"><span class="dot" style="background:#d29922"></span>Fertigkeit</span>
      <span class="legend-item"><span class="dot" style="background:#8b949e"></span>Extern / nicht gecrawlt</span>
    </div>
    <div class="legend-row">
      <strong>Kanten:</strong>
      <span class="legend-item"><span class="edge-symbol" aria-hidden="true"></span>Voraussetzung</span>
      <span class="legend-item"><span class="edge-symbol or" aria-hidden="true"></span>ODER-Alternative (gestrichelt)</span>
      <span class="legend-item"><span class="edge-symbol enables" aria-hidden="true"></span>Enables-Kante (durch Kampfstil freigeschaltet)</span>
    </div>
  </div>
</header>
<div id="control-panel">
<div id="toolbar">
  <button id="layout-toggle">Layout: Radial</button>
  <label id="enables-toggle"><input id="enables-always" type="checkbox"> Enables-Kanten immer anzeigen</label>
  <div id="search-wrap">
    <input id="search" type="text" autocomplete="off" aria-autocomplete="list" aria-controls="suggestions" placeholder="Sonderfertigkeit filtern … (Pfeiltasten + Enter, Esc löschen)">
    <div id="suggestions" role="listbox"></div>
  </div>
  <details id="advanced-search">
    <summary>Erweiterte Suche</summary>
    <div class="advanced-menu">
      <fieldset>
        <legend>Kampftechniken</legend>
        <div id="technique-options"></div>
      </fieldset>
      <button id="clear-technique-filter" type="button">Filter zurücksetzen</button>
    </div>
  </details>
  <span class="stats">Klicke auf einen Knoten für Details.</span>
</div>
<div id="details"><span class="close" onclick="clearSelection()">✕</span><div id="details-body"></div></div>
</div>
<svg id="graph">
  <defs>
    <marker id="arrow-default" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#3a4653"></path>
    </marker>
    <marker id="arrow-or" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#3a4653"></path>
    </marker>
    <marker id="arrow-enables" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#a371f7"></path>
    </marker>
    <marker id="arrow-hl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#4f9cf9"></path>
    </marker>
    <marker id="arrow-hl-enables" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#a371f7"></path>
    </marker>
  </defs>
</svg>
<noscript><div id="fallback">__FALLBACK__</div></noscript>
<script>__D3__</script>
<script>
const BUILD_VERSION = __BUILD_VERSION__;
const GRAPH = __DATA__;
const TECHNIQUE_FILTER = __TECHNIQUE_FILTER__;
const COLORS = { sf: "#4f9cf9", attribute: "#3fb950", skill: "#d29922", external: "#8b949e" };
const FIGHTING_STYLE_URL_SEGMENT = "SF_Kampfstilsonderfertigkeiten/";
const FIGHTING_STYLE_COLOR = "#a371f7";
const RADIAL_DEPTHS = __RADIAL_DEPTHS__;
const svg = d3.select("#graph");
const width = document.getElementById("graph").clientWidth;
const height = document.getElementById("graph").clientHeight;
const container = svg.append("g");
const layoutModes = ["radial", "force", "hierarchical"];
const layoutLabels = { radial: "Radial", force: "Force", hierarchical: "Hierarchisch" };
let layoutMode = "radial";
const zoom = d3.zoom().scaleExtent([0.2, 4]).on("zoom", (event) => {
  container.attr("transform", event.transform);
  container.classed("labels-collapsed", layoutMode === "hierarchical" || layoutMode === "radial" || event.transform.k < 1);
});
svg.call(zoom);

const nodes = GRAPH.nodes.map(d => Object.assign({}, d));
const links = GRAPH.edges.map(d => Object.assign({}, d));

function resolveLinkEndpoints() {
  const nodeById = new Map(nodes.map(node => [node.id, node]));
  links.forEach(edge => {
    if (typeof edge.source === "string") edge.source = nodeById.get(edge.source);
    if (typeof edge.target === "string") edge.target = nodeById.get(edge.target);
  });
}
resolveLinkEndpoints();

const selectedTechniques = new Set();
let filteredNodeIds = null;
let showEnablesAlways = false;

function radialRadius(d) {
  return 90 + (RADIAL_DEPTHS[d.id] || 0) * 120;
}

const simulation = d3.forceSimulation()
  .force("link", d3.forceLink().id(d => d.id))
  .force("radial", d3.forceRadial(radialRadius).x(width / 2).y(height / 2).strength(3))
  .force("collide", d3.forceCollide(d => (d.type === "sf" ? 9 : 6) + 8).iterations(2))
  .stop();
simulation.on("tick", updatePositions);
simulation.on("end", () => {
  if (layoutMode === "force") fitForce();
});

function baseArrow(d) {
  if (d.kind === "enables") return "url(#arrow-enables)";
  if (d.mode === "or") return "url(#arrow-or)";
  return "url(#arrow-default)";
}

const link = container.append("g").selectAll("line").data(links).join("line")
  .attr("class", d => "link" + (d.mode === "or" ? " or" : "") + (d.kind === "enables" ? " enables" : ""))
  .attr("marker-end", baseArrow);
function isFightingStyle(d) {
  return d.type === "sf" && typeof d.url === "string" &&
    d.url.includes(FIGHTING_STYLE_URL_SEGMENT);
}
function nodeColor(d) {
  return isFightingStyle(d) ? FIGHTING_STYLE_COLOR : COLORS[d.type] || "#8b949e";
}

const node = container.append("g").selectAll("circle").data(nodes).join("circle")
  .attr("class", "node").attr("r", d => d.type === "sf" ? 9 : 6)
  .attr("fill", nodeColor);
node.append("title").text(d => d.label);
const label = container.append("g").selectAll("text").data(nodes).join("text")
  .attr("class", "label").text(d => d.label);
node.on("mouseover", (event, d) => {
  label.filter(n => n.id === d.id).classed("hovered", true);
});
node.on("mouseout", (event, d) => {
  label.filter(n => n.id === d.id).classed("hovered", false);
});

const adj = new Map();
GRAPH.edges.forEach(e => {
  if (!adj.has(e.source)) adj.set(e.source, new Set());
  if (!adj.has(e.target)) adj.set(e.target, new Set());
  adj.get(e.source).add(e.target);
  adj.get(e.target).add(e.source);
});
let selectedId = null;

function applyStyles() {
  const rel = selectedId ? new Set([selectedId, ...(adj.get(selectedId) || [])]) : null;
  const dimNode = n => (rel && !rel.has(n.id)) || (searchMatches && !searchMatches.has(n.id));
  node.classed("dim", dimNode).classed("selected", n => n.id === selectedId);
  label.classed("dim", dimNode)
       .classed("selected", n => n.id === selectedId)
       .classed("highlighted", n => rel && rel.has(n.id));
  const dimEdge = l => rel && l.source.id !== selectedId && l.target.id !== selectedId;
  link.classed("dim", dimEdge)
      .classed("hl", l => rel && (l.source.id === selectedId || l.target.id === selectedId))
      .attr("marker-end", l => {
        if (dimEdge(l)) return "none";
        const highlighted = rel && (l.source.id === selectedId || l.target.id === selectedId);
        if (!highlighted) return baseArrow(l);
        return l.kind === "enables" ? "url(#arrow-hl-enables)" : "url(#arrow-hl)";
      });
  applyLinkVisibility();
}

function hideDetails() {
  document.getElementById("details").style.display = "none";
}

function clearSelection() {
  selectedId = null;
  applyStyles();
  hideDetails();
}

node.on("click", (event, d) => {
  event.stopPropagation();
  const deselecting = selectedId === d.id;
  selectedId = deselecting ? null : d.id;
  applyStyles();
  if (deselecting) {
    hideDetails();
  } else {
    showDetails(d);
  }
});
svg.on("click", clearSelection);
function updatePositions() {
  link.attr("x1", d => d.source.x).attr("y1", d => d.source.y)
      .each(function (l) {
        const dx = l.target.x - l.source.x;
        const dy = l.target.y - l.source.y;
        const dist = Math.hypot(dx, dy) || 1;
        const shorten = (l.target.type === "sf" ? 9 : 6) + 8;
        d3.select(this)
          .attr("x2", l.target.x - (dx / dist) * shorten)
          .attr("y2", l.target.y - (dy / dist) * shorten);
      });
  node.attr("cx", d => d.x).attr("cy", d => d.y);
  label.attr("x", d => d.x).attr("y", d => d.y - 12);
}

// Hierarchical layout: layers by node type, attributes always at the top
function layerOf(d) {
  if (d.type === "attribute") return 0;
  if (d.type === "skill") return 1;
  if (d.type === "external") return 5;
  const match = d.id.match(/:(\d+)$/);
  const stage = match ? parseInt(match[1], 10) : 1;
  return 1 + stage;
}

const ROW_SIZE = 14, ROW_H = 64, LAYER_PAD = 36, TOP = 50;

function applyHierarchical() {
  const byLayer = new Map();
  nodes.filter(n => isNodeVisible(n.id)).forEach(n => {
    const layer = layerOf(n);
    if (!byLayer.has(layer)) byLayer.set(layer, []);
    byLayer.get(layer).push(n);
  });
  let y = TOP;
  [...byLayer.keys()].sort((a, b) => a - b).forEach(layer => {
    const list = byLayer.get(layer).sort((a, b) => a.label.localeCompare(b.label));
    const rows = Math.ceil(list.length / ROW_SIZE);
    list.forEach((n, i) => {
      const row = Math.floor(i / ROW_SIZE);
      const col = i % ROW_SIZE;
      const inRow = Math.min(ROW_SIZE, list.length - row * ROW_SIZE);
      n.x = (col + 1) * (width / (inRow + 1));
      n.y = y + row * ROW_H + ROW_H / 2;
    });
    y += rows * ROW_H + LAYER_PAD;
  });
  updatePositions();
  const scale = Math.min(1, height / y);
  svg.transition().duration(300).call(zoom.transform, d3.zoomIdentity.scale(scale));
}

function applyForce() {
  simulation.nodes(nodes.filter(n => isNodeVisible(n.id)));
  simulation.force("link")
    .links(links.filter(isLayoutLink))
    .distance(l => l.kind === "stage_chain" ? 45 : 100)
    .strength(l => l.kind === "stage_chain" ? 0.9 : 0.1);
  simulation.alpha(1).restart();
}

function normalizeAngle(angle) {
  const tau = 2 * Math.PI;
  return ((angle % tau) + tau) % tau;
}

function angleDistance(a, b) {
  const tau = 2 * Math.PI;
  const difference = Math.abs(normalizeAngle(a) - normalizeAngle(b));
  return Math.min(difference, tau - difference);
}

function circularMean(values) {
  let x = 0;
  let y = 0;
  values.forEach(value => {
    x += Math.cos(value.angle) * value.weight;
    y += Math.sin(value.angle) * value.weight;
  });
  return Math.abs(x) + Math.abs(y) < 1e-9 ? 0 : Math.atan2(y, x);
}

const radialTypeOrder = { attribute: 0, skill: 1, external: 2 };

function applyRadial() {
  const byDepth = new Map();
  const nodeById = new Map(nodes.map(n => [n.id, n]));
  const incoming = new Map();
  GRAPH.edges.forEach(edge => {
    if (edge.kind === "enables") return;
    if (!incoming.has(edge.target)) incoming.set(edge.target, []);
    incoming.get(edge.target).push(edge);
  });
  nodes.forEach(n => {
    n.radialAngle = undefined;
    const depth = RADIAL_DEPTHS[n.id] || 0;
    if (!byDepth.has(depth)) byDepth.set(depth, []);
    byDepth.get(depth).push(n);
  });

  const centerX = width / 2;
  const centerY = height / 2;
  const maxNodesPerRing = 36;
  const ringGap = 80;
  const arcGap = 34;
  const tau = 2 * Math.PI;
  let radius = 70;
  let ringIndex = 0;
  [...byDepth.keys()].sort((a, b) => a - b).forEach(depth => {
    const list = byDepth.get(depth).sort((a, b) => {
      if (depth === 0) {
        const typeDifference = (radialTypeOrder[a.type] ?? 99) - (radialTypeOrder[b.type] ?? 99);
        if (typeDifference) return typeDifference;
      }
      return a.label.localeCompare(b.label);
    });
    list.forEach((n, index) => {
      const edges = depth === 0 ? [] : (incoming.get(n.id) || []).filter(edge => {
        const source = nodeById.get(edge.source);
        return source && source.radialAngle !== undefined;
      });
      const stageEdges = edges.filter(edge => edge.kind === "stage_chain");
      n.radialWeight = stageEdges.length ? 8 : 1;
      n.radialPreferredAngle = edges.length
        ? circularMean(edges.map(edge => ({
            angle: nodeById.get(edge.source).radialAngle,
            weight: edge.kind === "stage_chain" ? 8 : edge.kind === "enables" ? 2 : 1
          })))
        : index / list.length * tau;
    });

    const subringCount = Math.ceil(list.length / maxNodesPerRing);
    for (let subring = 0; subring < subringCount; subring++) {
      const group = list.slice(subring * maxNodesPerRing, (subring + 1) * maxNodesPerRing);
      radius = Math.max(radius + (ringIndex ? ringGap : 0), group.length * arcGap / tau);
      const ordered = [...group].sort((a, b) =>
        normalizeAngle(a.radialPreferredAngle) - normalizeAngle(b.radialPreferredAngle)
        || a.label.localeCompare(b.label));
      const baseAngle = index => -Math.PI / 2 + index / ordered.length * tau;
      const candidates = [0, ...ordered.map((n, index) => normalizeAngle(n.radialPreferredAngle - baseAngle(index)))];
      let bestOffset = 0;
      let bestCost = Infinity;
      candidates.forEach(offset => {
        let cost = 0;
        ordered.forEach((n, index) => {
          cost += angleDistance(baseAngle(index) + offset, n.radialPreferredAngle) * n.radialWeight;
        });
        if (cost < bestCost - 1e-9) {
          bestCost = cost;
          bestOffset = offset;
        }
      });
      ordered.forEach((n, index) => {
        const angle = normalizeAngle(baseAngle(index) + bestOffset);
        n.radialAngle = angle;
        n.x = centerX + radius * Math.cos(angle);
        n.y = centerY + radius * Math.sin(angle);
      });
      ringIndex += 1;
    }
  });
  updatePositions();
  const availableRadius = Math.max(20, Math.min(width, height) / 2 - 30);
  const scale = Math.min(1, availableRadius / radius);
  svg.transition().duration(300).call(zoom.transform, d3.zoomIdentity
    .translate(centerX, centerY).scale(scale).translate(-centerX, -centerY));
}

function fitForce() {
  const visibleNodes = nodes.filter(n => isNodeVisible(n.id));
  if (!visibleNodes.length) return;
  const xExtent = d3.extent(visibleNodes, n => n.x);
  const yExtent = d3.extent(visibleNodes, n => n.y);
  const scale = Math.max(0.2, Math.min(1,
    Math.max(20, width - 80) / Math.max(xExtent[1] - xExtent[0], 1),
    Math.max(20, height - 80) / Math.max(yExtent[1] - yExtent[0], 1)));
  const centerX = (xExtent[0] + xExtent[1]) / 2;
  const centerY = (yExtent[0] + yExtent[1]) / 2;
  svg.transition().duration(300).call(zoom.transform, d3.zoomIdentity
    .translate(width / 2, height / 2).scale(scale).translate(-centerX, -centerY));
}

function isNodeVisible(id) {
  return !filteredNodeIds || filteredNodeIds.has(id);
}

function isLayoutLink(edge) {
  if (edge.kind === "enables") return false;
  const sourceId = typeof edge.source === "string" ? edge.source : edge.source.id;
  const targetId = typeof edge.target === "string" ? edge.target : edge.target.id;
  return isNodeVisible(sourceId) && isNodeVisible(targetId);
}

function isLinkVisible(edge) {
  const sourceId = typeof edge.source === "string" ? edge.source : edge.source.id;
  const targetId = typeof edge.target === "string" ? edge.target : edge.target.id;
  if (!isNodeVisible(sourceId) || !isNodeVisible(targetId)) return false;
  if (edge.kind !== "enables") return true;
  if (showEnablesAlways) return true;
  return selectedId !== null && (sourceId === selectedId || targetId === selectedId);
}

function applyLinkVisibility() {
  link.style("display", edge => isLinkVisible(edge) ? null : "none");
}

function applyVisibility() {
  node.style("display", d => isNodeVisible(d.id) ? null : "none");
  label.style("display", d => isNodeVisible(d.id) ? null : "none");
  applyLinkVisibility();
  if (layoutMode === "force") {
    applyForce();
  } else {
    simulation.stop();
    if (layoutMode === "radial") applyRadial();
    else applyHierarchical();
  }
  applyStyles();
}

function applyTechniqueFilter() {
  if (selectedTechniques.size) {
    filteredNodeIds = new Set();
    selectedTechniques.forEach(technique => {
      (TECHNIQUE_FILTER[technique] || []).forEach(id => filteredNodeIds.add(id));
    });
  } else {
    filteredNodeIds = null;
  }
  clearSelection();
  applyVisibility();
}

function setLayout(mode) {
  layoutMode = mode;
  container.classed("labels-collapsed", mode === "hierarchical" || mode === "radial" || d3.zoomTransform(svg.node()).k < 1);
  document.getElementById("layout-toggle").textContent = "Layout: " + layoutLabels[mode];
  if (mode === "force") {
    applyForce();
  } else {
    simulation.stop();
    if (mode === "radial") applyRadial();
    else applyHierarchical();
  }
  applyStyles();
}

document.getElementById("layout-toggle").addEventListener("click", () => {
  const nextMode = (layoutModes.indexOf(layoutMode) + 1) % layoutModes.length;
  setLayout(layoutModes[nextMode]);
});

function prerequisitesOf(id) {
  return links.filter(l => l.target.id === id).map(l => ({
    from: l.source.label,
    label: l.kind === "attribute" || l.kind === "skill" ? l.label : null,
    kind: l.kind, mode: l.mode
  }));
}
function isMatchingStylePrerequisite(p) {
  const label = p.from.toLowerCase();
  return (label.includes("kampfstil") || label.includes("kampf-")) &&
         (label.includes("passend") || label.includes("ein kampfstil"));
}
function showDetails(d) {
  const panel = document.getElementById("details");
  const body = document.getElementById("details-body");
  let html = "<h2>" + d.label + "</h2><div class='stats'>Typ: " + d.type + "</div>";
  if (d.url) html += "<p><a href='" + d.url + "' target='_blank' rel='noopener'>Quelle im Regel-Wiki</a></p>";
  if (d.ap) html += "<p><strong>AP:</strong> " + d.ap + "</p>";
  if (d.techniques) html += "<p><strong>Kampftechniken:</strong> " + d.techniques + "</p>";
  const prereqs = prerequisitesOf(d.id);
  const matchingStyles = prereqs.filter(p => p.kind === "enables").map(p => p.from);
  const hasGenericMatchingStyle = prereqs.some(isMatchingStylePrerequisite);
  const otherPrereqs = prereqs.filter(p => p.kind !== "enables" && !isMatchingStylePrerequisite(p));
  if (otherPrereqs.length || matchingStyles.length || hasGenericMatchingStyle) {
    html += "<p><strong>Voraussetzungen:</strong></p><ul>";
    html += otherPrereqs.map(p =>
      "<li>" + (p.label || p.from) + (p.mode === "or" ? " (ODER)" : "") + "</li>").join("");
    if (matchingStyles.length || hasGenericMatchingStyle) {
      html += "<li>Passende Kampfstil-Sonderfertigkeit";
      if (matchingStyles.length) {
        html += "<ul>" + [...new Set(matchingStyles)].map(style => "<li>" + style + "</li>").join("") + "</ul>";
      }
      html += "</li>";
    }
    html += "</ul>";
  }
  const unlocked = links.filter(l => l.source.id === d.id && l.kind === "enables").map(l => l.target.label);
  if (unlocked.length) {
    html += "<p><strong>Schaltet erweiterte Kampfsonderfertigkeiten frei:</strong></p><ul><li>" + unlocked.join("</li><li>") + "</li></ul>";
  }
  body.innerHTML = html;
  panel.style.display = "block";
}

const searchInput = document.getElementById("search");
const suggestionsBox = document.getElementById("suggestions");
const MAX_SUGGESTIONS = 8;
const TYPE_LABELS = { sf: "SF", attribute: "Attribut", skill: "Fertigkeit", external: "Extern" };
let currentMatches = [];
let matchIndex = 0;
let searchMatches = null;
let activeSuggestion = -1;

function jumpTo(n) {
  svg.transition().duration(300).call(zoom.transform, d3.zoomIdentity
    .translate(width / 2, height / 2).scale(1.5).translate(-n.x, -n.y));
}

function rankMatches(query) {
  return nodes.filter(n => isNodeVisible(n.id) && n.label.toLowerCase().includes(query))
    .sort((a, b) => a.label.localeCompare(b.label));
}

function hideSuggestions() {
  suggestionsBox.style.display = "none";
  activeSuggestion = -1;
}

function updateActiveSuggestion() {
  Array.from(suggestionsBox.children).forEach((item, index) => {
    item.classList.toggle("active", index === activeSuggestion);
  });
  const active = suggestionsBox.children[activeSuggestion];
  if (active) active.scrollIntoView({ block: "nearest" });
}

function selectSearchResult(target) {
  selectedId = target.id;
  searchMatches = null;
  applyStyles();
  jumpTo(target);
  showDetails(target);
}

function selectSuggestion(index) {
  const target = currentMatches[index];
  if (!target) return;
  searchInput.value = target.label;
  matchIndex = index;
  hideSuggestions();
  selectSearchResult(target);
}

function renderSuggestions() {
  suggestionsBox.innerHTML = "";
  if (!currentMatches.length) { hideSuggestions(); return; }
  currentMatches.slice(0, MAX_SUGGESTIONS).forEach((n, index) => {
    const item = document.createElement("div");
    item.className = "suggestion";
    item.setAttribute("role", "option");
    item.textContent = n.label;
    const type = document.createElement("span");
    type.className = "type";
    type.textContent = TYPE_LABELS[n.type] || n.type;
    item.appendChild(type);
    item.addEventListener("mousedown", (event) => {
      event.preventDefault();
      selectSuggestion(index);
    });
    suggestionsBox.appendChild(item);
  });
  suggestionsBox.style.display = "block";
}

searchInput.addEventListener("input", () => {
  const query = searchInput.value.trim().toLowerCase();
  matchIndex = 0;
  selectedId = null;
  hideDetails();
  if (!query) {
    searchMatches = null;
    currentMatches = [];
    hideSuggestions();
    applyStyles();
    return;
  }
  currentMatches = rankMatches(query);
  searchMatches = new Set(currentMatches.map(n => n.id));
  applyStyles();
  renderSuggestions();
  if (currentMatches.length) jumpTo(currentMatches[0]);
});

searchInput.addEventListener("keydown", (event) => {
  if (event.key === "Escape") {
    searchInput.value = "";
    searchMatches = null;
    currentMatches = [];
    hideSuggestions();
    clearSelection();
    return;
  }
  if (event.key === "ArrowDown" || event.key === "ArrowUp") {
    if (suggestionsBox.style.display !== "block") return;
    event.preventDefault();
    const count = Math.min(currentMatches.length, MAX_SUGGESTIONS);
    if (event.key === "ArrowDown") activeSuggestion = (activeSuggestion + 1) % count;
    else activeSuggestion = activeSuggestion <= 0 ? count - 1 : activeSuggestion - 1;
    updateActiveSuggestion();
    return;
  }
  if (event.key === "Enter" && currentMatches.length) {
    event.preventDefault();
    if (suggestionsBox.style.display === "block") {
      selectSuggestion(activeSuggestion >= 0 ? activeSuggestion : 0);
    } else {
      matchIndex = (matchIndex + 1) % currentMatches.length;
      searchInput.value = currentMatches[matchIndex].label;
      selectSearchResult(currentMatches[matchIndex]);
    }
  }
});

searchInput.addEventListener("blur", hideSuggestions);

const techniqueOptions = document.getElementById("technique-options");
Object.keys(TECHNIQUE_FILTER).forEach(technique => {
  const option = document.createElement("label");
  const input = document.createElement("input");
  input.type = "checkbox";
  input.value = technique;
  input.addEventListener("change", () => {
    if (input.checked) {
      selectedTechniques.add(technique);
    } else {
      selectedTechniques.delete(technique);
    }
    applyTechniqueFilter();
  });
  option.appendChild(input);
  option.appendChild(document.createTextNode(" " + technique));
  techniqueOptions.appendChild(option);
});
document.getElementById("clear-technique-filter").addEventListener("click", () => {
  selectedTechniques.clear();
  techniqueOptions.querySelectorAll("input").forEach(input => {
    input.checked = false;
  });
  applyTechniqueFilter();
});

const enablesAlwaysToggle = document.getElementById("enables-always");
showEnablesAlways = enablesAlwaysToggle.checked;
enablesAlwaysToggle.addEventListener("change", event => {
  showEnablesAlways = event.target.checked;
  applyStyles();
});

setLayout(layoutMode);

document.getElementById("stats").textContent =
  "Build " + BUILD_VERSION + " · " + GRAPH.meta.detail_pages + " Sonderfertigkeiten · " + nodes.length + " Knoten · " + links.length + " Abhängigkeiten · Quelle: DSA Regel-Wiki";
</script>
</body>
</html>
"""


def prerequisite_label(edge: dict, nodes: dict[str, dict]) -> str:
    if edge["kind"] in {"attribute", "skill"}:
        return edge.get("label") or nodes[edge["source"]]["label"]
    return nodes[edge["source"]]["label"]


def fallback_list(graph: dict) -> str:
    nodes = {n["id"]: n for n in graph["nodes"]}
    by_target: dict[str, list[dict]] = {}
    for edge in graph["edges"]:
        by_target.setdefault(edge["target"], []).append(edge)
    items = []
    for target_id in sorted(by_target, key=lambda t: nodes[t]["label"]):
        target = nodes[target_id]
        prereqs = ", ".join(
            f"{prerequisite_label(e, nodes)}{' (ODER)' if e['mode'] == 'or' else ''}"
            for e in by_target[target_id]
        )
        items.append(f"<li><strong>{target['label']}</strong>: {prereqs}</li>")
    return "<h2>Abhängigkeiten (Liste)</h2><ul>" + "".join(items) + "</ul>"


def main() -> None:
    graph = json.loads(GRAPH_IN.read_text(encoding="utf-8"))
    d3_code = D3_PATH.read_text(encoding="utf-8")
    build = build_version(ROOT)
    html = (TEMPLATE
            .replace("__D3__", d3_code)
            .replace("__DATA__", json.dumps(graph, ensure_ascii=False))
            .replace("__TECHNIQUE_FILTER__", json.dumps(technique_filter(graph), ensure_ascii=False))
            .replace("__RADIAL_DEPTHS__", json.dumps(radial_depths(graph), ensure_ascii=False))
            .replace("__FALLBACK__", fallback_list(graph))
            .replace("__BUILD_VERSION__", json.dumps(build)))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(f"Written {OUT} ({OUT.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
