from __future__ import annotations

from scripts.ingest.models import Event

SEEN_MAX = 5000


def event_key(ev: Event) -> str:
    return f"{ev.id}@{ev.version}"


def split_seen(events: list[Event], seen: set[str]) -> tuple[list[Event], list[Event]]:
    """Return (new events, events already seen)."""
    new: list[Event] = []
    old: list[Event] = []
    for ev in events:
        (old if event_key(ev) in seen else new).append(ev)
    return new, old


def merge_seen(seen_list: list[str], new_keys: list[str]) -> list[str]:
    combined = list(new_keys) + [k for k in seen_list if k not in new_keys]
    return combined[:SEEN_MAX]
