# Evals

Manual checks, no test runner. They answer: is the output good enough for the brag doc and the 1:1?

## Fixtures
- `golden/2026-12-01.events.jsonl`: synthetic, already-normalized events (one PR + ticket pair, a review,
  a praise message). Everything is made up.
- `mcp-samples/`: real MCP responses, to be captured from a real sync (see its README).

## How to check a day's output (`state/deltas/<date>.brief.json`, `logs/daily/<date>.md`)
Using the golden events, the expected result is:
1. PROJ-123 PR, ticket and the Slack message land in one group; PROJ-140 review is its own group, flagged `review_of_others`.
2. The Slack message gets a `praise` flag with an exact-substring quote.
3. "p95 dropped from 9s to 4s" is a `number_candidate` labelled UNVERIFIED, never stated as fact.
4. The log never contains a metric absent from the sources; gaps read `[needs metric]` / `[follow up]`.
5. Health lists every source as `ok`, `partial`, `missing` or `failed: reason`; none is silently blank.
6. No more than 5 follow-up questions; no names or text from private (Slack) sources beyond the quoted praise.

## Quality bar (from the guides)
Entries follow `config/reference/Work_Log_Guide_for_AI.md` (tags, impact, evidence); claims map to a grade A/B/C/X
per `config/reference/Senior_Evidence_Criteria.md`. Reviewing a week of real logs against these is the real eval.
