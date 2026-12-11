"""Step 1 (ingestion). See docs/process.md.

Inputs : state/raw/mcp/<date>/ (staged by the cc-step-ingest skill), inbox/daily/<date>.md, inbox/meetings/, agent chats.
Outputs: state/deltas/<date>.events.jsonl, state/deltas/<date>.read.json, state/pending/sync_state.patch.json.
"""

from __future__ import annotations

import hashlib
import json
import uuid
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import yaml

from scripts.prereqs.check_prereqs import run_checks
from scripts.ingest.dedupe import event_key, merge_seen, split_seen
from scripts.ingest.fetchers import FetchContext, fetch_agent_chats, fetch_daily_note_events, fetch_meetings
from scripts.ingest.fetchers.mcp_import import QUERIES, import_mcp
from scripts.ingest.models import Event
from scripts.ingest.sync_state import build_pending_patch, load_sync_state
from scripts.ingest.writers import write_events_jsonl, write_json
from scripts.common.paths import config_dir, state_dir
from scripts.common.validate import validate_event, validate_read

LOCAL_SOURCES = ("meeting", "self", "cursor", "claude")


def load_config(root: Path) -> dict[str, Any]:
    path = config_dir(root) / "sources.yaml"
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def parse_day(date_str: str, tz_name: str) -> tuple[datetime, datetime]:
    tz = ZoneInfo(tz_name)
    start = datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=tz)
    return start.astimezone(timezone.utc), (start + timedelta(days=1)).astimezone(timezone.utc)


def _parse_when(value: str) -> datetime:
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _local_inputs(
    root: Path,
    date_str: str,
    meetings: list[Event],
    agent_inputs: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    note = root / "inbox" / "daily" / f"{date_str}.md"
    items: list[dict[str, Any]] = [
        {
            "kind": "note",
            "path": str(note.relative_to(root)),
            "status": "present" if note.exists() else "absent",
            "sha256": _sha256(note) if note.exists() else None,
        }
    ]
    for ev in meetings:
        path = Path(ev.url.removeprefix("file://"))
        items.append(
            {
                "kind": "meeting",
                "path": str(path.relative_to(root)) if path.is_relative_to(root) else str(path),
                "status": "present",
                "sha256": _sha256(path) if path.exists() else None,
            }
        )
    items.extend(agent_inputs)
    return items


def _existing_keys(path: Path) -> set[str]:
    """Keys already written for this date, so a re-run of the same day reproduces its events."""
    if not path.exists():
        return set()
    keys: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            d = json.loads(line)
            keys.add(f"{d['id']}@{d['version']}")
    return keys


def run_ingest(
    root: Path, date_str: str, *, dry_run: bool = False, skip_prereqs: bool = False
) -> tuple[list[Event], dict[str, Any]]:
    if not skip_prereqs and run_checks(root).hard_fail:
        raise RuntimeError("Prerequisites failed; run /cc-check-prereqs and fix hard failures")

    config = load_config(root)
    tz = config.get("timezone", "UTC")
    day_start, until = parse_day(date_str, tz)
    since = day_start - timedelta(hours=int(config.get("overlap_hours", 36)))
    ctx = FetchContext(root=root, config=config, since=since, until=until)

    today = datetime.now(ZoneInfo(tz)).date().isoformat()
    imp = import_mcp(root, date_str, config, snapshot=not dry_run, historical=date_str < today)
    meetings = fetch_meetings(ctx)
    notes = fetch_daily_note_events(ctx, date_str)
    agent_events, agent_inputs, agent_health = fetch_agent_chats(ctx)
    parsed_events = imp.events + meetings + notes + agent_events
    parsed = Counter(e.source for e in parsed_events)

    dropped = list(imp.drops)

    def drop(events: list[Event], reason: str) -> None:
        dropped.extend({"id": e.id, "source": e.source, "when": e.when, "reason": reason} for e in events)

    # Events after the end of the logged day belong to a later day; they stay unseen for that day.
    in_window = [e for e in parsed_events if _parse_when(e.when) <= until]
    drop([e for e in parsed_events if _parse_when(e.when) > until], "after_window")

    state = load_sync_state(state_dir(root) / "sync_state.json")
    deltas = state_dir(root) / "deltas"
    events_path = deltas / f"{date_str}.events.jsonl"
    seen = set(state.get("seen") or []) - _existing_keys(events_path)
    kept, already_seen = split_seen(in_window, seen)
    drop(already_seen, "already_seen")

    sources: dict[str, dict[str, Any]] = {}
    for src in [*QUERIES, *LOCAL_SOURCES]:
        counts = Counter(d["reason"] for d in dropped if d["source"] == src)
        sources[src] = {
            "health": (
                imp.health.get(src)
                or agent_health.get(src)
                or ("ok" if parsed[src] or src == "meeting" else "absent")
            ),
            "parsed": parsed[src] + counts["bot"] + counts["self_dm"],
            "dropped": {r: counts[r] for r in ("bot", "self_dm", "after_window", "already_seen") if counts[r]},
            "kept": sum(1 for e in kept if e.source == src),
        }

    read = {
        "schema_version": "1",
        "date": date_str,
        "run_id": str(uuid.uuid4())[:8],
        "window": {"since": since.isoformat(), "until": until.isoformat(), "timezone": tz},
        "queries": imp.queries,
        "local_inputs": _local_inputs(root, date_str, meetings, agent_inputs),
        "sources": sources,
        "dropped": dropped,
    }

    errors = [f"{e.id}: {m}" for e in kept for m in validate_event(e.to_dict())] + validate_read(read)
    if errors:
        raise ValueError(f"Schema errors: {errors[:5]}")

    if not dry_run:
        write_events_jsonl(events_path, kept)
        write_json(deltas / f"{date_str}.read.json", read)
        healthy = {s for s, v in sources.items() if v["health"] == "ok"}
        patch = build_pending_patch(
            state,
            merge_seen(state.get("seen") or [], [event_key(e) for e in kept]),
            {s: v["kept"] for s, v in sources.items()},
            healthy,
            until,
        )
        write_json(state_dir(root) / "pending" / "sync_state.patch.json", patch)

    return kept, read
