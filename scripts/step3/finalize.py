"""Step 3 finalizer: validate the model's draft, render the worklog, and stage everything as one memory patch.

Writes state/reviews/<date>-r<NN>.md, the immutable view the user approves, then state/pending/memory.patch.json,
which carries the day's synth delta and points at that review. commit-state applies the patch;
state/deltas/<date>.synth.json exists only then.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from scripts.common.guards import (
    check_citations, check_embedded_quotes, check_numbers, check_quote, check_result_basis, check_supported, check_urls,
    check_what_how,
)
from scripts.common.redact import redact_text
from scripts.common.validate import validate_doc
from scripts.criteria.load import Criteria
from scripts.memory.patch import allocate_review, load_patch, write_patch
from scripts.memory.render import (
    ROLE_LABELS, entry_blocks, first_line, load_deltas, render_brag, render_context, render_log, render_review,
)
from scripts.memory.store import (
    UNCATEGORIZED, Card, Source, add_question, answered_impact_lines, day_sources, dump_questions, initiative_id,
    load_answers, load_cards, load_gap_delta, load_questions, new_card, render_card, review_notes_path,
)
from scripts.gaps.resolve import gaps_config
from scripts.gaps.thin import find_thin_clusters
from scripts.step2.finalize import DraftError
from scripts.step2.refs import JIRA_KEY
from scripts.step3.prep import load_discern, step3_dir, synth_path
from scripts.step2.prep import load_events

MAX_ALIASES = 40


def check_draft(draft: dict[str, Any], discern: dict[str, Any], events: dict[str, dict[str, Any]],
                extra: dict[str, Source]) -> list[str]:
    errors: list[str] = []
    kept = {c["id"]: c for c in discern["clusters"] if c["decision"] == "keep"}
    texts = {eid: f"{e.get('title', '')}\n{e.get('text', '')}\n{e.get('url', '')}" for eid, e in events.items()}
    texts.update({k: s.text for k, s in extra.items()})
    citable = {cid: set(c["events"]) | {k for k, s in extra.items() if s.citable_by(c)} for cid, c in kept.items()}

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
        allowed = citable[c["id"]]
        errors += check_citations(label, e.get("cites", []), allowed)
        sources = [texts[x] for x in e.get("cites", []) if x in texts]
        for j, q in enumerate(e.get("quotes") or []):
            if q.get("event_id") not in allowed:
                errors.append(f"{label} quotes[{j}]: cites {q.get('event_id')!r}, which is not in this cluster")
            else:
                errors += check_quote(f"{label} quotes[{j}]", q.get("quote", ""), texts.get(q["event_id"]))
        errors += check_what_how(label, e.get("result"), e.get("result_gap"), e.get("how"), e.get("how_gap"))
        inferred = ["result"] * (e.get("result_basis") == "qualitative") + ["how"] * (e.get("how_basis") == "inferred")
        errors += check_supported(label, inferred, e.get("quotes") or [])
        followup = any(g["type"] in ("metric", "outcome") for g in c.get("gaps", [])) or any(
            q.get("type") in ("metric", "outcome") and q.get("initiative") == initiative_id(c["initiative"])
            for q in draft.get("open_questions", []))
        errors += check_result_basis(label, e, followup)
        for field in ("headline", "what_i_did", "why", "result", "how"):
            prose = e.get(field) or ""
            errors += check_embedded_quotes(f"{label} {field}", prose, sources)
            errors += check_urls(f"{label} {field}", prose, sources)
            errors += check_numbers(f"{label} {field}", prose, sources)

    by_initiative: dict[str, set[str]] = {}
    for c in kept.values():
        by_initiative.setdefault(initiative_id(c["initiative"]), set()).update(citable[c["id"]])
    for i, card in enumerate(draft.get("cards", [])):
        label = f"cards[{i}] ({card.get('initiative', '?')})"
        if card.get("initiative") == UNCATEGORIZED:
            errors.append(f"{label}: {UNCATEGORIZED} work gets no card; put the detail in its entry")
            continue
        allowed = by_initiative.get(card.get("initiative"))
        if allowed is None:
            errors.append(f"{label}: no kept cluster today belongs to this initiative")
            continue
        errors += check_citations(label, card.get("cites", []), allowed)
        sources = [texts[x] for x in card.get("cites", []) if x in texts]
        for prose in [card.get("what_it_is") or ""] + card.get("impact", []) + card.get("my_part", []):
            errors += check_embedded_quotes(label, prose, sources)
            errors += check_urls(label, prose, sources)
            errors += check_numbers(label, prose, sources)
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


def update_cards(cards: dict[str, Card], date_str: str, discern: dict[str, Any], draft: dict[str, Any],
                 events: dict[str, dict[str, Any]], qdoc: dict[str, Any]) -> dict[str, Card]:
    """Apply today's clusters and card notes. Re-running a day replaces that day's dated lines, never duplicates."""
    touched: dict[str, Card] = {}
    notes = {c["initiative"]: c for c in draft.get("cards", [])}
    kept = [c for c in discern["clusters"] if c["decision"] == "keep" and c["initiative"] != UNCATEGORIZED]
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
                log.append(f"- {date_str} [{e['source']}] {first_line(e.get('title') or e.get('text', ''))}{link}")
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


def finalize_synth(root: Path, date_str: str, crit: Criteria) -> tuple[dict[str, Any], bool]:
    """Stage the day for review. Returns (synth delta, review needed: approving changes log.md or brag.md)."""
    out_dir = step3_dir(root, date_str)
    bundle_path, draft_path = out_dir / "bundle.json", out_dir / "draft.json"
    for p, hint in ((bundle_path, "run synth-prep first"), (draft_path, "write the draft first")):
        if not p.exists():
            raise DraftError([f"{p.relative_to(root)} is missing; {hint}"])
    pending = load_patch(root)
    if pending and (pending["created_by"], pending["date"]) != ("synthesize", date_str):
        raise DraftError([f"a memory patch from {pending['created_by']} for {pending['date']} is already pending; "
                          "approve it (commit-state) or reject it (discard-pending) first"])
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
    synth = {
        "schema_version": "1",
        "date": date_str,
        "input_hash": bundle["input_hash"],
        "entries": draft.get("entries", []),
        "cards": draft.get("cards", []),
        "open_questions": draft.get("open_questions", []),
    }
    errors = validate_doc("synth.schema.json", synth)
    if not errors:
        errors = check_draft(draft, discern, events, day_sources(root, date_str))
    if errors:
        raise DraftError(errors)
    cards = load_cards(root)
    gdoc = load_gap_delta(root, date_str) or {"clusters": []}
    thin = find_thin_clusters(discern, synth, events, cards, date_str)
    added = stage_questions(qdoc, discern, draft, thin, gdoc, date_str)
    synth["questions_added"] = sorted(set(added), key=lambda x: int(x[1:]))
    synth["answers_applied"] = applied
    findings = {f["id"]: f for r in gdoc["clusters"] for f in r["findings"]}
    links = {x: {"source": events[x]["source"], "url": events[x]["url"]}
             for e in synth["entries"] for x in e["cites"] if events.get(x, {}).get("url")}
    for x in {x for e in synth["entries"] for x in e["cites"] if x in findings}:
        ev = next((ev for ev in findings[x]["evidence"] if ev.get("url")), None)
        if ev:
            links[x] = {"source": ev["source"], "url": ev["url"]}
    synth["event_links"] = dict(sorted(links.items()))

    touched = update_cards(cards, date_str, discern, draft, events, qdoc)
    all_cards = {**cards, **touched}
    files = {f"memory/initiatives/{cid}.md": redact_text(render_card(card)) for cid, card in touched.items()}
    files["memory/open-questions.json"] = dump_questions(qdoc)
    synths = load_deltas(root, "synth", {date_str: synth})
    discerns = load_deltas(root, "discern")
    files["memory/context.md"] = render_context(date_str, all_cards, qdoc, synths)
    files["worklog/log.md"] = render_log(crit, all_cards, qdoc, discerns, synths)
    files["worklog/brag.md"] = render_brag(crit, all_cards, qdoc, discerns, synths)
    synth_rel = synth_path(root, date_str).relative_to(root).as_posix()
    files[synth_rel] = json.dumps(synth, indent=2, ensure_ascii=False) + "\n"
    notes = review_notes_path(root, date_str).exists()
    cluster_answers = any(k.startswith("c-") for k in answers)
    asked = int(notes or cluster_answers)
    body = render_review(crit, all_cards, qdoc, discerns, synths, date_str, events, files, root, thin=thin,
                         gdoc=gdoc, ask=asked < gaps_config(root)["daily_max_user_asks"])
    needed = any(not (root / rel).exists() or (root / rel).read_text(encoding="utf-8") != files[rel]
                 for rel in ("worklog/log.md", "worklog/brag.md"))
    log = root / "worklog" / "log.md"
    if log.exists() and entry_blocks(log.read_text(encoding="utf-8"), date_str):
        trigger = "rerun"
    elif notes or cluster_answers:
        trigger = "+".join(t for t, on in (("answer", cluster_answers), ("revise", notes)) if on)
    else:
        trigger = "impact-fill" if gdoc["clusters"] else "initial"
    rel, rnd = allocate_review(root, "synthesize", date_str, body, trigger=trigger, input_hash=bundle["input_hash"])
    synth["review_path"] = rel
    files[synth_rel] = json.dumps(synth, indent=2, ensure_ascii=False) + "\n"
    write_patch(root, "synthesize", date_str, files, review_path=rel, review_round=rnd, review_needed=needed)
    return synth, needed


def stage_questions(qdoc: dict[str, Any], discern: dict[str, Any], draft: dict[str, Any], thin: list[dict[str, Any]],
                    gdoc: dict[str, Any], date_str: str) -> list[str]:
    """Add the day's questions: Step 2 gaps, the draft's questions, and one for each thin cluster nothing else asks
    about. A question from a researched cluster carries what that research searched. Returns the ids."""
    attempts = {r["cluster_id"]: r["attempts"] for r in gdoc["clusters"]}
    thin_by_id = {t["cluster_id"]: t for t in thin}
    drafted = {q["initiative"] for q in draft.get("open_questions", [])}
    by_id = {q["id"]: q for q in qdoc["questions"]}
    added: list[str] = []

    def add(initiative: str, cluster_id: str | None, **kw: Any) -> None:
        qid = add_question(qdoc, initiative=initiative, date_str=date_str, **kw)
        q = by_id.setdefault(qid, qdoc["questions"][-1])
        for a in attempts.get(cluster_id, []):
            if a not in q.setdefault("attempts", []):
                q["attempts"].append(a)
        added.append(qid)

    kept = [c for c in discern["clusters"] if c["decision"] == "keep"]
    for c in kept:
        for g in c.get("gaps", []):
            add(initiative_id(c["initiative"]), c["id"], qtype=g["type"], ask=g["ask"], who_to_ask=g.get("who_to_ask"),
                follow_up_on=g.get("follow_up_on"))
    for q in draft.get("open_questions", []):
        add(q["initiative"], None, qtype=q["type"], ask=q["ask"], who_to_ask=q.get("who_to_ask"),
            follow_up_on=q.get("follow_up_on"))
    for c in kept:
        t = thin_by_id.get(c["id"])
        if t and not c.get("gaps") and t["initiative"] not in drafted:
            add(t["initiative"], c["id"], qtype="outcome" if "result" in t["missing"] else "other", ask=t["ask"])
    return added
