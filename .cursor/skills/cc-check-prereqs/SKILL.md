---
name: cc-check-prereqs
description: Read-only readiness check before ingestion. Verifies Atlassian, GitHub and Slack MCP authentication plus local config and state. Use when the user runs /cc-check-prereqs, and always before /cc-daily-sync.
---

# /cc-check-prereqs

Read-only. Never fixes anything on its own. Run from the repository root.

## 1. Local checks (deterministic)

```bash
.venv/bin/python -m scripts check-prereqs
```

Hard failures (exit 1) stop everything: invalid `config/sources.yaml`, invalid `state/sync_state.json`, or a stale
`state/pending/sync_state.patch.json` (a previous run did not finish; ask the user whether to run
`.venv/bin/python -m scripts commit-state` or delete the patch). Warnings (for example a dirty git tree) do not block.

## 2. MCP authentication (cheap read-only probes)

Use `GetDynamicTools` for the namespace if you have not already inspected the schema, then `CallDynamicTool`.

| Source | Namespace | Tool | Pass condition |
|---|---|---|---|
| Atlassian | `plugin-atlassian-atlassian` | `atlassianUserInfo` | returns an `accountId` |
| GitHub | `user-github` | `get_me` | `login` equals `identities.github_login` in `config/sources.yaml` |
| Slack | `plugin-slack-slack` | `slack_read_user_profile` (no arguments) | user id equals `identities.slack_user_id` |

- Slack often answers `ratelimited`. Wait about 30 seconds and retry once. If it still fails, report WARN (not FAIL):
  the run can continue, and `health.slack` will show the gap.
- If a namespace reports `needsAuth`, tell the user to authenticate it in Cursor under Settings > Tools & MCP, then re-run.
- A login mismatch is a FAIL: the queries in `/cc-daily-sync` would search the wrong person.

## 3. Report

Print one table: check, PASS/WARN/FAIL, fix hint. State clearly whether `/cc-daily-sync` may proceed
(no FAIL in either section). Do not write any files.
