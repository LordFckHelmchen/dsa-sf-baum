"""Project root discovery for crawler, parser and generator."""

import os
from pathlib import Path


def find_root() -> Path:
    """Return the repository root directory.

    Resolution order: DSA_SF_BAUM_ROOT environment variable, current working
    directory (commands are run from the repo root), then a search upwards
    from this file. The upward search also covers installed package layouts,
    because the virtual environment lives inside the repository.
    """
    env_root = os.environ.get("DSA_SF_BAUM_ROOT")
    if env_root:
        return Path(env_root)
    cwd = Path.cwd()
    if (cwd / "pyproject.toml").exists():
        return cwd
    for parent in Path(__file__).resolve().parents:
        if (parent / "pyproject.toml").exists():
            return parent
    return cwd
