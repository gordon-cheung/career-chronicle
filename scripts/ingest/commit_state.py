"""Apply pending patches after a successful run: the memory patch (worklog/, memory/) first, then the sync cursor."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from scripts.ingest.sync_state import load_sync_state, save_sync_state
from scripts.common.paths import repo_root, state_dir
from scripts.memory.patch import apply_memory_patch


def apply_pending(root: Path | None = None) -> int:
    root = root or repo_root()
    written = apply_memory_patch(root)
    if written is not None:
        print(f"Applied memory patch: {len(written)} file(s).")
        for rel in written:
            print(f"  {rel}")
    pending = state_dir(root) / "pending" / "sync_state.patch.json"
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


def main() -> None:
    sys.exit(apply_pending())


if __name__ == "__main__":
    main()
