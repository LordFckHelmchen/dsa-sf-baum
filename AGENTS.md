# AGENTS.md

Conventions for this repo (for AI agents and contributors):

- **Commits:** Always Conventional Commits (`feat:`, `fix:`, `chore:`, `docs:`, ...). Basis for Release Please / Semantic Versioning.
- **Toolchain:** uv with `uv_build` backend, Python 3.14 (pin in `.python-version`). No external runtime dependencies (standard library only).
- **Run (from the repo root):** `uv run python -m dsa_sf_baum.crawler`, `uv run python -m dsa_sf_baum.parser`, `uv run python -m dsa_sf_baum.generator`.
- **Language:** Everything in this repo is English: code, comments, commit messages, PR descriptions, docs (README, AGENTS.md), generated review lists and todos. German is used only in app user-facing chat responses. Rule terms and labels taken from the DSA rule wiki remain in German (they are data).
- **Do not version:** `data/raw/`, `dist/`, `.venv/`.
- Before making changes: read README.md and the affected code; keep changes small and focused.
