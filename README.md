# Career Chronicle

Git-backed daily work log for engineering career evidence. Specification: [`docs/process.md`](docs/process.md).
A daily sync collects the day's activity (Step 1), keeps what matters under your criteria and groups it into initiatives
(Step 2), and writes the worklog and long-lived memory (Step 3).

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
| `/cc-daily-sync` | Runs Steps 1 to 3 for a day, adds its entries to `worklog/log.md`, updates `memory/`, commits. |
| `/cc-resolve-gaps` | Searches Jira, Confluence, GitHub and Slack for answers to open questions; you approve before commit. |
| `python -m scripts eval` | Deterministic checks of Steps 2 and 3 and gap research. |
| `python -m scripts trace --last` | Session report from hook + script log (`state/logs/runs.jsonl`). |

An optional note about the day goes in `inbox/daily/<date>.md`; the skill asks for it. Answer open questions in
`inbox/answers/<date>.md` as `Q12: answer` (start with `ACTUAL:` for a measured number); the next sync applies them.

## Layout

```
.cursor/skills/   skills (.claude/skills is a symlink)
scripts/          deterministic helpers: ingest, step2, step3, gaps, memory, criteria, observability
criteria/         criteria.md: what counts and how work is framed (yours to edit)
config/           sources.yaml
schemas/          JSON schemas for every artifact
state/            sync_state.json; deltas/ (per-day artifacts); pending/ (patches); raw/ (git-ignored working files)
worklog/          log.md (rolling log, one section per initiative, Uncategorized last); brag.md
memory/           initiatives/ cards, open-questions.json, context.md
inbox/            daily/ notes, meetings/ notes, answers/
evals/            fixtures, eval cases and the Step 1 checklist
docs/             process.md (specification), harness.md (architecture reference)
```
