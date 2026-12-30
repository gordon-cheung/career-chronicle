"""Reference extraction and pre-clustering for Step 2. Deterministic; no model."""

from __future__ import annotations

import hashlib
import re
from collections import defaultdict
from typing import Any

# Project keys start with two letters; issue numbers have no leading zero (rules out "Z0-9" in a regex, "CR-039").
JIRA_KEY = re.compile(r"\b([A-Z]{2}[A-Z0-9]{0,8}-[1-9]\d{0,5})\b")
SLACK_EVENT_ID = re.compile(r"^slack:(D[A-Z0-9]+):")
NOT_JIRA = {"UTF-8", "UTF-16", "ISO-8601", "SHA-1", "SHA-256", "SHA-512", "AES-256", "RFC-2119", "CVE-2024", "CWE-862"}
GH_PR = re.compile(r"github\.com/([\w.-]+/[\w.-]+)/pull/(\d+)")
GH_REPO = re.compile(r"github\.com/([\w.-]+/[\w.-]+)")
SLACK_LINK = re.compile(r"slack\.com/archives/(\w+)/p(\d{10})(\d{6})(?:\?thread_ts=([\d.]+))?")
CONFLUENCE_PAGE = re.compile(r"/pages/(\d+)")

# An event with more distinct references than this (typically a long agent chat) is not used to join clusters;
# its references are still shown to the model.
MAX_JOIN_REFS = 8


def extract_refs(ev: dict[str, Any]) -> list[str]:
    blob = "\n".join([ev.get("title", ""), ev.get("text", ""), ev.get("url", ""), *(ev.get("refs") or [])])
    refs: set[str] = set(ev.get("refs") or [])
    refs.add(ev["id"])
    refs |= {f"jira:{k}" for k in JIRA_KEY.findall(blob) if k not in NOT_JIRA}
    for repo, num in GH_PR.findall(blob):
        refs.add(f"gh:pr:{repo}:{num}")
    for repo in GH_REPO.findall(blob):
        refs.add(f"repo:{repo}")
    for cid, sec, frac, thread in SLACK_LINK.findall(blob):
        refs.add(f"slack:thread:{cid}:{thread or f'{sec}.{frac}'}")
    dm = SLACK_EVENT_ID.match(ev["id"])
    if dm:
        # Messages in one direct-message channel on one day are usually one conversation. The model may split them.
        refs.add(f"slack:dm:{dm.group(1)}")
    if ev.get("source") == "confluence":
        refs |= {f"confluence:{p}" for p in CONFLUENCE_PAGE.findall(blob)}
    # Normalise bare keys some sources put in refs (for example "PROJ-123") to the jira: form.
    refs = {f"jira:{r}" if JIRA_KEY.fullmatch(r) else r for r in refs}
    # A URL in refs is reduced to the forms above.
    refs = {r for r in refs if not r.startswith("http")}
    return sorted(refs)


def cluster_events(events: list[dict[str, Any]], refs: dict[str, list[str]]) -> list[list[str]]:
    """Union events that share a reference. Returns clusters of event ids in a stable order."""
    parent = {e["id"]: e["id"] for e in events}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    by_ref: dict[str, list[str]] = defaultdict(list)
    for e in events:
        if len(refs[e["id"]]) <= MAX_JOIN_REFS:
            for r in refs[e["id"]]:
                if not r.startswith("repo:"):
                    by_ref[r].append(e["id"])
    for ids in by_ref.values():
        for other in ids[1:]:
            ra, rb = find(ids[0]), find(other)
            if ra != rb:
                parent[max(ra, rb)] = min(ra, rb)
    groups: dict[str, list[str]] = defaultdict(list)
    order = {e["id"]: i for i, e in enumerate(events)}
    for e in events:
        groups[find(e["id"])].append(e["id"])
    return sorted((sorted(g, key=order.get) for g in groups.values()), key=lambda g: order[g[0]])


def cluster_id(event_ids: list[str]) -> str:
    return "c-" + hashlib.sha1("|".join(sorted(event_ids)).encode()).hexdigest()[:8]


def alias_matches(card_aliases: list[str], event_refs: set[str], text: str) -> int:
    """How many of a card's aliases match a cluster.

    Aliases: jira:KEY, repo:owner/name, gh:pr:..., slack:thread:..., or plain text (matched as a whole word).
    """
    score = 0
    low = text.lower()
    for alias in card_aliases:
        if alias.startswith("text:") or ":" not in alias:
            phrase = alias.removeprefix("text:").strip().lower()
            score += bool(phrase) and re.search(rf"\b{re.escape(phrase)}\b", low) is not None
        elif alias.startswith("repo:"):
            score += any(r == alias or r.startswith(f"gh:pr:{alias[5:]}:") for r in event_refs)
        else:
            score += alias in event_refs
    return score
