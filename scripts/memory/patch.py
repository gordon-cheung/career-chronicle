"""The memory patch: full new contents of files under worklog/ and memory/, plus the day's synth delta.

Applied only by commit-state. The schema's path pattern is the single list of what a patch may write. The patch also
points at its review, an immutable file under state/reviews/; it is the single pending pointer.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from scripts.common.paths import state_dir
from scripts.common.validate import validate_doc
from scripts.ingest.writers import atomic_write_text, write_json


def patch_path(root: Path) -> Path:
    return state_dir(root) / "pending" / "memory.patch.json"


def reviews_dir(root: Path) -> Path:
    return state_dir(root) / "reviews"


def load_patch(root: Path) -> dict[str, Any] | None:
    path = patch_path(root)
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def staged_text(root: Path, rel: str) -> str | None:
    """A file's content as the pending memory patch would write it, or None when the patch does not stage it."""
    doc = load_patch(root)
    return next((f["content"] for f in (doc or {}).get("files", []) if f["path"] == rel), None)


def review_body(text: str) -> str:
    """A persisted review without its two header lines (title, staging metadata)."""
    parts = text.split("\n", 4)
    return parts[4] if len(parts) == 5 else ""


def allocate_review(root: Path, created_by: str, date_str: str, body: str, *, trigger: str,
                    input_hash: str | None = None) -> tuple[str, int]:
    """Write the review as the next round for its day and return (repo-relative path, round). Never overwrites.

    A retry whose body equals the review the pending patch already points at reuses that round.
    """
    pending = load_patch(root)
    if pending and (pending["created_by"], pending["date"]) == (created_by, date_str):
        prev = root / pending["review_path"]
        if prev.exists() and review_body(prev.read_text(encoding="utf-8")) == body:
            return pending["review_path"], pending["review_round"]
    prefix = date_str if created_by == "synthesize" else f"{date_str}-gaps"
    d = reviews_dir(root)
    pat = re.compile(rf"^{re.escape(prefix)}-r(\d+)\.md$")
    rounds = sorted(int(m.group(1)) for p in (d.iterdir() if d.is_dir() else []) if (m := pat.match(p.name)))
    n = (rounds[-1] if rounds else 0) + 1
    path = d / f"{prefix}-r{n:02d}.md"
    meta = [f"Staged by {created_by}", f"Trigger: {trigger}"]
    meta += [f"Input hash: {input_hash[:16]}"] if input_hash else []
    meta += [f"Previous: {(d / f'{prefix}-r{rounds[-1]:02d}.md').relative_to(root).as_posix()}"] if rounds else []
    atomic_write_text(path, f"# Review: {date_str} (r{n:02d})\n\n_{' | '.join(meta)}_\n\n{body}")
    return path.relative_to(root).as_posix(), n


def write_patch(root: Path, created_by: str, date_str: str, files: dict[str, str], *, review_path: str,
                review_round: int, review_needed: bool) -> Path:
    doc: dict[str, Any] = {
        "schema_version": "1",
        "created_by": created_by,
        "date": date_str,
        "review_path": review_path,
        "review_round": review_round,
        "review_needed": review_needed,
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
    """Write every file in the pending memory patch, then delete it. Its review stays. None when there is no patch."""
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
    return written
