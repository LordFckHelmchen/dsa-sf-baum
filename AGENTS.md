# AGENTS.md

Conventions for this repo (for AI agents and contributors):

- **Commits:** Always Conventional Commits (`feat:`, `fix:`, `chore:`, `docs:`, ...). Basis for Release Please / Semantic Versioning.
- **Toolchain:** uv with `uv_build` backend, Python 3.14 (pin in `.python-version`). Dependencies are managed in pyproject.toml.
- **Run (from the repo root):** `uv run python -m dsa_sf_baum.crawler`, `uv run python -m dsa_sf_baum.parser`, `uv run python -m dsa_sf_baum.generator`.
- **Language:** Use German only in the app/tree and user-facing interactions. Rule terms and labels taken from the DSA rule wiki remain in German (they are data).
- **Do not version:** `data/raw/`, `dist/`, `.venv/`.
- Before making changes: read README.md and the affected code; keep changes small and focused.
