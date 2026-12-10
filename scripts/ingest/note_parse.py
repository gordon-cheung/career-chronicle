from __future__ import annotations

import re
from typing import Any

from scripts.ingest.jira_keys import extract_jira_keys

# Deterministic claim split (LLM can refine in daily-sync skill; ingestion stays lightweight).
SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+|\n+")
PR_REF = re.compile(r"#(\d+)\b|(?:pr|pull)\s*#?\s*(\d+)", re.I)


def parse_note_claims(note_text: str) -> list[str]:
    if not note_text.strip():
        return []
    parts: list[str] = []
    for chunk in SENTENCE_SPLIT.split(note_text.strip()):
        line = chunk.strip().lstrip("-•").strip()
        if len(line) > 3:
            parts.append(line)
    return parts


def match_claim_to_group(
    quote: str,
    group_id: str,
    events: list[dict[str, Any]],
    aliases: list[str],
) -> tuple[float, str]:
    """Return confidence 0-1 and match basis."""
    q = quote.lower()
    keys = extract_jira_keys(quote)
    for k in keys:
        if k.lower() in group_id.lower() or any(k.lower() in (e.get("title", "") + e.get("text", "")).lower() for e in events):
            return 0.95, "ticket key"
    for m in PR_REF.finditer(quote):
        num = m.group(1) or m.group(2)
        if num and f"#{num}" in " ".join(e.get("url", "") + e.get("title", "") for e in events):
            return 0.9, "pr number"
    for a in aliases:
        if a and len(a) > 2 and a.lower() in q:
            return 0.75, "alias"
    for e in events:
        title = (e.get("title") or "").lower()
        for word in q.split():
            if len(word) > 4 and word in title:
                return 0.6, "keyword"
    return 0.0, ""


def build_note_matches(
    claims: list[str],
    groups: list[dict[str, Any]],
    initiative_aliases: dict[str, list[str]],
) -> tuple[dict[str, list[dict]], list[dict]]:
    """Map group_id -> claims; return self_reported_only unmatched."""
    group_claims: dict[str, list[dict]] = {g["group_id"]: [] for g in groups}
    unmatched: list[dict] = []
    for quote in claims:
        best_gid = None
        best_conf = 0.0
        best_basis = ""
        for g in groups:
            gid = g["group_id"]
            ev_ids = g.get("events", [])
            # events as minimal dicts from builder
            ev_docs = g.get("_event_docs", [])
            aliases = []
            iid = g.get("initiative_id")
            if iid:
                aliases = initiative_aliases.get(iid, [])
            conf, basis = match_claim_to_group(quote, gid, ev_docs, aliases)
            if conf > best_conf:
                best_conf = conf
                best_gid = gid
                best_basis = basis
        if best_gid and best_conf >= 0.6:
            group_claims[best_gid].append({"quote": quote, "basis": best_basis, "confidence": best_conf})
        else:
            unmatched.append({"quote": quote, "matched": False})
    return group_claims, unmatched