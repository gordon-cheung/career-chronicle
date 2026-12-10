"""Command dispatcher. Skills run:  .venv/bin/python -m scripts <command> [options]"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

from scripts.prereqs.check_prereqs import print_report, run_checks
from scripts.ingest.commit_state import apply_pending
from scripts.ingest.pipeline import run_ingest
from scripts.ingest.sync_state import load_sync_state
from scripts.common.paths import repo_root, state_dir
from scripts.observability.runlog import RunLog, ingest_summary_pointer, query_staged_pointer
from scripts.ingest.stage_mcp import stage
from scripts.observability.spike_run import run_spike
from scripts.observability.trace_report import last_session_id, report_session, spike_report
from scripts.observability.trace_store import prune_trace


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

    ing = sub.add_parser("ingest", help="Step 1: write events.jsonl, read.json and the pending cursor patch")
    ing.add_argument("--date", default=datetime.now().date().isoformat())
    ing.add_argument("--dry-run", action="store_true")
    ing.add_argument("--skip-prereqs", action="store_true")

    sub.add_parser("commit-state", help="Apply the pending cursor patch")
    sub.add_parser("last-run", help="Print the last committed run timestamp, or 'none'")

    tr = sub.add_parser("trace", help="Print session trace from runs.jsonl")
    tr.add_argument("--session", help="conversation_id")
    tr.add_argument("--last", action="store_true", help="Most recent session in the log")

    sub.add_parser("prune-trace", help="Delete trace payloads older than retention_days")
    sub.add_parser("spike-report", help="Summarize CC_HARNESS_SPIKE hook dumps")
    sub.add_parser("spike-run", help="Simulate spike hook payloads into state/raw/trace/_spike/")
    return parser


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
    if args.cmd == "commit-state":
        code = apply_pending(root)
        log.write("state_committed" if code == 0 else "state_not_committed")
        return code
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