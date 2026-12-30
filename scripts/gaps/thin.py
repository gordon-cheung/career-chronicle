"""Thin impact framing: kept clusters of a staged day that still lack a result, a How, an impact kind or a radius.

A script decides this, not the model. Impact fill researches thin clusters, the review asks about the rest, and what
stays thin becomes an open question on approval.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from scripts.memory.store import UNCATEGORIZED, Card, initiative_id, initiative_name, load_cards
from scripts.step2.prep import load_events
from scripts.step2.refs import extract_refs
from scripts.step3.prep import load_discern, load_synth

REMOTE_REFS = ("jira:", "gh:pr:", "repo:", "confluence:", "slack:thread:")
CONCRETE_REFS = ("jira:", "gh:pr:", "confluence:", "slack:thread:")
ASK = {
    "result": "what changed as a result",
    "how": "how you did it",
    "impact_kind": "whether it was product or platform work",
    "radius": "which teams or services it reached",
}


def missing_fields(cluster: dict[str, Any], entry: dict[str, Any], date_str: str) -> list[str]:
    missing = [f for f, thin in (
        ("result", not (entry.get("result") or "").strip()),
        ("how", not (entry.get("how") or "").strip() or not cluster.get("competencies")),
        ("impact_kind", cluster.get("impact_kind") == "unclear"),
        ("radius", cluster.get("radius") == "unclear"),
    ) if thin]
    lagging = [g for g in cluster.get("gaps", []) if g["type"] in ("metric", "outcome")]
    if missing == ["result"] and lagging and all((g.get("follow_up_on") or "") > date_str for g in lagging):
        return []
    return missing


def find_thin_clusters(discern: dict[str, Any], synth: dict[str, Any], events: dict[str, dict[str, Any]],
                       cards: dict[str, Card], date_str: str) -> list[dict[str, Any]]:
    entries = {e["cluster"]: e for e in synth.get("entries", [])}
    out = []
    for c in discern["clusters"]:
        if c["decision"] != "keep" or not (missing := missing_fields(c, entries.get(c["id"], {}), date_str)):
            continue
        iid = initiative_id(c["initiative"])
        refs = sorted({r for eid in c["events"] if eid in events for r in extract_refs(events[eid])
                       if r.startswith(REMOTE_REFS)})
        aliases = cards[iid].aliases[:15] if iid in cards else []
        asks = [ASK[f] for f in missing]
        ask = asks[0] if len(asks) == 1 else f"{', '.join(asks[:-1])}{',' * (len(asks) > 2)} and {asks[-1]}"
        out.append({
            "cluster_id": c["id"], "label": c["label"], "initiative": iid,
            "initiative_name": initiative_name(iid, cards, c.get("initiative_name")),
            "missing": missing, "events": c["events"], "refs": refs, "aliases": aliases,
            "mcp_eligible": bool(refs or aliases or iid != UNCATEGORIZED),
            "ask": f"{c['label']}: {ask}?",
        })
    return out


def staged_thin(root: Path, date_str: str) -> list[dict[str, Any]]:
    """Thin clusters of the day as Step 2 judged it and the pending (or approved) synth delta wrote it up."""
    synth = load_synth(root, date_str)
    if synth is None:
        return []
    events = {e["id"]: e for e in load_events(root, date_str)}
    return find_thin_clusters(load_discern(root, date_str), synth, events, load_cards(root), date_str)
