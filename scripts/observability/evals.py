"""Deterministic evals for Steps 2 and 3: python -m scripts eval

Each evals/cases/<date>.json runs in a throwaway copy of the repo layout (criteria + golden events). Canned drafts
stand in for the model, so this tests the scripts: clustering, noise rules, every guard, rendering, commit,
re-run idempotency and applying answers. It never touches the real state/, worklog/ or memory/.
"""

from __future__ import annotations

import copy
import json
import shutil
import tempfile
from pathlib import Path
from typing import Any, Callable

from scripts.criteria.load import load_criteria
from scripts.gaps.resolve import apply_gaps, gaps_dir, select_gaps, stage_gap
from scripts.memory.patch import apply_memory_patch
from scripts.memory.store import add_question, dump_questions
from scripts.observability.verify import verify_step
from scripts.step2.finalize import DraftError, finalize_discern
from scripts.step2.prep import run_discern_prep, step2_dir
from scripts.step3.finalize import finalize_synth
from scripts.step3.prep import run_synth_prep, step3_dir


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


def _resolve_clusters(draft: dict[str, Any], kept_ids: list[str]) -> dict[str, Any]:
    out = copy.deepcopy(draft)
    for e in out.get("entries", []):
        if str(e.get("cluster", "")).startswith("@"):
            e["cluster"] = kept_ids[int(e["cluster"][1:])]
    return out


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


def run_case(repo: Path, case_path: Path) -> list[str]:
    case = json.loads(case_path.read_text(encoding="utf-8"))
    d = case["date"]
    failures: list[str] = []
    print(f"{case_path.name}")
    with tempfile.TemporaryDirectory(prefix="cc-eval-") as tmp:
        root = Path(tmp)
        shutil.copytree(repo / "criteria", root / "criteria")
        events = (repo / "evals" / "golden" / f"{d}.events.jsonl").read_text(encoding="utf-8").splitlines()
        events += [json.dumps(e) for e in case.get("extra_events", [])]
        (root / "state" / "deltas").mkdir(parents=True)
        (root / "state" / "deltas" / f"{d}.events.jsonl").write_text("\n".join(events) + "\n", encoding="utf-8")
        for prior in case.get("prior_days", []):
            for kind in ("discern", "synth"):
                shutil.copy(repo / "evals" / "golden" / f"{prior}.{kind}.json", root / "state" / "deltas")
        crit, errors, _ = load_criteria(root)
        if crit is None:
            return [f"criteria failed to load: {errors}"]

        status, _ = run_discern_prep(root, d, crit)
        bundle = json.loads((step2_dir(root, d) / "bundle.json").read_text(encoding="utf-8"))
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
        good = _resolve_clusters(case["synth_good"], kept_ids)

        def synth_with(draft: dict[str, Any]) -> Callable[[], Any]:
            return lambda: (synth_draft.write_text(json.dumps(draft), encoding="utf-8"), finalize_synth(root, d, crit))

        for bad in case.get("synth_bad", []):
            _expect_reject(f"synth / {bad['name']}", synth_with(_mutate(good, bad)), bad["expect"], failures)
        try:
            synth_with(good)()
        except DraftError as exc:
            return failures + [f"good synth draft rejected: {exc.errors[:5]}"]
        _check("good synth draft accepted", True, failures)
        verify_errors, _ = verify_step(root, d, 3, crit)
        _check("verify --step 3 passes on the pending patch", not verify_errors, failures, f"{verify_errors}")
        written = apply_memory_patch(root) or []
        for rel in ("worklog/log.md", "memory/open-questions.json", "memory/context.md", "worklog/brag.md"):
            _check(f"commit writes {rel}", rel in written, failures)
        worklog = sorted(r for r in written if r.startswith("worklog/"))
        _check("commit writes no day file", worklog == ["worklog/brag.md", "worklog/log.md"], failures, f"got {worklog}")
        outline = [ln for ln in (root / "worklog" / "log.md").read_text(encoding="utf-8").splitlines()
                   if ln.startswith(("#", "**"))]
        _check("log is grouped by initiative, Uncategorized last", outline == case["expect_log_outline"], failures,
               f"got {outline}")
        _check("uncategorized work gets no card", not (root / "memory" / "initiatives" / "uncategorized.md").exists(),
               failures)
        log_entries = _log_entries(root, d)
        card_path = root / "memory" / "initiatives" / "export-reliability.md"
        _check("new initiative card created", card_path.exists(), failures)
        brag = (root / "worklog" / "brag.md").read_text(encoding="utf-8")
        _check("brag doc carries the praise verbatim", "made the export reliable for the whole team" in brag, failures)
        evidence_lines = card_path.read_text(encoding="utf-8").count(f"- {d} [")

        (root / "inbox" / "answers").mkdir(parents=True)
        (root / "inbox" / "answers" / f"{d}.md").write_text(case["answers"], encoding="utf-8")
        status, _ = run_synth_prep(root, d, crit)
        synth_draft.write_text(json.dumps(good), encoding="utf-8")
        synth = finalize_synth(root, d, crit)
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
        _check("answered question is not re-asked", len(qdoc["questions"]) == 1 and synth["answers_applied"] == ["Q1"],
               failures, f"{len(qdoc['questions'])} questions")
        _gap_case(root, d, crit, case["gap"], failures)
    return failures


def _gap_case(root: Path, d: str, crit: Any, gap: dict[str, Any], failures: list[str]) -> None:
    qpath = root / "memory" / "open-questions.json"
    qdoc = json.loads(qpath.read_text(encoding="utf-8"))
    qid = add_question(qdoc, initiative=gap["initiative"], qtype=gap["type"], ask=gap["ask"], date_str=d)
    qpath.write_text(dump_questions(qdoc), encoding="utf-8")
    sel = select_gaps(root, d)
    picked = [(q["id"], q["initiative_name"]) for q in sel["questions"]]
    _check("gap selection picks the open question", picked == [(qid, gap["initiative_name"])], failures, f"got {picked}")
    payload = root / "payload.json"
    payload.write_text(json.dumps(gap["payload"]), encoding="utf-8")
    for i in range(sel["calls_per_question"]):
        stage_gap(root, d, qid, f"call-{i}", payload, None, "getJiraIssue", "{}")
    try:
        stage_gap(root, d, qid, "one-too-many", payload, None, "getJiraIssue", "{}")
        _check("gap call budget is enforced", False, failures)
    except ValueError:
        _check("gap call budget is enforced", True, failures)
    draft_path = gaps_dir(root, d) / "draft.json"
    good = {"results": [{"id": qid, **gap["result"]}]}
    bad = copy.deepcopy(good)
    bad["results"][0]["evidence"][0]["quote"] = gap["fabricated_quote"]
    _expect_reject("gaps / fabricated quote",
                   lambda: (draft_path.write_text(json.dumps(bad)), apply_gaps(root, d, crit)), "not an exact substring",
                   failures)
    draft_path.write_text(json.dumps(good), encoding="utf-8")
    try:
        apply_gaps(root, d, crit)
    except DraftError as exc:
        failures.append(f"good gap draft rejected: {exc.errors[:5]}")
        return
    written = apply_memory_patch(root) or []
    q = next(q for q in json.loads(qpath.read_text(encoding="utf-8"))["questions"] if q["id"] == qid)
    _check("gap research resolves the question with evidence",
           q["status"] == "resolved" and q["evidence"] and q["attempts"][-1]["result"] == "resolved", failures)
    section = (root / "worklog" / "log.md").read_text(encoding="utf-8").partition(f"## {gap['initiative_name']}\n")[2]
    answered = f"- {qid} ({gap['type']}), {d}: {gap['result']['answer']} ({gap['result']['label']})"
    _check("gap answer lands in its log section", "worklog/log.md" in written and answered in section, failures)


def run_evals(repo: Path) -> list[str]:
    failures: list[str] = []
    cases = sorted((repo / "evals" / "cases").glob("*.json"))
    for path in cases:
        failures += run_case(repo, path)
    print(f"\n{len(cases)} case file(s), {len(failures)} failure(s).")
    for f in failures:
        print(f"  - {f}")
    return failures
