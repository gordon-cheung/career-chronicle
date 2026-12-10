from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_STATE = {
    "schema_version": "1",
    "last_success_run": None,
    "sources": {},
    "seen": [],
}


def load_sync_state(path: Path) -> dict[str, Any]:
    if not path.exists():
        return json.loads(json.dumps(DEFAULT_STATE))
    return json.loads(path.read_text(encoding="utf-8"))


def save_sync_state(path: Path, state: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2), encoding="utf-8")
    tmp.replace(path)


def build_pending_patch(
    state: dict[str, Any],
    new_seen: list[str],
    kept_counts: dict[str, int],
    healthy_sources: set[str],
    until: datetime,
) -> dict[str, Any]:
    """Cursors advance only for sources whose health is ok. Counts are events kept, after all filters."""
    patch = json.loads(json.dumps(state))
    patch.pop("first_seen", None)
    patch["seen"] = new_seen
    stamp = until.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    patch["last_success_run"] = stamp
    for src, count in kept_counts.items():
        entry = patch["sources"].setdefault(src, {})
        entry["last_event_count"] = count
        if src in healthy_sources:
            entry["cursor"] = stamp
    return patch
