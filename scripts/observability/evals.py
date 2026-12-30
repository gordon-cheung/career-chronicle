"""Deterministic evals for Steps 2 and 3: python -m scripts eval

Each evals/cases/<date>.json runs in a throwaway copy of the repo layout (criteria + golden events). Canned drafts
stand in for the model, so this tests the scripts: clustering, noise rules, every guard, rendering, the day review
(reject, revise, approve), impact fill (research budgets, scoped findings, the one ask, open questions that remember
the search), commit, re-run idempotency and applying answers. It never touches the real state/, worklog/ or memory/.
"""

from __future__ import annotations

import copy
import json
import re
import shutil
import tempfile
from functools import reduce
from pathlib import Path
from typing import Any, Callable

import yaml

from scripts.criteria.load import load_criteria
from scripts.gaps.resolve import apply_gaps, gaps_dir, select_gaps, stage_gap
from scripts.ingest.commit_state import discard_pending
from scripts.memory.patch import apply_memory_patch, load_patch, reviews_dir, write_patch
from scripts.memory.render import entry_blocks, load_deltas, render_brag, render_log
from scripts.memory.store import (
    add_question, answers_path, dump_questions, load_cards, load_gap_delta, load_questions, record_reply,
    review_notes_path,
)
from scripts.observability.verify import verify_step
from scripts.step2.finalize import DraftError, finalize_discern
from scripts.step2.prep import run_discern_prep, step2_dir
from scripts.step3.finalize import finalize_synth
from scripts.step3.prep import run_synth_prep, step3_dir

_AT = re.compile(r"@(\d+)")


def _at(x: Any, kept_ids: list[str]) -> Any:
    """Replace '@N' in every string with the id of kept cluster N."""
    if isinstance(x, str):
        return _AT.sub(lambda m: kept_ids[int(m.group(1))], x)
    if isinstance(x, list):
        return [_at(v, kept_ids) for v in x]
    if isinstance(x, dict):
        return {k: _at(v, kept_ids) for k, v in x.items()}
    return x


def _apply(doc: dict[str, Any], mutations: list[dict[str, Any]]) -> dict[str, Any]:
    return reduce(_mutate, mutations, doc)


def _mutate(doc: dict[str, Any], case: dict[str, Any]) -> dict[str, Any]:
    out = copy.deepcopy(doc)
    *parents, last = case["path"].split("/")
    node: Any = out
    for key in parents:
        node = node[int(key)] if isinstance(node, list) else node[key]
    key: Any = int(last) if isinstance(node, list) else last
    if case.get("delete"):
        del node[key]
    else:
        node[key] = case["value"]
    return out


def _expect_refused(name: str, run: Callable[[], Any], failures: list[str]) -> None:
    try:
        run()
    except ValueError:
        _check(name, True, failures)
        return
    _check(name, False, failures, "the call was staged")


def _expect_reject(name: str, run: Callable[[], Any], expect: str, failures: list[str]) -> None:
    try:
        run()
    except DraftError as exc:
        if any(expect in e for e in exc.errors):
            print(f"  ok   rejects: {name}")
            return
        failures.append(f"{name}: rejected, but not for {expect!r}: {exc.errors[:3]}")
        print(f"  FAIL rejects: {name} (wrong reason)")
        return
    failures.append(f"{name}: draft was accepted; expected rejection for {expect!r}")
    print(f"  FAIL rejects: {name} (accepted)")


def _check(name: str, ok: bool, failures: list[str], detail: str = "") -> None:
    print(f"  {'ok  ' if ok else 'FAIL'} {name}")
    if not ok:
        failures.append(f"{name}{': ' + detail if detail else ''}")


def _log_entries(root: Path, d: str) -> int:
    return sum(ln.startswith(f"### {d}: ") for ln in (root / "worklog" / "log.md").read_text(encoding="utf-8").splitlines())


def _reviews(root: Path) -> dict[str, str]:
    d = reviews_dir(root)
    return {p.name: p.read_text(encoding="utf-8") for p in sorted(d.glob("*.md"))} if d.is_dir() else {}


def _unchanged(root: Path, before: dict[str, str]) -> bool:
    """Every review in `before` is still on disk, byte for byte."""
    now = _reviews(root)
    return all(now.get(name) == text for name, text in before.items())


def _pending(root: Path) -> str | None:
    return (load_patch(root) or {}).get("review_path")


def _render_now(root: Path, crit: Any) -> tuple[str, str]:
    """log.md and brag.md as the next writer (another day's synthesize, gap research) renders them from disk."""
    cards, qdoc = load_cards(root), load_questions(root)
    discerns, synths = load_deltas(root, "discern"), load_deltas(root, "synth")
    return render_log(crit, cards, qdoc, discerns, synths), render_brag(crit, cards, qdoc, discerns, synths)


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def _bundle(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def run_case(repo: Path, case_path: Path, keep: Path | None = None) -> list[str]:
    case = json.loads(case_path.read_text(encoding="utf-8"))
    print(f"{case_path.name}")
    with tempfile.TemporaryDirectory(prefix="cc-eval-") as tmp:
        try:
            return _run_case(repo, Path(tmp), case)
        finally:
            if keep is not None:
                dest = keep / case_path.stem
                shutil.rmtree(dest, ignore_errors=True)
                shutil.copytree(tmp, dest)


def _run_case(repo: Path, root: Path, case: dict[str, Any]) -> list[str]:
    d = case["date"]
    failures: list[str] = []
    shutil.copytree(repo / "criteria", root / "criteria")
    events = (repo / "evals" / "golden" / f"{d}.events.jsonl").read_text(encoding="utf-8").splitlines()
    events += [json.dumps(e) for e in case.get("extra_events", [])]
    (root / "state" / "deltas").mkdir(parents=True)
    (root / "state" / "deltas" / f"{d}.events.jsonl").write_text("\n".join(events) + "\n", encoding="utf-8")
    for prior in case.get("prior_days", []):
        for kind in ("discern", "synth"):
            shutil.copy(repo / "evals" / "golden" / f"{prior}.{kind}.json", root / "state" / "deltas")
    if "gaps_config" in case:
        (root / "config").mkdir()
        (root / "config" / "sources.yaml").write_text(yaml.safe_dump({"gaps": case["gaps_config"]}), encoding="utf-8")
    crit, errors, _ = load_criteria(root)
    if crit is None:
        return [f"criteria failed to load: {errors}"]

    status, _ = run_discern_prep(root, d, crit)
    bundle = _bundle(step2_dir(root, d) / "bundle.json")
    got = [c["events"] for c in bundle["candidate_clusters"]]
    _check("candidate clusters", got == case["expect_clusters"], failures, f"got {got}")
    rd = [x["event_id"] for x in bundle["rule_discards"]]
    _check("noise rule discards", sorted(rd) == sorted(case["expect_rule_discards"]), failures, f"got {rd}")

    draft_path = step2_dir(root, d) / "draft.json"

    def discern_with(draft: dict[str, Any]) -> Callable[[], Any]:
        return lambda: (draft_path.write_text(json.dumps(draft), encoding="utf-8"), finalize_discern(root, d, crit))

    for bad in case.get("discern_bad", []):
        _expect_reject(f"discern / {bad['name']}", discern_with(_mutate(case["discern_good"], bad)), bad["expect"], failures)
    try:
        doc = discern_with(case["discern_good"])()[1]
    except DraftError as exc:
        return failures + [f"good discern draft rejected: {exc.errors[:5]}"]
    _check("good discern draft accepted", True, failures)
    status, _ = run_discern_prep(root, d, crit)
    _check("discern re-run with same inputs is reused", status == "reuse", failures, f"status {status}")
    kept_ids = [c["id"] for c in doc["clusters"] if c["decision"] == "keep"]

    run_synth_prep(root, d, crit)
    synth_draft = step3_dir(root, d) / "draft.json"
    good = _at(case["synth_good"], kept_ids)

    def synth_with(draft: dict[str, Any]) -> Callable[[], tuple[dict[str, Any], bool]]:
        def run() -> tuple[dict[str, Any], bool]:
            synth_draft.write_text(json.dumps(draft), encoding="utf-8")
            return finalize_synth(root, d, crit)
        return run

    for bad in case.get("synth_bad", []):
        _expect_reject(f"synth / {bad['name']}", synth_with(_mutate(good, bad)), bad["expect"], failures)
    write_patch(root, "resolve-gaps", d, {"memory/context.md": "staged by gap research\n"},
                review_path=f"state/reviews/{d}-gaps-r01.md", review_round=1, review_needed=True)
    _expect_reject("synth / another memory patch is pending", synth_with(good), "already pending", failures)
    discard_pending(root)
    _expect_reject("impact fill / needs a staged day", lambda: select_gaps(root, d, "pending"), "needs the staged day",
                   failures)
    try:
        synth_doc, _ = synth_with(good)()
    except DraftError as exc:
        return failures + [f"good synth draft rejected: {exc.errors[:5]}"]
    _check("good synth draft accepted", True, failures)

    synth_rel = f"state/deltas/{d}.synth.json"
    praise = [f["words"] for c in case["discern_good"]["clusters"] for f in c.get("feedback", [])]
    patch = load_patch(root) or {}
    staged = [f["path"] for f in patch.get("files", [])]
    _check("synth delta is staged in the patch, not written", synth_rel in staged and not (root / synth_rel).exists(),
           failures, f"staged {staged}")
    r1 = f"state/reviews/{d}-r01.md"
    _check("synthesize persists round 1 and the patch points at it",
           (root / r1).exists() and patch.get("review_path") == r1 and patch.get("review_round") == 1
           and synth_doc.get("review_path") == r1, failures, f"patch {patch.get('review_path')}")
    first_review = _text(root / r1)
    _check("a review's title names its day and round", first_review.startswith(
        f"# Review: {d} (r01)\n\n_Staged by synthesize | Trigger: initial | Input hash: "), failures)
    expect = _at(case["expect_first_review"], kept_ids)
    asked = first_review.partition("## Needs your input")[2].partition("\n## ")[0]
    _check("the first round asks about every thin cluster", all(f"(`{c}`)" in asked for c in expect["thin"]), failures)
    _check("a thin cluster nothing else asks about gets its own question", expect["auto_question"] in first_review,
           failures)
    before = _reviews(root)
    synth_with(good)()
    _check("an identical retry reuses its round", _reviews(root) == before and _pending(root) == r1, failures,
           f"reviews {sorted(_reviews(root))}")
    removed = discard_pending(root)
    _check("reject clears the patch and keeps the review", load_patch(root) is None and _reviews(root) == before,
           failures, f"removed {removed}")
    log, brag = _render_now(root, crit)
    _check("a rejected day does not reach a later render of the log", f"### {d}: " not in log, failures)
    _check("a rejected day's praise does not reach the brag doc", not any(p in brag for p in praise), failures)

    run_synth_prep(root, d, crit)
    synth_with(good)()
    r2 = f"state/reviews/{d}-r02.md"
    _check("staging the day again writes the next round and leaves the earlier one untouched",
           _pending(root) == r2 and _unchanged(root, before), failures, f"pending {_pending(root)}")
    status, _ = run_synth_prep(root, d, crit)
    _check("synth re-run with same inputs reuses the pending day", status == "reuse", failures, f"status {status}")

    try:
        good = _impact_fill(root, d, crit, case, doc, kept_ids, good, discern_with, synth_with, failures)
        _, needed = synth_with(good)()
    except DraftError as exc:
        return failures + [f"impact fill draft rejected: {exc.errors[:5]}"]
    _check("a revised day replaces its own pending patch and needs review", needed, failures)

    verify_errors, _ = verify_step(root, d, 3, crit)
    _check("verify --step 3 passes on the pending patch", not verify_errors, failures, f"{verify_errors}")
    approved = _pending(root)
    review = (root / approved).read_text(encoding="utf-8")
    staged = [f["path"] for f in (load_patch(root) or {}).get("files", [])]
    _check("review lists every file the patch writes", all(p in review for p in staged), failures)
    outline = [ln for ln in review.splitlines() if ln.startswith("#") or (ln.startswith("**") and ln.endswith("**"))]
    _check("review shows the day by initiative, then what was not logged", outline[1:] == case["expect_review_outline"],
           failures, f"got {outline}")
    before = _reviews(root)
    written = apply_memory_patch(root) or []
    for rel in ("worklog/log.md", "memory/open-questions.json", "memory/context.md", "worklog/brag.md"):
        _check(f"commit writes {rel}", rel in written, failures)
    approved_doc = json.loads((root / synth_rel).read_text(encoding="utf-8")) if (root / synth_rel).exists() else {}
    _check("approval writes the synth delta naming the approved review, and keeps every review",
           synth_rel in written and approved_doc.get("review_path") == approved and load_patch(root) is None
           and _reviews(root) == before, failures, f"review_path {approved_doc.get('review_path')}")
    searched = [q["attempts"] for q in load_questions(root)["questions"] if q.get("attempts")]
    expect_attempts = [[{"date": d, "searched": sorted(case["impact_fill"]["first"]["payloads"]), "result": "not_found"}]]
    _check("what stays thin is an open question that remembers what was searched", searched == expect_attempts,
           failures, f"got {searched}")
    blocks = entry_blocks(review, d)
    log = (root / "worklog" / "log.md").read_text(encoding="utf-8")
    _check("review shows each entry exactly as it lands in the log",
           len(blocks) == len(good["entries"]) and all(b in log for b in blocks), failures, f"{len(blocks)} blocks")
    worklog = sorted(r for r in written if r.startswith("worklog/"))
    _check("commit writes no day file", worklog == ["worklog/brag.md", "worklog/log.md"], failures, f"got {worklog}")
    outline = [ln for ln in log.splitlines() if ln.startswith(("#", "**"))]
    _check("log is grouped by initiative, Uncategorized last", outline == case["expect_log_outline"], failures,
           f"got {outline}")
    _check("uncategorized work gets no card", not (root / "memory" / "initiatives" / "uncategorized.md").exists(),
           failures)
    log_entries = _log_entries(root, d)
    card_path = root / "memory" / "initiatives" / "export-reliability.md"
    _check("new initiative card created", card_path.exists(), failures)
    brag = (root / "worklog" / "brag.md").read_text(encoding="utf-8")
    _check("brag doc carries the praise verbatim", bool(praise) and all(p in brag for p in praise), failures)
    evidence_lines = card_path.read_text(encoding="utf-8").count(f"- {d} [")

    run_synth_prep(root, d, crit)
    _, needed = synth_with(good)()
    _check("re-running an approved day unchanged needs no review", not needed, failures)
    n = len(good["entries"])
    rerun = (root / _pending(root)).read_text(encoding="utf-8")
    _check("a rerun of an approved day writes a new round that warns it replaces the day's entries",
           _unchanged(root, before) and f"replaces the {n} entries for this day" in rerun
           and "| Trigger: rerun |" in rerun, failures, f"pending {_pending(root)}")
    answers = answers_path(root, d)
    answers.write_text(_text(answers) + case["answers"], encoding="utf-8")
    run_synth_prep(root, d, crit)
    synth, needed = synth_with(good)()
    _check("an answer makes the re-run day need review", needed, failures)
    apply_memory_patch(root)
    again = card_path.read_text(encoding="utf-8").count(f"- {d} [")
    _check("re-running a day does not duplicate card lines", again == evidence_lines, failures,
           f"{evidence_lines} then {again}")
    _check("re-running a day does not duplicate log entries", _log_entries(root, d) == log_entries, failures,
           f"{log_entries} then {_log_entries(root, d)}")
    log = (root / "worklog" / "log.md").read_text(encoding="utf-8")
    _check("answer appears in the log", case["expect_log_answer"] in log, failures)
    qdoc = json.loads((root / "memory" / "open-questions.json").read_text(encoding="utf-8"))
    q1 = next((q for q in qdoc["questions"] if q["id"] == "Q1"), {})
    _check("answer resolves Q1 with its label", q1.get("status") == "resolved" and q1.get("label") == "ACTUAL",
           failures, json.dumps(q1))
    card = card_path.read_text(encoding="utf-8")
    _check("answered metric lands in the card's Impact", "3.8s p95 in production" in card, failures)
    asks = [q["ask"] for q in qdoc["questions"]]
    _check("answered question is not re-asked", asks.count(q1.get("ask")) == 1 and synth["answers_applied"] == ["Q1"],
           failures, f"asks {asks}")
    _gap_case(root, d, crit, case["gap"], failures)
    return failures


def _impact_fill(root: Path, d: str, crit: Any, case: dict[str, Any], doc: dict[str, Any], kept_ids: list[str],
                 good: dict[str, Any], discern_with: Callable[[dict[str, Any]], Callable[[], Any]],
                 synth_with: Callable[[dict[str, Any]], Callable[[], Any]], failures: list[str]) -> dict[str, Any]:
    """The staged day has two thin clusters. Research them one selection at a time within budget, restage, take one
    reply, and return the draft that fills what the answer can; the rest stays thin for open questions."""
    fill = _at(case["impact_fill"], kept_ids)
    first, second = fill["first"], fill["second"]
    pdir = gaps_dir(root, d, "pending")
    payload = root / "payload.json"

    picked = [i["id"] for i in select_gaps(root, d, "pending")["items"]]
    _check("impact fill researches a named initiative's thin cluster first, within daily_max_clusters",
           picked == [first["cluster"]], failures, f"got {picked}")
    for name, body in first["payloads"].items():
        payload.write_text(json.dumps(body), encoding="utf-8")
        stage_gap(root, d, first["cluster"], name, payload, None, "tool", "{}", "pending")
    _expect_refused("impact fill keeps to daily_calls_per_cluster",
                    lambda: stage_gap(root, d, first["cluster"], "one-too-many", payload, None, "tool", "{}", "pending"),
                    failures)
    before = _reviews(root)
    draft = pdir / "draft.json"
    draft.write_text(json.dumps({"results": [{"id": first["cluster"], "status": "not_found"}]}), encoding="utf-8")
    out = apply_gaps(root, d, crit, "pending")
    review = _text(root / _pending(root))
    _check("a search that finds nothing restages the day at once, as a new round saying what was searched",
           out["re_synth"] is False and out["review_path"] == _pending(root) and _unchanged(root, before)
           and len(_reviews(root)) == len(before) + 1 and "| Trigger: impact-fill |" in review
           and first["searched"] in review and first["annotation"] in review, failures, f"{out}")
    status, _ = run_discern_prep(root, d, crit)
    _check("a search that finds nothing does not force a new judgment", status == "reuse", failures, f"status {status}")

    picked = [i["id"] for i in select_gaps(root, d, "pending")["items"]]
    _check("impact fill never researches a cluster twice in a day", picked == [second["cluster"]], failures,
           f"got {picked}")
    payload.write_text(json.dumps(second["payload"]), encoding="utf-8")
    stage_gap(root, d, second["cluster"], "pr-details", payload, None, "pull_request_read", "{}", "pending")
    _expect_refused("impact fill keeps to daily_max_mcp_calls across clusters",
                    lambda: stage_gap(root, d, second["cluster"], "jira-parent", payload, None, "tool", "{}", "pending"),
                    failures)
    _expect_reject("gaps / committed research waits while a day is staged", lambda: apply_gaps(root, d, crit),
                   "already pending", failures)
    found = {"results": [{"id": second["cluster"], **second["result"]}]}
    for bad in fill["pending_bad"]:
        _expect_reject(f"impact fill / {bad['name']}",
                       lambda bad=bad: (draft.write_text(json.dumps(_mutate(found, bad))), apply_gaps(root, d, crit, "pending")),
                       bad["expect"], failures)
    draft.write_text(json.dumps(found), encoding="utf-8")
    out = apply_gaps(root, d, crit, "pending")
    gdoc = load_gap_delta(root, d) or {"clusters": []}
    finding = f"gap:{second['cluster']}:1"
    _check("a finding is recorded against its cluster and asks for Steps 2 and 3 again",
           out["re_synth"] is True and [r["cluster_id"] for r in gdoc["clusters"]] == sorted([first["cluster"], second["cluster"]])
           and [f["id"] for r in gdoc["clusters"] for f in r["findings"]] == [finding], failures, f"{out}")
    _check("impact fill and gap research stage their calls apart",
           (pdir / second["cluster"] / "pr-details.json").exists() and not gaps_dir(root, d, "committed").exists(), failures)

    status, _ = run_discern_prep(root, d, crit)
    b2 = _bundle(step2_dir(root, d) / "bundle.json")
    _check("a finding forces a new Step 2 judgment that sees it and the earlier clusters",
           status == "bundle" and [f["id"] for f in b2.get("gap_findings", [])] == [finding]
           and b2.get("previous") == doc["clusters"], failures, f"status {status}")
    for bad in fill["discern_bad"]:
        _expect_reject(f"discern / {bad['name']}", discern_with(_mutate(case["discern_good"], bad)), bad["expect"], failures)
    doc2 = discern_with(case["discern_good"])()[1]
    status, _ = run_synth_prep(root, d, crit)
    b3 = _bundle(step3_dir(root, d) / "bundle.json")
    _check("a finding forces a new Step 3 draft that sees it and the earlier entries and cards",
           status == "bundle" and [f["id"] for f in b3.get("gap_findings", [])] == [finding]
           and b3.get("previous") == {"entries": good["entries"], "cards": good["cards"]}, failures, f"status {status}")
    filled = _apply(good, fill["synth_filled"])
    for bad in fill["synth_bad"]:
        _expect_reject(f"synth / {bad['name']}", synth_with(_mutate(filled, bad)), bad["expect"], failures)
    synth_doc, _ = synth_with(filled)()
    review = _text(root / _pending(root))
    asked = review.partition("## Needs your input")[2].partition("\n## ")[0]
    _check("the next round asks only about what research could not fill, saying what it searched",
           f"(`{first['cluster']}`)" in asked and f"(`{second['cluster']}`)" not in asked and first["searched"] in asked,
           failures)
    _check("framing notes say where a qualitative result came from", fill["framing_note"] in review, failures)
    link = synth_doc["event_links"].get(finding, {}).get("url")
    _check("a cited finding links its source once, under its entry",
           link == second["result"]["evidence"][0]["url"] and review.count(f"({link})") == 1, failures, f"link {link}")
    verify_errors, _ = verify_step(root, d, 3, crit)
    _check("verify --step 3 passes on a day that cites research", not verify_errors, failures, f"{verify_errors}")

    before = _reviews(root)
    counts = record_reply(root, d, fill["reply"])
    _check("a reply files answers and change requests apart, verbatim, and leaves every review alone",
           counts == (1, 1) and _text(answers_path(root, d)) == fill["expect_answers"]
           and _text(review_notes_path(root, d)) == fill["expect_notes"] and _reviews(root) == before, failures,
           f"{counts}")
    status, _ = run_discern_prep(root, d, crit)
    b2 = _bundle(step2_dir(root, d) / "bundle.json")
    _check("a reply forces a new Step 2 judgment with the change request, the answer and the earlier clusters",
           status == "bundle" and b2.get("review_notes") == fill["expect_notes"] and b2.get("previous") == doc2["clusters"]
           and f"answer:{first['cluster']}" in [a["id"] for a in b2.get("answers", [])], failures, f"status {status}")
    answered = _apply(case["discern_good"], fill["discern_answered"])
    for bad in fill["answered_discern_bad"]:
        _expect_reject(f"discern / {bad['name']}", discern_with(_mutate(answered, bad)), bad["expect"], failures)
    discern_with(answered)()
    status, _ = run_synth_prep(root, d, crit)
    b3 = _bundle(step3_dir(root, d) / "bundle.json")
    _check("a reply forces a new Step 3 draft with the change request and the earlier entries and cards",
           status == "bundle" and b3.get("review_notes") == fill["expect_notes"]
           and b3.get("previous") == {"entries": filled["entries"], "cards": filled["cards"]}, failures, f"status {status}")
    synth_with(filled)()
    review = _text(root / _pending(root))
    _check("once you have replied the review stops asking, and what stays thin waits as a question",
           "## Needs your input" not in review and "| Trigger: answer+revise |" in review
           and first["annotation"] in review, failures)
    return _apply(filled, fill["synth_answered"])


def _gap_case(root: Path, d: str, crit: Any, gap: dict[str, Any], failures: list[str]) -> None:
    qpath = root / "memory" / "open-questions.json"
    qdoc = json.loads(qpath.read_text(encoding="utf-8"))
    qid = add_question(qdoc, initiative=gap["initiative"], qtype=gap["type"], ask=gap["ask"], date_str=d)
    qpath.write_text(dump_questions(qdoc), encoding="utf-8")
    sel = select_gaps(root, d)
    picked = [(q["id"], q["initiative_name"]) for q in sel["items"]]
    _check("gap selection picks the open question, not one impact fill searched today",
           picked == [(qid, gap["initiative_name"])], failures, f"got {picked}")
    payload = root / "payload.json"
    payload.write_text(json.dumps(gap["payload"]), encoding="utf-8")
    for i in range(sel["calls_per_item"]):
        stage_gap(root, d, qid, f"call-{i}", payload, None, "getJiraIssue", "{}")
    _expect_refused("gap call budget is enforced",
                    lambda: stage_gap(root, d, qid, "one-too-many", payload, None, "getJiraIssue", "{}"), failures)
    draft_path = gaps_dir(root, d, "committed") / "draft.json"
    good = {"results": [{"id": qid, **gap["result"]}]}
    bad = copy.deepcopy(good)
    bad["results"][0]["evidence"][0]["quote"] = gap["fabricated_quote"]
    _expect_reject("gaps / fabricated quote",
                   lambda: (draft_path.write_text(json.dumps(bad)), apply_gaps(root, d, crit)), "not an exact substring",
                   failures)
    bad = copy.deepcopy(good)
    bad["results"][0]["answer"] += " in 3 services"
    _expect_reject("gaps / answer number no quote states",
                   lambda: (draft_path.write_text(json.dumps(bad)), apply_gaps(root, d, crit)), "number not found",
                   failures)
    draft_path.write_text(json.dumps(good), encoding="utf-8")
    try:
        apply_gaps(root, d, crit)
    except DraftError as exc:
        failures.append(f"good gap draft rejected: {exc.errors[:5]}")
        return
    rel = f"state/reviews/{d}-gaps-r01.md"
    text = _text(root / rel)
    quote = gap["result"]["evidence"][0]["quote"]
    _check("gap research persists its own review, with each answer's quote, and the patch points at it",
           _pending(root) == rel and gap["result"]["answer"] in text and quote in text, failures, f"pending {_pending(root)}")
    written = apply_memory_patch(root) or []
    q = next(q for q in json.loads(qpath.read_text(encoding="utf-8"))["questions"] if q["id"] == qid)
    _check("gap research resolves the question with evidence",
           q["status"] == "resolved" and q["evidence"] and q["attempts"][-1]["result"] == "resolved", failures)
    section = (root / "worklog" / "log.md").read_text(encoding="utf-8").partition(f"## {gap['initiative_name']}\n")[2]
    answered = f"- {qid} ({gap['type']}), {d}: {gap['result']['answer']} ({gap['result']['label']})"
    _check("gap answer lands in its log section", "worklog/log.md" in written and answered in section, failures)


def run_evals(repo: Path, keep: Path | None = None) -> list[str]:
    failures: list[str] = []
    cases = sorted((repo / "evals" / "cases").glob("*.json"))
    for path in cases:
        failures += run_case(repo, path, keep)
    print(f"\n{len(cases)} case file(s), {len(failures)} failure(s).")
    for f in failures:
        print(f"  - {f}")
    return failures


