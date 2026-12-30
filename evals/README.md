# Evals

## Steps 2 and 3, impact fill, gap research: `python -m scripts eval [--keep DIR]`

Each `cases/<date>.json` runs against `golden/<date>.events.jsonl` (plus the case's `extra_events`) in a throwaway
directory, with the case's `gaps_config` as its `config/sources.yaml`. Canned drafts stand in for the model; bad cases
mutate a draft at a path and name the error they must produce, and lists of mutations turn one draft into the next.
`--keep DIR` copies each sandbox to `DIR/<case>/`, reviews included. Covered: candidate clusters, noise rules, every
Step 2, Step 3, impact fill and gap guard, rendering, commit, re-run idempotency, answers, research budgets, and the
day review:

- the synth delta is staged in the memory patch, not written, until approval, and approval writes it naming the
  approved review;
- each staging writes `state/reviews/<date>-r<NN>.md` and leaves earlier rounds byte for byte; an identical retry
  reuses its round; reject and approval keep every review;
- the approved review lists every staged file, has the `expect_review_outline` headings, and shows each entry exactly
  as it lands in `worklog/log.md`;
- after `discard-pending`, a later render of `log.md` has no entry for the day and `brag.md` has none of its praise;
- impact fill: the first round asks about every thin cluster; selection order, `daily_max_clusters`,
  `daily_calls_per_cluster` and `daily_max_mcp_calls`; a fruitless search restages at once and keeps the Step 2
  decision; a finding forces new Step 2 and Step 3 bundles carrying it and `previous`; findings and `c-<hex>` answers
  are citable only by their cluster; `record-reply` splits answers from change requests; the ask stops after one
  reply; the leftover question carries its attempts, and gap research skips it;
- re-running an approved day unchanged needs no review and shows the replace banner; an answer makes it need review;
- `synthesize` refuses while a gap research patch is pending, gap research refuses while a day is staged, and
  `synthesize` replaces its own patch for the same day.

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
