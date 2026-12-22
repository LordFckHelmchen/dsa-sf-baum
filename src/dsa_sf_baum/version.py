"""Continuous build version derived from project metadata and Git history."""

import subprocess
import tomllib
from pathlib import Path


def _git(root: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", *args], cwd=root, text=True, stderr=subprocess.DEVNULL
    ).strip()


def build_version(root: Path) -> str:
    with (root / "pyproject.toml").open("rb") as file:
        base = tomllib.load(file)["project"]["version"]
    try:
        count = _git(root, "rev-list", "--count", "--first-parent", "HEAD")
        commit = _git(root, "rev-parse", "--short=7", "HEAD")
    except (OSError, subprocess.CalledProcessError):
        return f"{base}+local"
    if not count.isdigit() or not commit:
        return f"{base}+local"
    return f"{base}+{count}.{commit}"
