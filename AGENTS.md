# AGENTS.md

Konventionen für dieses Repo (für KI-Agenten und Contributors):

- **Commits:** Immer Conventional Commits (`feat:`, `fix:`, `chore:`, `docs:`, ...). Grundlage für Release Please / Semantic Versioning.
- **Toolchain:** uv mit `uv_build`-Backend, Python 3.14 (Pin in `.python-version`). Keine externen Laufzeit-Abhängigkeiten (nur Standardbibliothek).
- **Ausführen (aus dem Repo-Root):** `uv run python -m dsa_sf_baum.crawler`, `uv run python -m dsa_sf_baum.parser`, `uv run python -m dsa_sf_baum.generator`.
- **Sprache:** Code und Kommentare auf Englisch; nutzergerichtete Dokumente (README, Prüflisten) auf Deutsch.
- **Nicht versionieren:** `data/raw/`, `dist/`, `.venv/`.
- Vor Änderungen README.md und den betroffenen Code lesen; Änderungen klein und fokussiert halten.
