"""The memory patch: full new contents of files under worklog/ and memory/, plus the day's synth delta.

Applied only by commit-state. The schema's path pattern is the single list of what a patch may write.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from scripts.common.paths import state_dir
from scripts.common.validate import validate_doc
from scripts.ingest.writers import atomic_write_text, write_json


def patch_path(root: Path) -> Path:
    return state_dir(root) / "pending" / "memory.patch.json"


def review_path(root: Path) -> Path:
    return state_dir(root) / "pending" / "review.md"


def load_patch(root: Path) -> dict[str, Any] | None:
    path = patch_path(root)
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def staged_text(root: Path, rel: str) -> str | None:
    """A file's content as the pending memory patch would write it, or None when the patch does not stage it."""
    doc = load_patch(root)
    return next((f["content"] for f in (doc or {}).get("files", []) if f["path"] == rel), None)


def write_patch(root: Path, created_by: str, date_str: str, files: dict[str, str]) -> Path:
    doc: dict[str, Any] = {
        "schema_version": "1",
        "created_by": created_by,
        "date": date_str,
        "files": [{"path": p, "content": c} for p, c in sorted(files.items())],
    }
    errors = validate_doc("memory_patch.schema.json", doc)
    errors += [f"unsafe path {f['path']}" for f in doc["files"] if ".." in Path(f["path"]).parts]
    if errors:
        raise ValueError(f"memory patch errors: {errors[:5]}")
    path = patch_path(root)
    write_json(path, doc)
    return path


def apply_memory_patch(root: Path) -> list[str] | None:
    """Write every file in the pending memory patch, then delete it and its review. None when there is no patch."""
    doc = load_patch(root)
    if doc is None:
        return None
    errors = validate_doc("memory_patch.schema.json", doc)
    errors += [f"unsafe path {f['path']}" for f in doc["files"] if ".." in Path(f["path"]).parts]
    if errors:
        raise ValueError(f"memory patch is invalid; not applied: {errors[:5]}")
    written: list[str] = []
    for f in doc["files"]:
        atomic_write_text(root / f["path"], f["content"])
        written.append(f["path"])
    patch_path(root).unlink()
    review_path(root).unlink(missing_ok=True)
    return written
