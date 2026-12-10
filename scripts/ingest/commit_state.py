"""Apply pending sync_state patch after successful downstream write."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from scripts.ingest.sync_state import load_sync_state, save_sync_state
from scripts.common.paths import repo_root, state_dir


def apply_pending(root: Path | None = None) -> int:
    root = root or repo_root()
    pending = state_dir(root) / "pending" / "sync_state.patch.json"
    target = state_dir(root) / "sync_state.json"
    if not pending.exists():
        print("No pending patch.")
        return 1
    patch = json.loads(pending.read_text(encoding="utf-8"))
    save_sync_state(target, patch)
    pending.unlink()
    print("Applied sync_state patch.")
    return 0


def main() -> None:
    sys.exit(apply_pending())


if __name__ == "__main__":
    main()