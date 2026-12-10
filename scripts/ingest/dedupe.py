from __future__ import annotations

from scripts.ingest.models import Event

SEEN_MAX = 5000


def event_key(ev: Event) -> str:
    return f"{ev.id}@{ev.version}"


def dedupe_events(
    events: list[Event],
    seen: set[str],
) -> list[Event]:
    out: list[Event] = []
    new_seen: list[str] = []
    for ev in events:
        k = event_key(ev)
        if k in seen:
            continue
        out.append(ev)
        new_seen.append(k)
    return out


def merge_seen(seen_list: list[str], new_keys: list[str]) -> list[str]:
    combined = list(new_keys) + [k for k in seen_list if k not in new_keys]
    return combined[:SEEN_MAX]