# Career Chronicle

Git-backed ingestion of daily engineering activity. Specification: [`docs/process.md`](docs/process.md). Only Step 1
(ingestion) is implemented.

## Setup

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cp config/sources.yaml.example config/sources.yaml   # then set your identities
```

Authenticate the Atlassian, GitHub and Slack MCP servers in Cursor (Settings > Tools & MCP).

## Commands

| Command | Effect |
|---|---|
| `/cc-check-prereqs` | Checks MCP authentication and local config and state. Read-only. |
| `/cc-daily-sync` | Runs Step 1 for a day: collects via MCP, writes `state/deltas/<date>.events.jsonl` and `.read.json`, applies the cursor, commits. |
| `python -m scripts trace --last` | Session report from hook + script log (`state/logs/runs.jsonl`). |

An optional note about the day goes in `inbox/daily/<date>.md`; the skill asks for it.

## Layout

```
.cursor/skills/   skills (.claude/skills is a symlink)
scripts/          deterministic helpers: parse, redact, window, dedupe, validate, state
config/           sources.yaml; criteria.md and reference/ (inputs for later steps)
schemas/          event, read manifest, sync state
state/            sync_state.json; deltas/ (events and read manifest per day); pending/; raw/ (git-ignored MCP results)
inbox/            daily/ notes, meetings/ notes
evals/            manual quality checklist and fixtures
docs/             process.md (specification), harness.md (architecture reference)
```

`logs/`, `memory/` and `templates/` hold material from before the scope was reduced to Step 1. Nothing in Step 1 reads or
writes them.
