from __future__ import annotations

import re
from collections import defaultdict

from scripts.ingest.jira_keys import primary_group_key
from scripts.ingest.models import Event

PR_URL = re.compile(r"https://github\.com/[\w.-]+/[\w.-]+/pull/\d+")


def assign_groups(events: list[Event]) -> dict[str, list[Event]]:
    """Deterministic grouping with stable ids.

    1. Primary key: first Jira key in the title/text (so a PR, its ticket and a branch merge), else the event id.
    2. Slack messages (and other free text) that link a PR we also fetched join that PR's group.
    """
    buckets: dict[str, list[Event]] = defaultdict(list)
    url_to_group: dict[str, str] = {}
    pending_links: list[Event] = []

    for ev in events:
        if ev.source == "self":
            continue
        if ev.source in ("slack", "meeting") and PR_URL.search(ev.text or ""):
            pending_links.append(ev)  # decide after all PR events have a group
            continue
        gk = primary_group_key(ev) or ev.id
        buckets[gk].append(ev)
        if ev.url:
            url_to_group[ev.url] = gk

    for ev in pending_links:
        gk = None
        for url in PR_URL.findall(ev.text or ""):
            if url in url_to_group:
                gk = url_to_group[url]
                break
        buckets[gk or primary_group_key(ev) or ev.id].append(ev)
    return dict(buckets)


def link_cross_refs(buckets: dict[str, list[Event]]) -> None:
    for gid, evs in buckets.items():
        for ev in evs:
            ev.group_ids = list(dict.fromkeys([gid, *ev.group_ids]))


def group_title(events: list[Event]) -> str:
    if not events:
        return "Untitled"
    prs = [e for e in events if e.id.startswith("gh:pr:")]
    if prs:
        return prs[0].title
    return events[0].title
