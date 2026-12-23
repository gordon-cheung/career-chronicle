# Career Chronicle

Git-backed daily work log for engineering career evidence. Specification: [`docs/process.md`](docs/process.md).
A daily sync collects the day's activity (Step 1), keeps what matters under your criteria and groups it into initiatives
(Step 2), writes the worklog and long-lived memory (Step 3), and researches entries whose impact is still unclear
(Step 3b).

## Setup

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cp config/sources.yaml.example config/sources.yaml   # then set your identities
```

Authenticate the Atlassian, GitHub and Slack MCP servers in Cursor (Settings > Tools & MCP). Review
`criteria/criteria.md` (levels, radius labels, noise rules, goals) and edit it to fit you.

## Commands

| Command | Effect |
|---|---|
| `/cc-check-prereqs` | Checks MCP authentication, local config, criteria and state. Read-only. |
| `/cc-daily-sync` | Runs Steps 1 to 3b for a day and shows you the day's review. On approval, adds its entries to `worklog/log.md`, updates `memory/`, commits. |
| `/cc-resolve-gaps` | Searches Jira, Confluence, GitHub and Slack for answers to open questions; you approve before commit. |
| `python -m scripts eval` | Deterministic checks of Steps 2 and 3, impact fill and gap research. |
| `python -m scripts trace --last` | Session report from hook + script log (`state/logs/runs.jsonl`). |

An optional note about the day goes in `inbox/daily/<date>.md`; the skill asks for it. Answer open questions in
`inbox/answers/<date>.md` as `Q12: answer` (start with `ACTUAL:` for a measured number); the next sync applies them.

Before anything reaches `worklog/log.md`, the sync shows the day's review, `state/reviews/<date>-r<NN>.md`: the
entries exactly as they will land, the card notes and questions they add, how any framing was inferred, and what was
left out. When an entry's result, How, impact kind or reach is still unclear after a bounded search, the review asks
you once under "Needs your input"; answer a cluster on its own line as `c-1a2b3c4d: answer`. Approve, reply, or
reject. A reply is filed verbatim (answers to `inbox/answers/<date>.md`, anything else to `inbox/review/<date>.md`)
and the day is judged and written again as the next round. Reviews are never edited or deleted, so every round you
saw stays on disk. A reject runs `python -m scripts discard-pending`, and the next sync stages the day again. What
stays unclear becomes an open question that remembers what was searched. A day that changes neither the log nor the
brag document commits without asking. When catching up, you review one day at a time, oldest first.

## Layout

```
.cursor/skills/   skills (.claude/skills is a symlink)
scripts/          deterministic helpers: ingest, step2, step3, gaps, memory, criteria, observability
criteria/         criteria.md: what counts and how work is framed (yours to edit)
config/           sources.yaml
schemas/          JSON schemas for every artifact
state/            sync_state.json; deltas/ (per-day artifacts); pending/ (patches); reviews/ (every staged review);
                  raw/ (git-ignored working files)
worklog/          log.md (rolling log, one section per initiative, Uncategorized last); brag.md
memory/           initiatives/ cards, open-questions.json, context.md
inbox/            daily/ notes, meetings/ notes, answers/, review/ notes
evals/            fixtures, eval cases and the Step 1 checklist
docs/             process.md (specification), harness.md (architecture reference)
```
