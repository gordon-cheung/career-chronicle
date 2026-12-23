---
name: cc-resolve-gaps
description: Researches open questions in memory/open-questions.json (missing metrics, outcomes, roles, praise) through Jira, Confluence, GitHub and Slack MCP, and stages verified answers as a memory patch. Use when the user runs /cc-resolve-gaps or asks to find evidence for open questions or gaps.
---

# /cc-resolve-gaps

Spec: `docs/process.md`, section "Gap research". Rules: `AGENTS.md`. Run from the repository root.
`DATE` = today (`YYYY-MM-DD`). Read-only against every MCP server.

## Contract

| | |
|---|---|
| Inputs | `memory/open-questions.json`, initiative cards, MCP servers |
| Outputs | `state/raw/gaps/DATE/committed/` (research); `state/pending/memory.patch.json` and its review `state/reviews/DATE-gaps-rNN.md` (script) |
| Budget | `gaps` in `config/sources.yaml`: at most 5 questions, 4 MCP calls per question (the script enforces it) |
| Stop when | A memory patch is already pending, or the research step stops |

## Procedure

1. **Check.** Run `.venv/bin/python -m scripts pending-review`. If it prints anything but `none`, stop: tell the user
   to finish that review first (`/cc-daily-sync` for `created_by=synthesize`).
2. **Research.** Follow `.cursor/skills/cc-step-research/SKILL.md` with `SCOPE=committed`. It selects questions not
   searched in the last `retry_after_days`, stages each MCP call, and runs `resolve-gaps`.
3. **Review.** Show the file printed after `Review:` in full and wait. Never edit it. Act only on the user's verdict:
   - Approve: run `.venv/bin/python -m scripts commit-state`, then
     `git add memory worklog state/reviews && git commit -m "resolve gaps DATE"`.
   - Reject: run `.venv/bin/python -m scripts discard-pending`. The review stays on disk; nothing is applied.

## Failure rules

- Never edit `memory/` or `worklog/` directly. Never mark a question resolved without a quote.
