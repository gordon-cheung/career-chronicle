"""Step 3 finalizer: validate the model's draft, render the day, and stage everything as one memory patch.

Writes state/deltas/<date>.synth.json and state/pending/memory.patch.json. commit-state applies the patch.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from scripts.common.guards import check_citations, check_embedded_quotes, check_quote, check_urls, check_what_how
from scripts.common.redact import redact_text
from scripts.common.validate import validate_doc
from scripts.criteria.load import Criteria
from scripts.ingest.writers import write_json
from scripts.memory.patch import write_patch
from scripts.memory.render import load_deltas, render_brag, render_context
from scripts.memory.store import (
    Card, add_question, answered_impact_lines, dump_questions, load_answers, load_cards, load_questions, new_card,
    render_card,
)
from scripts.step2.finalize import DraftError
from scripts.step2.refs import JIRA_KEY
from scripts.step3.prep import initiative_id, load_discern, step3_dir, synth_path
from scripts.step2.prep import load_events

ROLE_LABELS = {
    "sole_owner": "sole owner", "lead": "lead", "core_contributor": "core contributor",
    "contributor": "contributor", "reviewer": "reviewer", "consumer": "consumer",
}
MAX_ALIASES = 40


def check_draft(draft: dict[str, Any], discern: dict[str, Any], events: dict[str, dict[str, Any]],
                answers: dict[str, str]) -> list[str]:
    errors: list[str] = []
    kept = {c["id"]: c for c in discern["clusters"] if c["decision"] == "keep"}
    texts = {eid: f"{e.get('title', '')}\n{e.get('text', '')}\n{e.get('url', '')}" for eid, e in events.items()}
    texts.update({f"answer:{q}": t for q, t in answers.items()})
    answer_ids = {f"answer:{q}" for q in answers}

    seen = [e.get("cluster") for e in draft.get("entries", [])]
    for cid in kept:
        if seen.count(cid) != 1:
            errors.append(f"cluster {cid} ({kept[cid]['label']}) needs exactly one entry; found {seen.count(cid)}")
    for i, e in enumerate(draft.get("entries", [])):
        label = f"entries[{i}] ({e.get('headline', '?')})"
        c = kept.get(e.get("cluster"))
        if c is None:
            errors.append(f"{label}: cluster {e.get('cluster')!r} is not a kept cluster")
            continue
        allowed = set(c["events"]) | answer_ids
        errors += check_citations(label, e.get("cites", []), allowed)
        sources = [texts[x] for x in e.get("cites", []) if x in texts]
        for j, q in enumerate(e.get("quotes") or []):
            if q.get("event_id") not in allowed:
                errors.append(f"{label} quotes[{j}]: cites {q.get('event_id')!r}, which is not in this cluster")
            else:
                errors += check_quote(f"{label} quotes[{j}]", q.get("quote", ""), texts.get(q["event_id"]))
        errors += check_what_how(label, e.get("result"), e.get("result_gap"), e.get("how"), e.get("how_gap"))
        for field in ("headline", "what_i_did", "why", "result", "how"):
            prose = e.get(field) or ""
            errors += check_embedded_quotes(f"{label} {field}", prose, sources)
            errors += check_urls(f"{label} {field}", prose, sources)

    by_initiative: dict[str, set[str]] = {}
    for c in kept.values():
        by_initiative.setdefault(initiative_id(c["initiative"]), set()).update(c["events"])
    for i, card in enumerate(draft.get("cards", [])):
        label = f"cards[{i}] ({card.get('initiative', '?')})"
        allowed = by_initiative.get(card.get("initiative"))
        if allowed is None:
            errors.append(f"{label}: no kept cluster today belongs to this initiative")
            continue
        errors += check_citations(label, card.get("cites", []), allowed | answer_ids)
        sources = [texts[x] for x in card.get("cites", []) if x in texts]
        for prose in [card.get("what_it_is") or ""] + card.get("impact", []) + card.get("my_part", []):
            errors += check_embedded_quotes(label, prose, sources)
            errors += check_urls(label, prose, sources)
    for i, q in enumerate(draft.get("open_questions", [])):
        if q.get("initiative") not in by_initiative:
            errors.append(f"open_questions[{i}]: initiative {q.get('initiative')!r} has no kept cluster today")
    return errors


def alias_candidates(evs: list[dict[str, Any]]) -> list[str]:
    """Jira keys a card should match on later days: only keys in a GitHub or Jira event's own title or id.

    Agent chats and Slack mention many unrelated keys in passing, so they never add aliases.
    """
    out: list[str] = []
    for e in evs:
        if e["source"] not in ("github", "jira"):
            continue
        keys = JIRA_KEY.findall(e.get("title") or "")
        if e["id"].startswith("jira:"):
            keys.append(e["id"][5:])
        out += [f"jira:{k}" for k in keys if f"jira:{k}" not in out]
    return out


def _drop_dated(lines: list[str], date_str: str) -> list[str]:
    return [ln for ln in lines if not ln.startswith(f"- {date_str}")]


def _first_line(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()[:140]


def update_cards(cards: dict[str, Card], date_str: str, discern: dict[str, Any], draft: dict[str, Any],
                 events: dict[str, dict[str, Any]], qdoc: dict[str, Any]) -> dict[str, Card]:
    """Apply today's clusters and card notes. Re-running a day replaces that day's dated lines, never duplicates."""
    touched: dict[str, Card] = {}
    notes = {c["initiative"]: c for c in draft.get("cards", [])}
    kept = [c for c in discern["clusters"] if c["decision"] == "keep"]
    names = {initiative_id(c["initiative"]): c["initiative_name"] for c in kept if c.get("initiative_name")}
    for c in kept:
        cid = initiative_id(c["initiative"])
        card = touched.get(cid) or cards.get(cid) or new_card(cid, names.get(cid, cid), date_str)
        if cid not in touched:
            for title in ("Impact", "My part", "Evidence log"):
                card.sections[title] = "\n".join(_drop_dated(card.section_lines(title), date_str))
        touched[cid] = card
        f = card.front
        f["last_activity"] = max(str(f.get("last_activity") or date_str), date_str)
        f["my_role"] = f.get("my_role") or ROLE_LABELS.get(c["role"], c["role"])
        f["kind"] = f.get("kind") or (None if c["impact_kind"] == "unclear" else c["impact_kind"])
        f["competencies"] = sorted(set(f.get("competencies") or []) | {x["id"] for x in c.get("competencies", [])})
        aliases = list(f.get("aliases") or [])
        for alias in alias_candidates([events[e] for e in c["events"] if e in events]):
            if alias not in aliases and len(aliases) < MAX_ALIASES:
                aliases.append(alias)
        f["aliases"] = aliases
        log = card.section_lines("Evidence log")
        for eid in c["events"]:
            e = events.get(eid)
            if e:
                link = f" ({e['url']})" if e.get("url") else ""
                log.append(f"- {date_str} [{e['source']}] {_first_line(e.get('title') or e.get('text', ''))}{link}")
        card.sections["Evidence log"] = "\n".join(log)

    for cid, card in touched.items():
        note = notes.get(cid, {})
        if note.get("what_it_is") and not card.section_lines("What it is and why it exists"):
            card.sections["What it is and why it exists"] = note["what_it_is"].strip()
        for title, key in (("Impact", "impact"), ("My part", "my_part")):
            lines = card.section_lines(title) + [f"- {date_str}: {b.strip()}" for b in note.get(key, []) if b.strip()]
            card.sections[title] = "\n".join(lines)
    for cid, card in {**cards, **touched}.items():
        answered = answered_impact_lines(qdoc, cid, date_str)
        if answered:
            if cid not in touched:
                card.sections["Impact"] = "\n".join(_drop_dated(card.section_lines("Impact"), date_str))
            card.sections["Impact"] = "\n".join(card.section_lines("Impact") + answered)
            touched[cid] = card
        qs = [q for q in qdoc["questions"] if q["initiative"] == cid and q["status"] != "resolved"]
        gaps = "\n".join(
            f"- {q['id']} ({q['type']}): {q['ask']}" + (f" Ask: {q['who_to_ask']}." if q.get("who_to_ask") else "")
            for q in qs
        )
        if cid in touched or gaps != "\n".join(card.section_lines("Open gaps")):
            card.sections["Open gaps"] = gaps
            touched[cid] = card
    return touched


def apply_answers(qdoc: dict[str, Any], answers: dict[str, str], date_str: str) -> list[str]:
    applied = []
    by_id = {q["id"]: q for q in qdoc["questions"]}
    for qid, text in answers.items():
        q = by_id.get(qid)
        if not q or q["status"] == "resolved":
            continue
        m = re.match(r"^(ACTUAL|PROJECTED|TEAM-CONTEXT|UNVERIFIED)\s*:\s*(.*)$", text, re.S)
        q.update(status="resolved", resolved_on=date_str, answer=(m.group(2) if m else text).strip(),
                 label=m.group(1) if m else "UNVERIFIED")
        applied.append(qid)
    return applied


def _tags(c: dict[str, Any], crit: Criteria) -> str:
    tags = [] if c["impact_kind"] == "unclear" else [c["impact_kind"].capitalize()]
    tags += [", ".join(w.capitalize() for w in c["work_type"]), crit.radius_label(c["radius"])]
    return ", ".join(tags + (["Stretch"] if c.get("stretch") else []))


def render_day(date_str: str, discern: dict[str, Any], synth: dict[str, Any], events: dict[str, dict[str, Any]],
               cards: dict[str, Card], crit: Criteria, qdoc: dict[str, Any]) -> str:
    kept = {c["id"]: c for c in discern["clusters"] if c["decision"] == "keep"}
    acc = discern["accounting"]
    out = [f"# {date_str}", "",
           f"_{acc['events']} events: {acc['kept_events']} kept in {len(kept)} entries, "
           f"{acc['discarded_events'] + acc['rule_discarded']} discarded._", ""]
    by_initiative: dict[str, list[dict[str, Any]]] = {}
    for e in synth["entries"]:
        by_initiative.setdefault(initiative_id(kept[e["cluster"]]["initiative"]), []).append(e)
    for iid, entries in by_initiative.items():
        out += [f"## {cards[iid].name if iid in cards else kept[entries[0]['cluster']]['initiative']}", ""]
        for e in entries:
            c = kept[e["cluster"]]
            comps = ", ".join(x["id"] + (f" ({crit.next_level})" if x["next_level"] else "")
                              for x in c.get("competencies", []))
            out += [f"### {e['headline']} ({_tags(c, crit)})", "",
                    f"_Role: {ROLE_LABELS.get(c['role'], c['role'])}_", "",
                    f"- **What I did:** {e['what_i_did']}"]
            if e.get("why"):
                out.append(f"- **Why:** {e['why']}")
            out.append(f"- **Result:** {e['result']}" if e.get("result") else f"- **Result:** TODO: {e.get('result_gap')}")
            out.append(f"- **How:** {e['how']}" if e.get("how") else f"- **How:** TODO: {e.get('how_gap')}")
            if comps:
                out.append(f"- **Competencies:** {comps}")
            for q in e.get("quotes") or []:
                out.append(f"- > “{q['quote']}” ({q['event_id']})")
            for f in c.get("feedback", []):
                out.append(f"- **Feedback** from {f['from']} ({f['kind']}): “{f['words']}”")
            links = [f"[{events[x]['source']}]({events[x]['url']})" for x in e["cites"]
                     if x in events and events[x].get("url")]
            out += ([f"- **Evidence:** {', '.join(links)}"] if links else []) + [""]
    if not synth["entries"]:
        out += ["_Nothing kept today._", ""]
    asks = {q["id"]: q for q in qdoc["questions"]}
    new_qs = [asks[q] for q in synth.get("questions_added", []) if asks.get(q, {}).get("created") == date_str]
    if new_qs:
        out += ["## New open questions", ""] + [f"- {q['id']} ({q['type']}): {q['ask']}" for q in new_qs] + [""]
    answered = [asks[q] for q in synth.get("answers_applied", []) if q in asks]
    if answered:
        out += ["## Answers applied", ""] + [f"- {q['id']}: {q['answer']} ({q['label']})" for q in answered] + [""]
    return redact_text("\n".join(out))


def finalize_synth(root: Path, date_str: str, crit: Criteria) -> dict[str, Any]:
    out_dir = step3_dir(root, date_str)
    bundle_path, draft_path = out_dir / "bundle.json", out_dir / "draft.json"
    for p, hint in ((bundle_path, "run synth-prep first"), (draft_path, "write the draft first")):
        if not p.exists():
            raise DraftError([f"{p.relative_to(root)} is missing; {hint}"])
    bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
    try:
        draft = json.loads(draft_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise DraftError([f"draft is not valid JSON: {exc}"]) from exc
    discern = load_discern(root, date_str)
    events = {e["id"]: e for e in load_events(root, date_str)}
    answers = load_answers(root, date_str)
    qdoc = load_questions(root)

    applied = apply_answers(qdoc, answers, date_str)
    added: list[str] = []
    for c in (c for c in discern["clusters"] if c["decision"] == "keep"):
        for g in c.get("gaps", []):
            added.append(add_question(qdoc, initiative=initiative_id(c["initiative"]), qtype=g["type"], ask=g["ask"],
                                      date_str=date_str, who_to_ask=g.get("who_to_ask"), follow_up_on=g.get("follow_up_on")))
    for q in draft.get("open_questions", []):
        added.append(add_question(qdoc, initiative=q["initiative"], qtype=q["type"], ask=q["ask"], date_str=date_str,
                                  who_to_ask=q.get("who_to_ask"), follow_up_on=q.get("follow_up_on")))
    synth = {
        "schema_version": "1",
        "date": date_str,
        "input_hash": bundle["input_hash"],
        "entries": draft.get("entries", []),
        "cards": draft.get("cards", []),
        "open_questions": draft.get("open_questions", []),
        "questions_added": sorted(set(added), key=lambda x: int(x[1:])),
        "answers_applied": applied,
    }
    errors = validate_doc("synth.schema.json", synth)
    if not errors:
        errors = check_draft(draft, discern, events, answers)
    if errors:
        raise DraftError(errors)

    cards = load_cards(root)
    touched = update_cards(cards, date_str, discern, draft, events, qdoc)
    all_cards = {**cards, **touched}
    files = {f"memory/initiatives/{cid}.md": redact_text(render_card(card)) for cid, card in touched.items()}
    files[f"worklog/{date_str[:4]}/{date_str}.md"] = render_day(date_str, discern, synth, events, all_cards, crit, qdoc)
    files["memory/open-questions.json"] = dump_questions(qdoc)
    synths = load_deltas(root, "synth", {date_str: synth})
    files["memory/context.md"] = render_context(date_str, all_cards, qdoc, synths)
    files["worklog/brag.md"] = render_brag(crit, all_cards, qdoc, load_deltas(root, "discern"), synths)
    write_json(synth_path(root, date_str), synth)
    write_patch(root, "synthesize", date_str, files)
    return synth
