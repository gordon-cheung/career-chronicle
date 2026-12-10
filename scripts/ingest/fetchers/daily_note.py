from __future__ import annotations

from pathlib import Path

from scripts.ingest.fetchers.base import FetchContext
from scripts.ingest.models import Event, content_version, make_event_id
from scripts.ingest.redact import redact_text


def read_daily_note(root: Path, date_str: str) -> str:
    path = root / "inbox" / "daily" / f"{date_str}.md"
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def fetch_daily_note_events(ctx: FetchContext, date_str: str) -> list[Event]:
    text = read_daily_note(ctx.root, date_str)
    if not text.strip():
        return []
    eid = make_event_id("self", "daily-note", date_str)
    ver = content_version(text)
    return [
        Event(
            id=eid,
            source="self",
            kind="other",
            version=ver,
            when=f"{date_str}T12:00:00Z",
            my_role="self_reported",
            title=f"Daily note {date_str}",
            url=f"file://{ctx.root / 'inbox' / 'daily' / f'{date_str}.md'}",
            text=redact_text(text),
        )
    ]