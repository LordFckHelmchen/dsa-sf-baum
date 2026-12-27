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

   and collects all linked detail pages (286 detail pages). The crawl is resumable and saves after every page.
2. **Parser** (`src/dsa_sf_baum/parser/`): extracts name, stage and prerequisites from each detail page and breaks the text down into structured edges:
   - SF ↔ SF references (e.g. "Finte II" requires "Finte I")
   - Stage chains (I → II → III, including implicit ones if the previous stage is not named explicitly)
   - Attributes & skills (e.g. `GE ≥13`, `Körperbeherrschung ≥4`)
   - OR links (e.g. `GE 15 oder KK 15`)
   - SF prefixes and slash OR separators (for example `A / B` or `A/SF B`) are recognized; unspaced slashes inside ability names remain intact
   - `enables` edges: fighting style abilities unlock extended combat abilities (field "Erweiterte Kampfsonderfertigkeiten")
   - "Passender Kampfstil" tables and "Passende Kampfstile" paragraphs on extended ability pages also create enables edges, with duplicates removed
   - Unresolvable or ambiguous texts end up in the review list
3. **Generator** (`src/dsa_sf_baum/generator/`): generates a self-contained interactive HTML file with D3 (bundled locally in `vendor/`, works offline): zoomable network graph, color coding by node type, details panel per node, live search with an autosuggest dropdown (up to 8 alphabetically sorted suggestions, keyboard navigation) that jumps to matches, selection highlighting of direct neighbors, label decluttering with a label-aware collider, hierarchical layout by default showing only selected, hovered and directly related labels, with a force layout toggle (attributes always at the top) and a static list as no-JS fallback.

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
- `data/unclassified.json` — links that are not special ability detail pages (among them two links broken in the wiki itself: `angetaeuschter-angriff.html`, `drehschalg.html`)
- `dist/sf-baum.html` — interactive visualization (single file, open offline)

The generated page shows a continuous build version in the header stats: `<project version>+<first-parent commit count>.<short commit hash>`, for example `0.1.0+15.ec7bcc6`. If Git history is unavailable, it uses `<project version>+local`.

## Weekly data update

The `weekly-update` workflow (`.github/workflows/weekly-update.yml`) crawls the rule wiki every Sunday at 03:00 UTC and on demand via `workflow_dispatch`. It replays the crawler, parser and generator from a clean `data/raw/`, runs the test suite and writes `UPDATE_REPORT.md` with the changes (added/removed/changed detail pages, nodes and edges). The report is shown in the workflow run summary.

Generated manifests, graph edges, unclassified links and review items use canonical ordering, so repeated crawls produce minimal diffs.

Source irregularities are recorded in `data/source_issues.json` and described by `schemas/source_issues.schema.json`. The post-processing rules and their active/fixed status are included in `UPDATE_REPORT.md` and covered by `tests/test_postprocessing.py`.

If the tracked files under `data/` changed, the workflow commits them together with the report on a branch `update/<date>-<run id>` and opens a pull request. Merging that PR updates the database and triggers the Pages deployment. Without data changes no PR is opened.

The report also contains **source consistency checks** (`src/dsa_sf_baum/consistency.py`): parser conflicts from `data/review_list.md` (ambiguous or unparseable references) and references to rule wiki pages that were never crawled (missing matching fighting styles, extended ability targets, external graph nodes without a manifest entry). This makes it possible to report inconsistencies directly to Ulisses.

## Releases

Releases are managed by [Release Please](https://github.com/googleapis/release-please). The workflow in `.github/workflows/release-please.yml` opens a release pull request with the next version and changelog; merging that pull request creates the GitHub tag and release.

Before the first run, create a fine-grained personal access token with **Contents**, **Pull requests**, and **Issues** set to **Read and write** for this repository, and add it as the Actions secret `RELEASE_PLEASE_TOKEN`. The token must not be committed.

The initial manifest version is `0.1.0`, matching `pyproject.toml`. Release Please updates the project version and `CHANGELOG.md` in each release pull request. Because there are no previous release tags, the first release pull request considers the existing commit history; review its proposed version and changelog before merging.

## Note

Not affiliated with Ulisses Spiele. All rule data © Ulisses Spiele GmbH, taken from the public DSA rule wiki. D3.js is licensed under the ISC license (see header in `vendor/d3.min.js`).
