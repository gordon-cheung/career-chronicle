from __future__ import annotations

from typing import Any

from scripts.ingest.flags import summarize_group_flags
from scripts.ingest.initiatives import match_initiative
from scripts.ingest.models import Event
from scripts.ingest.note_parse import build_note_matches, parse_note_claims
from scripts.validate import RULE_VERSION, SCHEMA_VERSION

MAX_GROUPS = 80
NOTABLE_FLAGS = {"praise", "number_candidate", "revert_or_incident_mention", "review_of_others", "doc_authored"}


def corroboration_for(events: list[Event], evidence: list[dict]) -> str:
    if evidence:
        return "third_party"
    if any(e.source != "self" for e in events):
        return "tool_anchor"
    return "self_only"


def missing_codes_for(events: list[Event], flags: list[str], note_claims: list[dict]) -> list[str]:
    missing: list[str] = []
    has_number = "number_candidate" in flags
    if not has_number and any(e.kind in ("code_change", "design_doc") for e in events):
        missing.append("metric")
    if not note_claims:
        missing.append("why")
    if "praise" not in flags:
        missing.append("feedback")
    return list(dict.fromkeys(missing))


def build_brief(
    date_str: str,
    buckets: dict[str, list[Event]],
    health: dict[str, str],
    note_text: str,
    initiative_aliases: dict[str, list[str]],
    window: dict[str, str],
    run_id: str,
) -> dict[str, Any]:
    note_status = "absent"
    if (note_text or "").strip():
        note_status = "present"
    claims = parse_note_claims(note_text)
    groups: list[dict[str, Any]] = []
    for gid, evs in sorted(buckets.items(), key=lambda x: -len(x[1]))[:MAX_GROUPS]:
        flag_types, evidence = summarize_group_flags(evs)
        iid = match_initiative(gid, evs, initiative_aliases)
        ev_docs = [e.to_dict() for e in evs]
        g = {
            "group_id": gid,
            "title": evs[0].title if evs else gid,
            "initiative_id": iid,
            "events": [e.id for e in evs],
            "my_roles": list(dict.fromkeys([e.my_role for e in evs])),
            "flags": flag_types,
            "evidence": evidence,
            "corroboration": corroboration_for(evs, evidence),
            "my_note_claims": [],
            "missing": [],
            "_event_docs": ev_docs,
        }
        groups.append(g)

    group_claims, self_only = build_note_matches(claims, groups, initiative_aliases)
    for g in groups:
        g["my_note_claims"] = group_claims.get(g["group_id"], [])
        g["missing"] = missing_codes_for(
            [Event.from_dict(d) for d in g["_event_docs"]],
            g["flags"],
            g["my_note_claims"],
        )
        del g["_event_docs"]

    mentioned_gids = {g["group_id"] for g in groups if g["my_note_claims"]}
    not_mentioned: list[dict] = []
    for g in groups:
        reasons = [f for f in g["flags"] if f in NOTABLE_FLAGS]
        if reasons and g["group_id"] not in mentioned_gids:
            not_mentioned.append({"group_id": g["group_id"], "reason": reasons})

    overflow = []
    if len(buckets) > MAX_GROUPS:
        overflow = [e.id for gid in sorted(buckets.keys())[MAX_GROUPS:] for e in buckets[gid]]

    return {
        "date": date_str,
        "schema_version": SCHEMA_VERSION,
        "rule_version": RULE_VERSION,
        "run_id": run_id,
        "window": window,
        "note_status": note_status,
        "health": health,
        "groups": groups,
        "self_reported_only": self_only,
        "not_mentioned": not_mentioned,
        "overflow_event_ids": overflow,
    }