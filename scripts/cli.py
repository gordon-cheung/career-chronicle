"""Command dispatcher. Skills run:  .venv/bin/python -m scripts <command> [options]"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

from scripts.check_prereqs import print_report, run_checks
from scripts.commit_state import apply_pending
from scripts.ingest.pipeline import run_ingest
from scripts.ingest.sync_state import load_sync_state
from scripts.paths import repo_root, state_dir
from scripts.stage_mcp import stage


def main() -> None:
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

    args = parser.parse_args()
    root = repo_root()

    if args.cmd == "check-prereqs":
        sys.exit(print_report(run_checks(root)))
    elif args.cmd == "stage-mcp":
        print(f"Staged {stage(root, args.date, args.name, args.src, args.error, args.tool, args.args)}")
    elif args.cmd == "ingest":
        kept, read = run_ingest(root, args.date, dry_run=args.dry_run, skip_prereqs=args.skip_prereqs)
        print(f"{'Dry run: ' if args.dry_run else ''}{len(kept)} events kept for {args.date}")
        for src, v in read["sources"].items():
            print(f"  {src}: health={v['health']} parsed={v['parsed']} kept={v['kept']} dropped={v['dropped']}")
    elif args.cmd == "commit-state":
        sys.exit(apply_pending(root))
    elif args.cmd == "last-run":
        print(load_sync_state(state_dir(root) / "sync_state.json").get("last_success_run") or "none")


if __name__ == "__main__":
    main()
