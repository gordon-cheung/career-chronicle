from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent


def repo_root(cwd: Path | None = None) -> Path:
    start = cwd or Path.cwd()
    for p in [start, *start.parents]:
        if (p / "AGENTS.md").exists() or (p / "config" / "sources.yaml").exists():
            return p
    return REPO_ROOT


def config_dir(root: Path | None = None) -> Path:
    return (root or repo_root()) / "config"


def state_dir(root: Path | None = None) -> Path:
    return (root or repo_root()) / "state"


def schemas_dir(root: Path | None = None) -> Path:
    return (root or repo_root()) / "schemas"