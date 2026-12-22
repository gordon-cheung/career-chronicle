"""The memory patch: full new contents of files under worklog/ and memory/, applied only by commit-state."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from scripts.common.paths import state_dir
from scripts.common.validate import validate_doc
from scripts.ingest.writers import atomic_write_text, write_json

ALLOWED_ROOTS = ("worklog", "memory")


def patch_path(root: Path) -> Path:
    return state_dir(root) / "pending" / "memory.patch.json"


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
    """Write every file in the pending memory patch, then delete it. None when there is no patch."""
    path = patch_path(root)
    if not path.exists():
        return None
    doc = json.loads(path.read_text(encoding="utf-8"))
    errors = validate_doc("memory_patch.schema.json", doc)
    if errors:
        raise ValueError(f"memory patch is invalid; not applied: {errors[:5]}")
    written: list[str] = []
    for f in doc["files"]:
        rel = Path(f["path"])
        if rel.parts[0] not in ALLOWED_ROOTS or ".." in rel.parts:
            raise ValueError(f"memory patch path outside worklog/ or memory/: {rel}")
        atomic_write_text(root / rel, f["content"])
        written.append(str(rel))
    path.unlink()
    return written
