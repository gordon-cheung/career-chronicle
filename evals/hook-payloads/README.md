# Hook payload fixtures

Redacted samples of Cursor hook stdin JSON and matching trace files. Used by pipeline evals and skill evals that
replay `state/logs/runs.jsonl` (see `docs/harness.md`).

To capture a fixture after a real sync:

1. Copy one file from `state/raw/trace/_spike/` (spike mode) or `state/raw/trace/<conversation_id>/` after redacting.
2. Place it here as `<event>-sample.json`.
3. Never commit live Slack message bodies or customer data.

Skill evals can assert ordering from a paired `runs.jsonl` excerpt: `prompt_submitted` → `mcp_call` × 8 → `ingest_done`
→ `state_committed`.