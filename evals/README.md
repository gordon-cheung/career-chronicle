# Evals

## Steps 2 and 3, gap research: `python -m scripts eval`

Each `cases/<date>.json` runs against `golden/<date>.events.jsonl` (plus the case's `extra_events`) in a throwaway
directory. Canned drafts stand in for the model; bad cases mutate the good draft at a path and name the error they must
produce. Covered: candidate clusters, noise rules, every Step 2, Step 3 and gap guard, rendering, commit, re-run
idempotency, answers, gap budget, and the day review:

- the synth delta is staged in the memory patch, not written, until approval, and approval writes it;
- `state/pending/review.md` is written, lists every staged file, has the `expect_review_outline` headings, and shows
  each entry exactly as it lands in `worklog/log.md`;
- after `discard-pending`, a later render of `log.md` has no entry for the day and `brag.md` has none of its praise;
- `review_notes` in the case force new Step 2 and Step 3 bundles that carry the notes and the earlier result as
  `previous`;
- re-running an approved day unchanged needs no review and shows the replace banner; an answer makes it need review;
- `synthesize` refuses while a gap research patch is pending, and replaces its own patch for the same day.

Add a case for every bug found in a real run. Never put unredacted data in a case.

## Step 1: manual checks

## Fixtures
- `golden/2026-12-01.events.jsonl`: synthetic events conforming to `schemas/event.schema.json`. All values are fictional.
- `mcp-samples/`: real MCP responses captured from `state/raw/mcp/<date>/`, redacted. See its README.
- `hook-payloads/`: redacted Cursor hook stdin samples for trace and skill evals.

## Checklist for a day's output
Run `/cc-daily-sync` for a real day, then check `state/deltas/<date>.events.jsonl` and `<date>.read.json`:

1. `read.json` validates (the command fails otherwise) and lists all 9 queries with `tool` and `arguments` set.
2. Every query `status` is `ok`, or the reason is understood. No `truncated` query is accepted as a complete day.
3. Every event dated on the logged day in the raw files appears in `events.jsonl`, or in `dropped[]` with a reason.
4. No event in `events.jsonl` is dated after the end of the logged day.
5. `sources.*.kept` equals the number of events of that source in `events.jsonl`.
6. Re-running `ingest` for the same date, before `commit-state`, produces the same events.
7. No secret, token or customer data appears in any event `text`.
8. `local_inputs[]` lists the note with its `sha256` when `inbox/daily/<date>.md` exists.
9. `sources.cursor` and `sources.claude` report health (`ok` when the configured root exists, `absent` when missing).
   Session events may have large `text` (full redacted chat). `local_inputs[]` may include `kind: agent_chat` paths.
