from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import yaml

from scripts.check_prereqs import run_checks
from scripts.ingest.brief import build_brief
from scripts.ingest.dedupe import dedupe_events, event_key, merge_seen
from scripts.ingest.fetchers import FetchContext, fetch_daily_note_events, fetch_meetings
from scripts.ingest.fetchers.daily_note import read_daily_note
from scripts.ingest.fetchers.mcp_import import import_mcp
from scripts.ingest.flags import apply_flags
from scripts.ingest.group import assign_groups, link_cross_refs
from scripts.ingest.initiatives import load_initiative_aliases
from scripts.ingest.models import Event
from scripts.ingest.sync_state import build_pending_patch, load_sync_state
from scripts.ingest.writers import write_brief, write_events_jsonl, write_pending_patch
from scripts.paths import config_dir, state_dir
from scripts.validate import validate_brief, verify_brief_quotes


def load_config(root: Path) -> dict[str, Any]:
    path = config_dir(root) / "sources.yaml"
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def parse_day(date_str: str, tz_name: str) -> tuple[datetime, datetime]:
    tz = ZoneInfo(tz_name)
    start = datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=tz)
    end = start + timedelta(days=1)
    return start.astimezone(timezone.utc), end.astimezone(timezone.utc)


def _parse_when(value: str) -> datetime:
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def run_ingest(
    root: Path,
    date_str: str,
    *,
    dry_run: bool = False,
    skip_prereqs: bool = False,
) -> tuple[list[Event], dict]:
    """Normalize the MCP results staged by /cc-daily-sync (state/raw/mcp/<date>/), plus local meeting notes and the
    daily note. Writes events, brief and a pending cursor patch."""
    if not skip_prereqs:
        report = run_checks(root)
        if report.hard_fail:
            raise RuntimeError("Prerequisites failed; run /cc-check-prereqs and fix hard failures")

    config = load_config(root)
    tz = config.get("timezone", "UTC")
    since, until = parse_day(date_str, tz)
    since = since - timedelta(hours=int(config.get("overlap_hours", 36)))
    ctx = FetchContext(root=root, config=config, since=since, until=until)
    login = (config.get("identities") or {}).get("github_login", "")

    all_events, health, source_counts = import_mcp(root, date_str, config)
    for name, fn in (("meetings", fetch_meetings),):
        evs = fn(ctx)
        all_events.extend(evs)
        source_counts[name] = len(evs)
        health[name] = "ok"
    all_events.extend(fetch_daily_note_events(ctx, date_str))

    # Events after the end of the logged day belong to a later day's log. Leave them out (and unseen) so they are
    # not attributed to this day or hidden from their own. Earlier overlap events stay; dedupe handles repeats.
    all_events = [e for e in all_events if _parse_when(e.when) <= until]

    state = load_sync_state(state_dir(root) / "sync_state.json")
    new_events = dedupe_events(all_events, set(state.get("seen") or []))
    for ev in new_events:
        apply_flags(ev, login)

    buckets = assign_groups(new_events)
    link_cross_refs(buckets)

    note_text = read_daily_note(root, date_str)
    window = {"since": since.isoformat(), "until": until.isoformat(), "timezone": tz}
    brief = build_brief(
        date_str, buckets, health, note_text, load_initiative_aliases(root), window, str(uuid.uuid4())[:8]
    )

    berr = validate_brief(brief)
    if berr:
        raise ValueError(f"Brief schema errors: {berr}")
    qerr = verify_brief_quotes(brief, note_text, {e.id: e.to_dict() for e in new_events})
    if qerr:
        raise ValueError(f"Quote verification failed: {qerr}")

    if not dry_run:
        deltas = state_dir(root) / "deltas"
        write_events_jsonl(deltas / f"{date_str}.events.jsonl", new_events)
        write_brief(deltas / f"{date_str}.brief.json", brief)
        new_keys = [event_key(e) for e in new_events]
        patch = build_pending_patch(state, merge_seen(state.get("seen") or [], new_keys), source_counts, until)
        write_pending_patch(state_dir(root) / "pending" / "sync_state.patch.json", patch)

    return new_events, brief
