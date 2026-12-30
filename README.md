# DSA SF-Baum

Dependency tree of the profane combat special abilities from the [DSA rule wiki](https://dsa.ulisses-regelwiki.de/) (Das Schwarze Auge, 5th edition).

**[Open the interactive graph on GitHub Pages](https://lordfckhelmchen.github.io/dsa-sf-baum/)**

The project crawls the official rule wiki pages, extracts the textual **prerequisites** of the special abilities, turns them into a structured graph and generates an interactive HTML visualization from it.

## Local development

The following sections describe how to run and change the project locally.

### How it works

The code lives in `src/dsa_sf_baum` and is built with the `uv_build` backend. Further documentation goes to `docs/`; `README.md` and `AGENTS.md` remain at the repo root.

1. **Crawler** (`src/dsa_sf_baum/crawler/`): starts from the three overview pages
   - Combat special abilities (`sf_kampfsonderfertigkeiten.html`)
   - Fighting style abilities (`SF_Kampfstilsonderfertigkeiten.html`, armed/unarmed)
   - Extended fighting style abilities (`SF_Erweitertekampfstilsonderfertigkeiten.html`, including all weapon-technique filters)

   and collects all linked detail pages. Unknown URLs are fetched and classified with the target page's
   breadcrumb as a fallback for extended fighting-style detail pages, so plain filenames do not need a
   hardcoded allowlist. The talent directory (`talentauswahl.html`) is an additional start page; all
   linked talent pages (`talent.html?talent=...`) are collected there and from any other crawled page,
   with the query parameter preserved and names canonicalized through post-processing aliases.
   The crawl is resumable and saves after every page.
2. **Parser** (`src/dsa_sf_baum/parser/`): extracts name, stage and prerequisites from each detail page and breaks the text down into structured edges:
   - SF ↔ SF references (e.g. "Finte II" requires "Finte I")
   - Stage chains (I → II → III, including implicit ones if the previous stage is not named explicitly)
   - Attributes & skills (e.g. `GE ≥13`, `Körperbeherrschung ≥4`)
   - OR links (e.g. `GE 15 oder KK 15`)
   - SF prefixes and slash OR separators (for example `A / B` or `A/SF B`) are recognized; unspaced slashes inside ability names remain intact
   - `enables` edges: fighting style abilities unlock extended combat abilities (field "Erweiterte Kampfsonderfertigkeiten")
   - "Passender Kampfstil" tables and "Passende Kampfstile" paragraphs on extended ability pages also create enables edges, with duplicates removed
   - Talent pages enrich skill nodes that are referenced as prerequisites with their canonical wiki URL; the `Probe` field (e.g. `GE/GE/KO`) becomes unique attribute dependencies (`GE` and `KO`, duplicates removed) as `attribute`/`and` edges. Talent pages without a matching prerequisite skill node do not create new nodes
   - Unresolvable or ambiguous texts end up in the review list
3. **Generator** (`src/dsa_sf_baum/generator/`): generates a self-contained interactive HTML file with D3 (bundled locally in `vendor/`, works offline): zoomable network graph, color coding by node type, details panel per node, live search with an autosuggest dropdown (up to 8 alphabetically sorted suggestions, keyboard navigation) that jumps to matches, selection highlighting of direct neighbors, label decluttering with collision handling, deterministic radial layout by default, with D3 force and hierarchical layout options (attributes always at the top in the hierarchical layout). For Force and deterministic Radial, attributes are assigned to ring 0; skills and external nodes are assigned to ring 1; all other nodes start at ring 2 and subsequent dependencies move outward. Force uses the longest predecessor depth across all edge kinds for radial force targets, with link and collision forces for the arrangement. Radial provides the deterministic ring and subring layout, with stage chains and other prerequisite relationships influencing angular alignment. On ring 0, the type ordering is attribute, skill, external, then alphabetical within each type; other rings retain their existing ordering. Enables edges are included in longest-predecessor depth calculation but excluded from Force link forces and deterministic angular placement; they remain in graph data and details. The `Enables-Kanten immer anzeigen` switch defaults to off; without it, only enables edges connected to the selected node are shown, and deselection hides them. A static list remains available as no-JS fallback.

The legend separates node symbols from edge symbols. Fighting-style nodes are identified by the `SF_Kampfstilsonderfertigkeiten` URL path and colored purple; extended fighting-style special abilities and other SF nodes retain the standard SF color. OR edges use a neutral dashed style, while enables edges remain purple.

The advanced search opens a multi-select menu for base combat techniques, collective technique labels present in the source data, and `Andere` (SFs without a mappable technique). Collective labels remain separate options and are not expanded into base-technique filters. Selections are combined with OR and include recursive prerequisites; `Zweihänder` is offered as a collective option and also maps to both two-handed categories.

Implicit stage-chain edges are rendered as regular prerequisite edges without an implicit label; their `implicit` metadata remains in the graph data.

The details panel groups matching fighting styles under `Passende Kampfstil-Sonderfertigkeit` with plain style-name sub-bullets.

See `AGENTS.md` for the conventions (Conventional Commits, toolchain, language rules).

### Usage

Requires [uv](https://docs.astral.sh/uv/). The project demands **Python 3.14** (pinned in `.python-version`; uv downloads the interpreter automatically if needed). Project metadata is in `pyproject.toml` (build backend: `uv_build`), the lock file in `uv.lock`. There are no external runtime dependencies.

```bash
uv sync               # optional: creates the .venv with Python 3.14 and installs the project
uv run python -m dsa_sf_baum.crawler     # downloads data/raw/ and data/pages.json
uv run python -m dsa_sf_baum.parser      # creates data/sf_graph.json and data/review_list.md
uv run python -m dsa_sf_baum.generator   # creates dist/sf-baum.html
```

`dist/`, `data/raw/` and `.venv/` are not versioned and are regenerated as needed.

### Tests

Run the unit and integration tests with:

```bash
uv run pytest
```

### Output

- `data/sf_graph.json` — nodes and edges as structured data (452 nodes, 570 edges)
- `data/pages.json` — manifest of all crawled pages
- `data/review_list.md` — ambiguous or unparseable prerequisites
- `data/unclassified.json` — links that remain unclassified after URL and breadcrumb classification
- `dist/sf-baum.html` — interactive visualization (single file, open offline)

The generated page shows a continuous build version in the header stats: `<project version>+<commits since latest tag>.<short commit hash>`, for example `0.2.0+0.e519a48`. Without tags, the total first-parent commit count is used. If Git history is unavailable, it uses `<project version>+local`.

## Weekly data update

The `weekly-update` workflow (`.github/workflows/weekly-update.yml`) crawls the rule wiki every Sunday at 03:00 UTC and on demand via `workflow_dispatch`. It replays the crawler, parser and generator from a clean `data/raw/`, runs the test suite and writes `UPDATE_REPORT.md` with the changes (added/removed/changed detail pages, nodes and edges). The report is shown in the workflow run summary.

Generated manifests, graph edges, unclassified links and review items use canonical ordering, so repeated crawls produce minimal diffs.

Source irregularities are recorded in `data/source_issues.json` and described by `schemas/source_issues.schema.json`. The post-processing rules and their active/fixed status are included in `UPDATE_REPORT.md` and covered by `tests/test_postprocessing.py`.

If the tracked files under `data/` changed, the workflow commits them together with the report on a branch `update/<date>-<run id>` and opens a pull request. Merging that PR updates the database and triggers the Pages deployment. Without data changes no PR is opened.

The report also contains **source consistency checks** (`src/dsa_sf_baum/consistency.py`): parser conflicts from `data/review_list.md` (ambiguous or unparseable references) and references to rule wiki pages that were never crawled (missing matching fighting styles, extended ability targets, external graph nodes without a manifest entry). This makes it possible to report inconsistencies directly to Ulisses.

## Releases

Releases are managed by [Release Please](https://github.com/googleapis/release-please). The workflow in `.github/workflows/release-please.yml` opens a release pull request with the next version and changelog; merging that pull request creates the GitHub tag and release.

Release Please updates the project version and `CHANGELOG.md` in each release pull request.

## Note

Not affiliated with Ulisses Spiele. All rule data © Ulisses Spiele GmbH, taken from the public DSA rule wiki. D3.js is licensed under the ISC license (see header in `vendor/d3.min.js`).
