---
name: cc-daily-sync
description: Run the daily sync for one day (default today) - ingestion, discernment and synthesis - then commit the worklog and memory. Use when the user runs /cc-daily-sync or asks to collect or log their daily work.
---

# /cc-daily-sync

Orchestrator. Holds no step logic. Spec: `docs/process.md`. Rules: `AGENTS.md`. Run from the repository root.

`DATE` = the day requested, default today (`YYYY-MM-DD`).

## Steps

| # | Skill | Artifact that MUST exist before continuing |
|---|---|---|
| 0 | `/cc-check-prereqs` | no FAIL |
| 1 | `cc-step-ingest` | `state/deltas/DATE.events.jsonl` and `state/deltas/DATE.read.json` |
| 2 | `cc-step-discern` | `state/deltas/DATE.discern.json`, and `python -m scripts verify --date DATE --step 2` passes |
| 3 | `cc-step-synthesize` | `state/pending/memory.patch.json`, and `python -m scripts verify --date DATE --step 3` passes |

## Procedure

1. Run `.venv/bin/python -m scripts last-run`. If it is older than yesterday, run this procedure once per missing day,
   oldest first.
2. Run step 0 once, then steps 1 to 3 for `DATE`, in order. Stop on any failure; report the step and the error.
3. After each step, check its artifact. If one is missing, stop and report which file.
4. Apply the patches and checkpoint (only when all steps passed; otherwise leave `state/pending/` untouched):

   ```bash
   .venv/bin/python -m scripts commit-state
   git add state/sync_state.json state/deltas inbox worklog memory && git commit -m "daily sync DATE"
   ```

5. Reply with: per-source health from step 1 (the day is incomplete if any source was not `ok`), the accounting line
   from step 2, the entry headlines and new open questions from step 3, and the path `worklog/YYYY/DATE.md`.
   Mention `/cc-resolve-gaps` when open questions exist.
