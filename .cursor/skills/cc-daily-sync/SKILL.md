---
name: cc-daily-sync
description: Run the daily sync for one day (default today) - ingestion, discernment and synthesis - then show the day for approval and commit the worklog and memory. Use when the user runs /cc-daily-sync or asks to collect or log their daily work.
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
| 3 | `cc-step-synthesize` | `python -m scripts verify --date DATE --step 3` passes |

## Procedure

1. If `state/pending/review.md` exists, set `DATE` to the date in its title, do steps 4 and 5, then continue.
2. Run `.venv/bin/python -m scripts last-run`. If it is older than yesterday, set `DATE` to the oldest missing day
   and finish it (through step 5) before the next.
3. Run step 0 once per session, then steps 1 to 3 for `DATE`. Stop on a failure or a missing artifact. Report which.
4. **Review.** If `synthesize` printed `review: none`, or `state/pending/review.md` is absent, go to step 5. Otherwise
   show `state/pending/review.md` in full (in a catch-up, say "day k of n") and wait. Act only on the user's verdict:
   - Approve: go to step 5.
   - Revise: append the user's words verbatim to `inbox/review/DATE.md`, rerun steps 2 and 3, then repeat step 4.
   - Reject: run `.venv/bin/python -m scripts discard-pending` and stop. The next sync stages `DATE` again.
5. Apply the patches and checkpoint:

   ```bash
   .venv/bin/python -m scripts commit-state
   git add state/sync_state.json state/deltas inbox worklog memory && git commit -m "daily sync DATE"
   ```

6. Reply with: per-source health from step 1 (the day is incomplete if any source was not `ok`), the accounting line
   from step 2, the entry headlines and new open questions from step 3, and the path `worklog/log.md`.
   Mention `/cc-resolve-gaps` when open questions exist.
