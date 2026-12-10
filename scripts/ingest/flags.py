from __future__ import annotations

import re
from typing import Any

from scripts.ingest.models import Event

RULE_VERSION = "1"

PRAISE_WORDS = re.compile(r"\b(thanks|thank you|kudos|great job|nice catch|well done|appreciate)\b", re.I)
NUMBER = re.compile(
    r"(\d+(?:\.\d+)?)\s*(%|(?:ms|s|sec|seconds?|minutes?|mins?|hours?|users?|clients?|teams?|dollars?|rps|rpm|p\d{2})\b)",
    re.I,
)
REVERT = re.compile(r"\b(revert|rollback|hotfix|incident|postmortem|rca|sev[- ]?[12])\b", re.I)


def apply_flags(events: list[Event] | Event, my_login: str) -> None:
    if isinstance(events, Event):
        events = [events]
    for ev in events:
        ev.flags = []
        combined = f"{ev.title} {ev.text}"
        body = ev.text or ev.title
        if ev.kind == "praise_or_feedback" or PRAISE_WORDS.search(combined):
            if ev.my_role in ("mentioned", "author", "reviewer") or my_login.lower() in combined.lower():
                ev.flags.append(
                    {
                        "type": "praise",
                        "quote": _extract_praise_snippet(body),
                        "rule_version": RULE_VERSION,
                    }
                )
        for m in NUMBER.finditer(combined):
            ev.flags.append(
                {
                    "type": "number_candidate",
                    "value": m.group(1),
                    "unit": m.group(2),
                    "span": m.group(0),
                    "looks_like": "unknown",
                    "label": "UNVERIFIED",
                    "rule_version": RULE_VERSION,
                }
            )
        if REVERT.search(combined):
            ev.flags.append(
                {
                    "type": "revert_or_incident_mention",
                    "authored_by_me": ev.my_role == "author",
                    "rule_version": RULE_VERSION,
                }
            )
        if ev.kind == "review_given" or (ev.source == "github" and ev.my_role == "reviewer"):
            ev.flags.append(
                {
                    "type": "review_of_others",
                    "rule_version": RULE_VERSION,
                }
            )
        if ev.kind == "design_doc" or ev.source == "confluence":
            if ev.my_role == "author":
                ev.flags.append({"type": "doc_authored", "rule_version": RULE_VERSION})


def _extract_praise_snippet(text: str, max_len: int = 120) -> str:
    for line in text.splitlines():
        if PRAISE_WORDS.search(line):
            return line.strip()[:max_len]
    return text.strip()[:max_len]


def summarize_group_flags(events: list[Event]) -> tuple[list[str], list[dict[str, Any]]]:
    types: set[str] = set()
    evidence: list[dict[str, Any]] = []
    for ev in events:
        for f in ev.flags or []:
            t = f.get("type", "")
            if t:
                types.add(t)
            if t == "praise":
                evidence.append(
                    {
                        "flag": "praise",
                        "who": "",
                        "quote": f.get("quote", ""),
                        "url": ev.url,
                    }
                )
    return sorted(types), evidence