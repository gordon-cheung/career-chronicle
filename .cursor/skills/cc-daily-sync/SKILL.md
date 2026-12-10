---
name: cc-daily-sync
description: Run the daily sync for one day (default today). Currently runs Step 1, ingestion, only. Use when the user runs /cc-daily-sync or asks to collect their daily work.
---

# /cc-daily-sync

Orchestrator. Holds no step logic. Spec: `docs/process.md`. Rules: `AGENTS.md`. Run from the repository root.

`DATE` = the day requested, default today (`YYYY-MM-DD`).

## Steps

| # | Skill | Artifact that MUST exist before continuing |
|---|---|---|
| 0 | `/cc-check-prereqs` | no FAIL |
| 1 | `cc-step-ingest` | `state/deltas/DATE.events.jsonl` and `state/deltas/DATE.read.json` |
| 2 | not implemented | |
| 3 | not implemented | |

Steps 2 and 3 do not exist. Do not perform them, and do not approximate them.

## Procedure

1. Run `.venv/bin/python -m scripts last-run`. If it is older than yesterday, run this procedure once per missing day,
   oldest first.
2. Run step 0 once, then step 1 for `DATE`. Stop on any failure.
3. Check the artifact in the table exists. If not, stop and report which file is missing.
4. Apply the cursor and checkpoint:

   ```bash
   .venv/bin/python -m scripts commit-state
   git add state/sync_state.json state/deltas inbox && git commit -m "ingest DATE"
   ```

   Run `commit-state` only after step 3 passes. If anything failed earlier, leave `state/pending/` untouched.
5. Reply with the step 1 report. State that the day is incomplete if any source was not `ok`.
