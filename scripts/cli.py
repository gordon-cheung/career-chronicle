"""Command dispatcher. Skills run:  .venv/bin/python -m scripts <command> [options]"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

from scripts.prereqs.check_prereqs import print_report, run_checks
from scripts.ingest.commit_state import apply_pending, discard_pending
from scripts.ingest.pipeline import run_ingest
from scripts.ingest.sync_state import load_sync_state
from scripts.common.paths import repo_root, state_dir
from scripts.observability.runlog import RunLog, ingest_summary_pointer, query_staged_pointer
from scripts.ingest.stage_mcp import stage
from scripts.observability.spike_run import run_spike
from scripts.observability.trace_report import last_session_id, report_session, spike_report
from scripts.observability.trace_store import prune_trace
from scripts.observability.verify import verify_step
from scripts.criteria.load import Criteria, load_criteria
from scripts.gaps.resolve import SCOPES, apply_gaps, select_gaps, stage_gap
from scripts.gaps.thin import staged_thin
from scripts.memory.patch import load_patch
from scripts.memory.store import record_reply
from scripts.step2.finalize import DraftError, finalize_discern
from scripts.step2.prep import run_discern_prep
from scripts.step3.finalize import finalize_synth
from scripts.step3.prep import run_synth_prep


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m scripts", description="Career Chronicle helpers (run via skills)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("check-prereqs", help="Read-only local checks before ingestion")

    st = sub.add_parser("stage-mcp", help="Stage one raw MCP result (or error) with its tool and arguments")
    st.add_argument("--date", required=True)
    st.add_argument("--name", required=True)
    st.add_argument("--from", dest="src", type=Path)
    st.add_argument("--error")
    st.add_argument("--tool")
    st.add_argument("--args", help="JSON object of the arguments passed to the tool")
    st.add_argument("--gap", help="Stage for gap research on this item (Q<n>, or c-<hex> with --scope pending)")
    st.add_argument("--scope", choices=SCOPES, default="committed")

    ing = sub.add_parser("ingest", help="Step 1: write events.jsonl, read.json and the pending cursor patch")
    ing.add_argument("--date", default=datetime.now().date().isoformat())
    ing.add_argument("--dry-run", action="store_true")
    ing.add_argument("--skip-prereqs", action="store_true")

    sub.add_parser("criteria-check", help="Validate criteria/criteria.md")

    for name, helptext in (
        ("discern-prep", "Step 2: build the bundle to judge (or reuse / finish when nothing needs judgment)"),
        ("discern", "Step 2: validate the draft and write <date>.discern.json"),
        ("synth-prep", "Step 3: build the bundle to write up (or reuse)"),
        ("synthesize", "Step 3: validate the draft, render, and stage the memory patch"),
        ("gaps-select", "Gap research: choose open questions (committed) or the staged day's thin clusters (pending)"),
        ("resolve-gaps", "Gap research: validate findings; stage a memory patch (committed) or gaps.json (pending)"),
    ):
        p = sub.add_parser(name, help=helptext)
        p.add_argument("--date", default=datetime.now().date().isoformat())
        if name.endswith("-prep"):
            p.add_argument("--redo", action="store_true", help="Ignore a matching earlier result and judge again")
        if name.endswith("-gaps") or name == "gaps-select":
            p.add_argument("--scope", choices=SCOPES, default="committed")

    rr = sub.add_parser("record-reply", help="File a review reply from stdin: Q<n>:/c-<hex>: answers, the rest direction")
    rr.add_argument("--date", required=True)

    vf = sub.add_parser("verify", help="Re-check a finished step's output")
    vf.add_argument("--date", default=datetime.now().date().isoformat())
    vf.add_argument("--step", type=int, choices=(2, 3), required=True)

    ev = sub.add_parser("eval", help="Run the deterministic Step 2/3 eval cases in evals/cases/")
    ev.add_argument("--keep", type=Path, help="Copy each case's sandbox here (reviews included) for inspection")

    sub.add_parser("commit-state", help="Apply the pending memory patch, then the cursor patch")
    sub.add_parser("discard-pending", help="Reject the staged run: delete the pending patches (reviews stay)")
    sub.add_parser("pending-review", help="Print the pending memory patch's review path, or 'none'")
    sub.add_parser("last-run", help="Print the last committed run timestamp, or 'none'")

    tr = sub.add_parser("trace", help="Print session trace from runs.jsonl")
    tr.add_argument("--session", help="conversation_id")
    tr.add_argument("--last", action="store_true", help="Most recent session in the log")

    sub.add_parser("prune-trace", help="Delete trace payloads older than retention_days")
    sub.add_parser("spike-report", help="Summarize CC_HARNESS_SPIKE hook dumps")
    sub.add_parser("spike-run", help="Simulate spike hook payloads into state/raw/trace/_spike/")
    return parser


STEP_COMMANDS = ("criteria-check", "discern-prep", "discern", "synth-prep", "synthesize",
                 "gaps-select", "resolve-gaps", "verify", "eval")


def _criteria_or_exit(root: Path, log: RunLog) -> Criteria | None:
    crit, errors, warnings = load_criteria(root)
    for w in warnings:
        print(f"[WARN] criteria: {w}")
    if errors:
        for e in errors:
            print(f"[FAIL] criteria: {e}", file=sys.stderr)
        log.write("validation_failed", stage="criteria", error_count=len(errors), errors=_log_safe(errors))
        return None
    return crit


def _log_safe(errors: list[str]) -> list[str]:
    """The run log holds metadata only: drop quoted text and URLs from error messages."""
    return [re.sub(r"https?://\S+|'[^']*'|\"[^\"]*\"", "…", e)[:200] for e in errors[:20]]


def _review_pointer(root: Path) -> dict[str, object]:
    patch = load_patch(root)
    return {"review_path": patch["review_path"], "review_round": patch["review_round"]} if patch else {}


def _draft_failed(log: RunLog, stage: str, exc: DraftError) -> int:
    print(f"Draft rejected ({len(exc.errors)} problem(s)). Fix the draft and re-run:", file=sys.stderr)
    for e in exc.errors[:40]:
        print(f"  - {e}", file=sys.stderr)
    log.write("validation_failed", stage=stage, error_count=len(exc.errors), errors=_log_safe(exc.errors))
    return 2


def dispatch_step(args: argparse.Namespace, root: Path, log: RunLog) -> int:
    if args.cmd == "eval":
        from scripts.observability.evals import run_evals

        failures = run_evals(root, keep=args.keep)
        log.write("eval_done", failures=len(failures))
        return 1 if failures else 0
    crit = _criteria_or_exit(root, log)
    if crit is None:
        return 1
    if args.cmd == "criteria-check":
        print(f"criteria/criteria.md OK: {len(crit.competencies)} competencies, sha256 {crit.sha256[:12]}")
        return 0
    try:
        if args.cmd == "discern-prep":
            status, info = run_discern_prep(root, args.date, crit, redo=args.redo)
            log.write("discern_prep_done", status=status, **info)
            print(f"{status.upper()} {json.dumps(info)}")
            return 0
        if args.cmd == "discern":
            doc = finalize_discern(root, args.date, crit)
            kept = [c for c in doc["clusters"] if c["decision"] == "keep"]
            log.write("discern_done", clusters=len(doc["clusters"]), kept_clusters=len(kept),
                      accounting=doc["accounting"], input_hash=doc["input_hash"])
            print(f"Wrote state/deltas/{args.date}.discern.json: {len(kept)} kept of {len(doc['clusters'])} clusters, "
                  f"accounting {doc['accounting']}")
            return 0
        if args.cmd == "synth-prep":
            status, info = run_synth_prep(root, args.date, crit, redo=args.redo)
            log.write("synth_prep_done", status=status, **info)
            print(f"{status.upper()} {json.dumps(info)}")
            return 0
        if args.cmd == "synthesize":
            doc, needed = finalize_synth(root, args.date, crit)
            log.write("synth_done", entries=len(doc["entries"]), cards=len(doc["cards"]),
                      questions_added=doc["questions_added"], answers_applied=doc["answers_applied"],
                      review_needed=needed, review_path=doc["review_path"])
            print(f"Staged state/pending/memory.patch.json (with state/deltas/{args.date}.synth.json): "
                  f"{len(doc['entries'])} entries, {len(doc['questions_added'])} question(s) added, "
                  f"{len(doc['answers_applied'])} answer(s) applied")
            print(f"Questions added: {', '.join(doc['questions_added']) or 'none'}. "
                  f"Answers applied: {', '.join(doc['answers_applied']) or 'none'}.")
            thin = [t["cluster_id"] for t in staged_thin(root, args.date)]
            print(f"Thin clusters: {len(thin)}" + (f" ({', '.join(thin)})" if thin else ""))
            print(f"Review: {doc['review_path']}")
            print(f"review: {'needed' if needed else 'none'}")
            return 0
        if args.cmd == "gaps-select":
            sel = select_gaps(root, args.date, args.scope)
            log.write("gaps_selected", scope=args.scope, items=[i["id"] for i in sel["items"]])
            print(f"{len(sel['items'])} {'thin cluster' if args.scope == 'pending' else 'question'}(s) selected: "
                  f"state/raw/gaps/{args.date}/{args.scope}/selection.json")
            return 0
        if args.cmd == "resolve-gaps":
            summary = apply_gaps(root, args.date, crit, args.scope)
            log.write("gaps_done", scope=args.scope, **summary)
            if args.scope == "pending":
                print(f"Wrote state/deltas/{args.date}.gaps.json: {json.dumps(summary)}")
                print(f"re_synth: {str(summary['re_synth']).lower()}")
                if "review_path" in summary:
                    print(f"Review: {summary['review_path']}")
                return 0
            print(f"Staged memory patch: {json.dumps(summary)}")
            print(f"Review: {summary['review_path']}")
            return 0
        if args.cmd == "verify":
            errors, warnings = verify_step(root, args.date, args.step, crit)
            for w in warnings:
                print(f"[WARN] {w}")
            for e in errors:
                print(f"[FAIL] {e}")
            log.write("verify_done", step=args.step, errors=errors, warnings=warnings)
            print("Verify OK." if not errors else f"Verify failed: {len(errors)} problem(s).")
            return 1 if errors else 0
    except DraftError as exc:
        return _draft_failed(log, args.cmd, exc)
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        log.write("validation_failed", stage=args.cmd, errors=[str(exc)])
        return 1
    raise ValueError(f"Unknown command {args.cmd!r}")


def dispatch(args: argparse.Namespace, root: Path, log: RunLog) -> int:
    if args.cmd == "check-prereqs":
        report = run_checks(root)
        code = print_report(report)
        log.write(
            "prereqs_result",
            hard_fail=report.hard_fail,
            checks={r.name: r.severity for r in report.results},
        )
        return code
    if args.cmd == "stage-mcp":
        if args.gap:
            path = stage_gap(root, args.date, args.gap, args.name, args.src, args.error, args.tool, args.args,
                             args.scope)
        else:
            path = stage(root, args.date, args.name, args.src, args.error, args.tool, args.args)
        log.write("query_staged", **query_staged_pointer(args.name, args.tool, path))
        print(f"Staged {path}")
        return 0
    if args.cmd == "ingest":
        kept, read = run_ingest(root, args.date, dry_run=args.dry_run, skip_prereqs=args.skip_prereqs)
        manifest_rel = str((state_dir(root) / "deltas" / f"{args.date}.read.json").relative_to(root))
        log.write(
            "ingest_done",
            **ingest_summary_pointer(read, args.dry_run, manifest_rel),
            events_kept=len(kept),
        )
        print(f"{'Dry run: ' if args.dry_run else ''}{len(kept)} events kept for {args.date}")
        for src, v in read["sources"].items():
            print(f"  {src}: health={v['health']} parsed={v['parsed']} kept={v['kept']} dropped={v['dropped']}")
        return 0
    if args.cmd in STEP_COMMANDS:
        return dispatch_step(args, root, log)
    if args.cmd == "commit-state":
        review = _review_pointer(root)
        code = apply_pending(root)
        log.write("state_committed" if code == 0 else "state_not_committed", **review)
        return code
    if args.cmd == "discard-pending":
        review = _review_pointer(root)
        removed = discard_pending(root)
        log.write("state_discarded", files=removed, **review)
        print(f"Discarded: {', '.join(removed)}" if removed else "Nothing pending.")
        if review:
            print(f"Kept {review['review_path']}")
        return 0
    if args.cmd == "record-reply":
        patch = load_patch(root)
        if not patch or (patch["created_by"], patch["date"]) != ("synthesize", args.date):
            print(f"No staged day {args.date} to reply to.", file=sys.stderr)
            return 1
        n_answers, n_notes = record_reply(root, args.date, sys.stdin.read())
        log.write("reply_recorded", answers=n_answers, notes=n_notes, **_review_pointer(root))
        print(f"Recorded {n_answers} answer(s) in inbox/answers/{args.date}.md and {n_notes} change request(s) in "
              f"inbox/review/{args.date}.md")
        return 0
    if args.cmd == "pending-review":
        patch = load_patch(root)
        print("none" if patch is None else
              f"PENDING created_by={patch['created_by']} date={patch['date']} round={patch['review_round']} "
              f"review_needed={str(patch['review_needed']).lower()} path={patch['review_path']}")
        return 0
    if args.cmd == "last-run":
        print(load_sync_state(state_dir(root) / "sync_state.json").get("last_success_run") or "none")
        return 0
    if args.cmd == "trace":
        sid = args.session or (last_session_id(root) if args.last else None)
        if not sid:
            print("No session id. Use --session or --last.", file=sys.stderr)
            return 1
        print(report_session(root, sid), end="")
        return 0
    if args.cmd == "prune-trace":
        n = prune_trace(root)
        print(f"Pruned {n} trace file(s).")
        return 0
    if args.cmd == "spike-report":
        print(spike_report(root), end="")
        return 0
    if args.cmd == "spike-run":
        live_path = root / "state" / "_spike_live_mcp.json"
        mcp_json = live_path.read_text(encoding="utf-8").strip() if live_path.exists() else None
        info = run_spike(root, mcp_result_json=mcp_json)
        print(f"Spike dumps: {info['event_count']} files in _spike/")
        return 0
    raise ValueError(f"Unknown command {args.cmd!r}")


def main() -> None:
    args = build_parser().parse_args()
    root = repo_root()
    log = RunLog(root, args.cmd, getattr(args, "date", None))
    log.start()
    try:
        code = dispatch(args, root, log)
    except BaseException as exc:
        log.end(exc.code if isinstance(exc, SystemExit) and isinstance(exc.code, int) else 1, exc)
        raise
    log.end(code)
    sys.exit(code)


if __name__ == "__main__":
    main()