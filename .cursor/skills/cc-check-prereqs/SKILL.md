---
name: cc-check-prereqs
description: Read-only readiness check before ingestion. Verifies Atlassian, GitHub and Slack MCP authentication plus local config and state. Use when the user runs /cc-check-prereqs; /cc-daily-sync runs it first.
---

# /cc-check-prereqs

Read-only. Fixes nothing. Writes no files. Run from the repository root.

## 1. Local checks

```bash
.venv/bin/python -m scripts check-prereqs
```

Exit 1 is a hard failure and stops everything: invalid `config/sources.yaml`, invalid `state/sync_state.json`, an
invalid `criteria/criteria.md`, or a stale patch in `state/pending/` (`sync_state.patch.json` or
`memory.patch.json`). For a stale patch, ask the user whether to run
`.venv/bin/python -m scripts commit-state` or delete the patch. Warnings (dirty git tree, last read manifest with a
source not ok) do not block.

## 2. MCP authentication

Inspect each tool schema with `GetDynamicTools`, then call it with `CallDynamicTool`.

| Source | Namespace | Tool | Pass condition |
|---|---|---|---|
| Atlassian | `plugin-atlassian-atlassian` | `atlassianUserInfo` | returns an `accountId` |
| GitHub | `user-github` | `get_me` | `login` equals `identities.github_login` |
| Slack | `plugin-slack-slack` | `slack_read_user_profile` with `response_format: detailed` | `User ID` equals `identities.slack_user_id` |

- Slack `ratelimited`: wait 30 seconds, retry once, then report WARN. The run MAY continue; the read manifest records the gap.
- Namespace status `needsAuth`: tell the user to authenticate it in Settings > Tools & MCP, then re-run.
- A login mismatch is a FAIL, because the queries would search the wrong person.

## 3. Report

One table: check, PASS/WARN/FAIL, fix hint. State whether `/cc-daily-sync` MAY proceed (no FAIL in either section).
