"""Command dispatcher. Skills run:  .venv/bin/python -m scripts <command> [options]"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

from scripts.check_prereqs import print_report, run_checks
from scripts.commit_state import apply_pending
from scripts.daily_sync import run_daily_sync
from scripts.ingest.sync_state import load_sync_state
from scripts.paths import repo_root, state_dir
from scripts.research_gaps import run_research
from scripts.stage_mcp import stage
from scripts.weekly_rollup import generate_1on1_view, update_brag_doc


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m scripts", description="Career Chronicle helpers (run via skills)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("check-prereqs", help="Read-only local checks before ingestion")

    st = sub.add_parser("stage-mcp", help="Save a raw MCP result (or error) for the importer")
    st.add_argument("--date", required=True)
    st.add_argument("--name", required=True)
    st.add_argument("--from", dest="src", type=Path)
    st.add_argument("--error")

    ds = sub.add_parser("daily-sync", help="Normalize staged MCP results, write events and brief, draft the work log")
    ds.add_argument("--date", default=datetime.now().date().isoformat())
    ds.add_argument("--skip-prereqs", action="store_true")

    sub.add_parser("commit-state", help="Apply the pending cursor patch (after the work log is written)")
    sub.add_parser("last-run", help="Print last successful run timestamp (or 'none')")
    sub.add_parser("research-gaps", help="Collect local leads for finished initiatives")
    sub.add_parser("weekly-rollup", help="Refresh brag-doc.md")
    v1 = sub.add_parser("one-on-one", help="Create the 1:1 view skeleton")
    v1.add_argument("--date")

    args = parser.parse_args()
    root = repo_root()

    if args.cmd == "check-prereqs":
        sys.exit(print_report(run_checks(root)))
    elif args.cmd == "stage-mcp":
        print(f"Staged {stage(root, args.date, args.name, args.src, args.error)}")
    elif args.cmd == "daily-sync":
        path, brief = run_daily_sync(root, args.date, skip_prereqs=args.skip_prereqs)
        print(f"Wrote {path}; {len(brief['groups'])} groups; health={brief['health']}")
    elif args.cmd == "commit-state":
        sys.exit(apply_pending(root))
    elif args.cmd == "last-run":
        print(load_sync_state(state_dir(root) / "sync_state.json").get("last_success_run") or "none")
    elif args.cmd == "research-gaps":
        for line in run_research(root) or ["No initiatives need research."]:
            print(line)
    elif args.cmd == "weekly-rollup":
        print(f"Updated {update_brag_doc(root)}")
    elif args.cmd == "one-on-one":
        print(f"Wrote {generate_1on1_view(root, args.date)}")


if __name__ == "__main__":
    main()
