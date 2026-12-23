---
name: cc-daily-sync
description: Run the daily sync for one day (default today) - ingestion, discernment, synthesis and impact fill - then show the day for approval and commit the worklog and memory. Use when the user runs /cc-daily-sync or asks to collect or log their daily work.
---

# /cc-daily-sync

Orchestrator. Holds no step logic. Spec: `docs/process.md`. Rules: `AGENTS.md`. Run from the repository root.
`DATE` = the day requested, default today (`YYYY-MM-DD`). Scripts run as `.venv/bin/python -m scripts <command>`.

| # | Skill | Artifact that MUST exist before continuing |
|---|---|---|
| 0 | `/cc-check-prereqs` | no FAIL |
| 1 | `cc-step-ingest` | `state/deltas/DATE.events.jsonl` and `state/deltas/DATE.read.json` |
| 2 | `cc-step-discern` | `state/deltas/DATE.discern.json`, and `verify --date DATE --step 2` passes |
| 3 | `cc-step-synthesize` | `verify --date DATE --step 3` passes |
| 3b | `cc-step-research` with `SCOPE=pending` | it printed `re_synth: true` or `re_synth: false` |

## Procedure

1. Run `pending-review`. On `PENDING created_by=synthesize`, set `DATE` from its `date=` and resume at step 3b. On
   `created_by=resolve-gaps`, tell the user to finish `/cc-resolve-gaps` first and stop.
2. Run `last-run`. If it is older than yesterday, set `DATE` to the oldest missing day and finish it first.
3. Run step 0 once per session, then steps 1, 2, 3 and 3b for `DATE`. If 3b printed `re_synth: true`, rerun steps 2
   and 3 once. Stop on a failure or a missing artifact. Report which.
4. **Review.** Run `pending-review`. On `review_needed=false`, go to step 5. Otherwise show the file at its `path=` in
   full (in a catch-up, say "day k of n") and wait. Never edit a review. Act only on the user's verdict:
   - Approve: go to step 5.
   - Answers or changes: pass the user's words verbatim on stdin to `record-reply --date DATE` (it files
     `c-<hex>:` and `Q<n>:` lines as answers, the rest as change requests), rerun steps 2 and 3, repeat step 4.
   - Reject: run `discard-pending` and stop. The reviews stay on disk; the next sync stages `DATE` again.
5. Apply the patches and checkpoint:

   ```bash
   .venv/bin/python -m scripts commit-state
   git add state/sync_state.json state/deltas state/reviews inbox worklog memory && git commit -m "daily sync DATE"
   ```

6. Reply with per-source health from step 1 (incomplete if any source was not `ok`), the step 2 accounting line, the
   step 3 headlines and new open questions, and `worklog/log.md`. Mention `/cc-resolve-gaps` when questions are open.
