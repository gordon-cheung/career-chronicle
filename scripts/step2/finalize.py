"""Step 2 finalizer: validate the model's draft and write state/deltas/<date>.discern.json.

The model writes only {"clusters": [...]} to state/raw/step2/<date>/draft.json. The script assigns cluster ids,
adds the rule discards and accounting, and rejects the draft on any failed check.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from scripts.common.guards import check_quote, check_supported
from scripts.common.validate import validate_doc
from scripts.criteria.load import Criteria
from scripts.ingest.writers import write_json
from scripts.memory.store import UNCATEGORIZED, load_answers, load_cards
from scripts.step2.prep import discern_path, load_events, step2_dir
from scripts.step2.refs import cluster_id

FEEDBACK_SOURCES = ("meeting", "self")
STRETCH_SOURCES = ("self", "meeting")


class DraftError(Exception):
    def __init__(self, errors: list[str]):
        super().__init__(f"{len(errors)} validation error(s)")
        self.errors = errors


def _source_texts(events: list[dict[str, Any]], answers: dict[str, str]) -> dict[str, str]:
    texts = {e["id"]: f"{e.get('title', '')}\n{e.get('text', '')}" for e in events}
    texts.update({f"answer:{qid}": text for qid, text in answers.items()})
    return texts


def check_draft(draft: dict[str, Any], bundle: dict[str, Any], events: list[dict[str, Any]],
                crit: Criteria, root: Path, date_str: str) -> list[str]:
    errors: list[str] = []
    clusters = draft.get("clusters")
    if not isinstance(clusters, list):
        return ["draft must be an object with a 'clusters' list"]

    by_id = {e["id"]: e for e in events}
    rule_dropped = {d["event_id"] for d in bundle["rule_discards"]}
    live = [e["id"] for e in events if e["id"] not in rule_dropped]
    seen: dict[str, str] = {}
    for i, c in enumerate(clusters):
        for eid in c.get("events") or []:
            if eid in seen:
                errors.append(f"clusters[{i}]: event {eid} is already in another cluster")
            seen[eid] = c.get("label", str(i))
            if eid not in by_id:
                errors.append(f"clusters[{i}]: unknown event {eid}")
            elif eid in rule_dropped:
                errors.append(f"clusters[{i}]: event {eid} was already discarded by a noise rule")
    missing = [eid for eid in live if eid not in seen]
    if missing:
        errors.append(f"{len(missing)} event(s) are in no cluster: {missing[:5]}")

    known_initiatives = set(load_cards(root)) | {UNCATEGORIZED}
    radius_ids = set(crit.radius_ids)
    competency_ids = {c["id"] for c in crit.competency_index()}
    goal_ids = set(crit.goal_ids)
    answers = load_answers(root, date_str)
    texts = _source_texts(events, answers)
    named_new = {c["initiative"] for c in clusters if str(c.get("initiative", "")).startswith("new:") and c.get("initiative_name")}

    for i, c in enumerate(clusters):
        label = f"clusters[{i}] ({c.get('label', '?')})"
        members = set(c.get("events") or [])
        citable = members | {f"answer:{q}" for q in answers}
        if c.get("decision") != "keep":
            continue
        ini = c.get("initiative", "")
        if ini.startswith("new:"):
            if ini not in named_new:
                errors.append(f"{label}: a new initiative needs initiative_name (on at least one of its clusters)")
            if ini[4:] in known_initiatives:
                errors.append(f"{label}: {ini} already exists; use {ini[4:]}")
        elif ini and ini not in known_initiatives:
            errors.append(f"{label}: unknown initiative {ini!r}; use an existing id or new:<id>")
        if c.get("radius") and c["radius"] not in radius_ids | {"unclear"}:
            errors.append(f"{label}: radius {c['radius']!r} is not in radius_scale {sorted(radius_ids)} or unclear")
        errors += check_supported(label, c.get("inferred") or [], c.get("evidence") or [])
        for comp in c.get("competencies") or []:
            if comp.get("id") not in competency_ids:
                errors.append(f"{label}: unknown competency {comp.get('id')!r}")
        for gid in c.get("goal_ids") or []:
            if gid not in goal_ids:
                errors.append(f"{label}: unknown goal {gid!r}")
        if not c.get("evidence"):
            errors.append(f"{label}: a kept cluster needs at least one evidence quote")
        for j, ev in enumerate(c.get("evidence") or []):
            if ev.get("event_id") not in citable:
                errors.append(f"{label} evidence[{j}]: cites {ev.get('event_id')!r}, which is not in this cluster")
            else:
                errors += check_quote(f"{label} evidence[{j}]", ev.get("quote", ""), texts.get(ev["event_id"]))
        for j, fb in enumerate(c.get("feedback") or []):
            eid = fb.get("event_id", "")
            ev = by_id.get(eid)
            if eid not in citable:
                errors.append(f"{label} feedback[{j}]: cites {eid!r}, which is not in this cluster")
                continue
            if ev is not None and ev.get("direction") != "inbound" and ev["source"] not in FEEDBACK_SOURCES:
                errors.append(f"{label} feedback[{j}]: feedback must come from someone else (an inbound message, meeting or note)")
            errors += check_quote(f"{label} feedback[{j}]", fb.get("words", ""), texts.get(eid))
        if c.get("stretch"):
            ok = any(
                (ev.get("event_id", "").startswith("answer:") or by_id.get(ev.get("event_id"), {}).get("source") in STRETCH_SOURCES)
                for ev in c.get("evidence") or []
            )
            if not ok:
                errors.append(f"{label}: stretch needs evidence quoted from a note, meeting or answer")
    return errors


def finalize_discern(root: Path, date_str: str, crit: Criteria) -> dict[str, Any]:
    out_dir = step2_dir(root, date_str)
    bundle_path, draft_path = out_dir / "bundle.json", out_dir / "draft.json"
    if not bundle_path.exists():
        raise DraftError([f"{bundle_path.relative_to(root)} is missing; run discern-prep first"])
    if not draft_path.exists():
        raise DraftError([f"{draft_path.relative_to(root)} is missing; write the draft first"])
    bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
    try:
        draft = json.loads(draft_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise DraftError([f"draft is not valid JSON: {exc}"]) from exc
    events = load_events(root, date_str)

    clusters = []
    for c in draft.get("clusters") or []:
        c = {k: v for k, v in c.items() if k != "id"}
        clusters.append({"id": cluster_id(c.get("events") or ["empty"]), **c})
    rule_n = len(bundle["rule_discards"])
    kept = sum(len(c["events"]) for c in clusters if c.get("decision") == "keep")
    doc = {
        "schema_version": "1",
        "date": date_str,
        "input_hash": bundle["input_hash"],
        "criteria_sha256": crit.sha256,
        "rule_discards": bundle["rule_discards"],
        "clusters": clusters,
        "accounting": {
            "events": len(events),
            "kept_events": kept,
            "discarded_events": len(events) - kept - rule_n,
            "rule_discarded": rule_n,
        },
    }
    errors = validate_doc("discern.schema.json", doc)
    errors += check_draft({"clusters": clusters}, bundle, events, crit, root, date_str)
    if errors:
        raise DraftError(errors)
    write_json(discern_path(root, date_str), doc)
    return doc
