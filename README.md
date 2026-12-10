# Career Chronicle

Git-backed work log and brag document agent. You work through slash-command skills; the Python in `scripts/` is the
deterministic helper layer those skills call.

## Setup

```bash
python3 -m venv .venv && .venv/bin/pip install -e .          # installs dependencies only
cp config/sources.yaml.example config/sources.yaml            # then fill in your identities
```

Authenticate the Atlassian, GitHub and Slack MCP servers in Cursor (Settings > Tools & MCP).

## Use (skills)

| Command | What it does |
|---|---|
| `/cc-check-prereqs` | Checks MCP logins and local config/state. Read-only. |
| `/cc-daily-sync` | Pulls your activity via MCP, ingests it, writes `logs/daily/<date>.md`, commits state. |
| `/cc-research-gaps` | Looks for missing impact numbers on finished initiatives. |
| `/cc-weekly-rollup` | Updates `brag-doc.md`. |
| `/cc-1on1` | Generates `views/1on1-<date>.md` for your manager. |

Your optional quick note for a day goes in `inbox/daily/<date>.md` (the skill will ask for it).

## Layout

```
.cursor/skills/   the slash commands (.claude/skills is a symlink)
scripts/          deterministic helpers: normalize, dedupe, group, flag, brief, state, validation
config/           sources.yaml, criteria.md, reference/ (Work Log Guide, Senior Evidence Criteria)
schemas/          JSON Schemas for events, brief, sync state
state/            sync_state.json, deltas/ (events + brief per day), pending/, raw/ (gitignored MCP dumps)
memory/           initiatives/ cards, people-and-context.md
logs/daily/       the work log          brag-doc.md   the brag document          views/   generated views
evals/            manual quality checks, golden events, real MCP samples
```
