# AGENTS.md

Conventions for this repo (for AI agents and contributors):

- **Commits:** Always Conventional Commits (`feat:`, `fix:`, `chore:`, `docs:`, ...). Basis for Release Please / Semantic Versioning.
- **Code style:** Do not use magic numbers; always use descriptive variables or constants that explain their purpose.
- **Toolchain:** uv with `uv_build` backend, Python 3.14 (pin in `.python-version`). Dependencies are managed in pyproject.toml.
- **Run (from the repo root):** `uv run python -m dsa_sf_baum.crawler`, `uv run python -m dsa_sf_baum.parser`, `uv run python -m dsa_sf_baum.generator`.
- **Tests:** Use pytest (`uv run pytest`). Cover parser behavior and generated HTML (self-contained output, embedded graph data, fallback content).
- **TDD:** All development must follow Test-Driven Development. Always start with a new test and confirm that it fails (red). Implement or fix the code until the test passes (green). Only then refactor, keeping the test suite green. Every bug fix must include a regression test for the reported case.
- **Clarify before coding:** Never assume. Always ask when something is unclear. Do not start coding until all necessary information has been clarified with the user.
- **Parser/generator root cause (mandatory):** Before proposing or implementing a fix, inspect the raw source (URL, field, and original text) and classify the cause as `source error`, `source variant`, `parser bug`, `generator bug`, or `unclear`. Record the classification in the commit/PR description. If the link target is correct but the source link text is truncated or otherwise incorrect and the parser does not alter the text, treat it as a source issue. Source irregularities must use the post-processing/source-issues pipeline (`data/source_issues.json` plus a regression test), never a direct parser special case. Genuine parser/generator bugs require a focused regression test and a minimal fix. If the cause is unclear, stop and ask for clarification before coding.
- **JSON data:** New JSON data files may only be added together with a corresponding schema in `schemas/` and validation tests.
- **Language:** English by default. German only where explicitly noted: app user-facing chat responses and rule terms/labels from the DSA rule wiki (data).
- **Do not version:** `data/raw/`, `dist/`, `.venv/`.
- Before making changes: read README.md and the affected code; keep changes small and focused.
