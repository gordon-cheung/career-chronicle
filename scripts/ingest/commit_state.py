"""Settle a staged run. commit-state approves it: the memory patch (worklog/, memory/, the synth delta) first, then
the sync cursor. discard-pending rejects it: every pending patch and the review are deleted, nothing else is touched.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from scripts.ingest.sync_state import load_sync_state, save_sync_state
from scripts.common.paths import repo_root, state_dir
from scripts.memory.patch import apply_memory_patch, patch_path, review_path


def sync_patch_path(root: Path) -> Path:
    return state_dir(root) / "pending" / "sync_state.patch.json"


def apply_pending(root: Path | None = None) -> int:
    root = root or repo_root()
    written = apply_memory_patch(root)
    if written is not None:
        print(f"Applied memory patch: {len(written)} file(s).")
        for rel in written:
            print(f"  {rel}")
    pending = sync_patch_path(root)
    target = state_dir(root) / "sync_state.json"
    if not pending.exists():
        if written is None:
            print("No pending patch.")
            return 1
        return 0
    patch = json.loads(pending.read_text(encoding="utf-8"))
    save_sync_state(target, patch)
    pending.unlink()
    print("Applied sync_state patch.")
    return 0


def discard_pending(root: Path) -> list[str]:
    """Delete the pending patches and review. Returns the paths removed. The day's Step 1 and 2 files stay as inputs."""
    removed = []
    for path in (patch_path(root), sync_patch_path(root), review_path(root)):
        if path.exists():
            path.unlink()
            removed.append(path.relative_to(root).as_posix())
    return removed


def main() -> None:
    sys.exit(apply_pending())


if __name__ == "__main__":
    main()
