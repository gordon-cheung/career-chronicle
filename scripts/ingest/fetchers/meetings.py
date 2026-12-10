from __future__ import annotations

from datetime import datetime
from pathlib import Path

from scripts.ingest.fetchers.base import FetchContext
from scripts.ingest.models import Event, content_version, make_event_id
from scripts.ingest.redact import redact_text


def fetch_meetings(ctx: FetchContext) -> list[Event]:
    rel = (ctx.config.get("meetings") or {}).get("inbox_dir", "inbox/meetings")
    inbox = ctx.root / rel
    if not inbox.exists():
        return []
    events: list[Event] = []
    for path in sorted(inbox.glob("*")):
        if path.is_dir():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        mtime = datetime.utcfromtimestamp(path.stat().st_mtime).isoformat() + "Z"
        if ctx.since.replace(tzinfo=None) > datetime.utcfromtimestamp(path.stat().st_mtime):
            continue
        eid = make_event_id("meeting", path.name)
        ver = content_version(text[:2000])
        events.append(
            Event(
                id=eid,
                source="meeting",
                kind="meeting",
                version=ver,
                when=mtime,
                my_role="attendee",
                title=path.stem,
                url=f"file://{path}",
                text=redact_text(text[:8000]),
            )
        )
    return events