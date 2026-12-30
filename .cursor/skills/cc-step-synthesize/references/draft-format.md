# Step 3 draft format

`state/raw/step3/DATE/draft.json`. Schema: `schemas/synth.schema.json` (`entries`, `cards`, `open_questions`).

`synthesize` regenerates the rolling `worklog/log.md` from every day's deltas: one `##` section per initiative, newest
activity first, with `Uncategorized` last. Each entry is `### <date>: <headline> (<tags>)`, tagged with the cluster's
impact kind, work types, radius and stretch, newest first. The renderer adds the date, tags and evidence links, so the
draft holds one entry per kept cluster with a plain headline. An `uncategorized` cluster gets an entry but no `cards`
item.

```json
{
  "entries": [
    {
      "cluster": "c-1a2b3c4d",
      "headline": "Fixed intermittent export job failures",
      "what_i_did": "Added exponential backoff to the export job (PROJ-123).",
      "why": "Exports failed intermittently for customers.",
      "result": "Export p95 dropped from 9s to 4s in staging.",
      "result_gap": null,
      "result_basis": "measured",
      "how": "Traced the failures to timeouts and added retry with backoff.",
      "how_gap": null,
      "how_basis": "direct",
      "quotes": [{ "event_id": "github:pr:org/repo#101", "quote": "Export p95 dropped from 9s to 4s in staging." }],
      "cites": ["github:pr:org/repo#101", "jira:PROJ-123"]
    },
    {
      "cluster": "c-9e4f12a0",
      "headline": "Reviewed the auth middleware refactor",
      "what_i_did": "Reviewed PROJ-140 and requested changes on token expiry handling.",
      "result": "Token expiry was changed as requested before the refactor merged.",
      "result_basis": "qualitative",
      "how": "Focused the review on token expiry handling.",
      "quotes": [{ "event_id": "gap:c-9e4f12a0:1", "quote": "Token expiry now refreshes on every request, as requested in review.",
                   "supports": ["result"] }],
      "cites": ["github:pr:org/repo#98", "gap:c-9e4f12a0:1"]
    }
  ],
  "cards": [
    {
      "initiative": "export-reliability",
      "what_it_is": "Only when the card has no 'What it is' yet.",
      "impact": ["Export p95 dropped from 9s to 4s in staging (PROJ-123)."],
      "my_part": ["Wrote the retry with exponential backoff."],
      "cites": ["github:pr:org/repo#101"]
    }
  ],
  "open_questions": [
    { "initiative": "export-reliability", "type": "outcome", "ask": "Did support tickets about exports drop?",
      "who_to_ask": "Support lead", "follow_up_on": "2026-12-20" }
  ]
}
```

## Writing rules (summary; `criteria.sections` governs)

- Headline: what changed, in plain words, at most 160 characters. No hype words.
- `what_i_did`: first person implied, past tense, the action and its object. Name the role honestly.
- `result`: the What. A measured number is stated as measured; a target is "targeted". No number, no estimate.
  Never a code merge read as customer impact, an activity count read as a result, or a card goal read as today's.
- `how`: the competency in action, in one or two sentences, grounded in the events. Name only methods a cited source
  shows; never alternatives weighed or tests run that none mentions.
- `result_basis`: `measured` (a number a source states), `qualitative` (a state change a quote with `supports:
  ["result"]` shows), `projected` (worded as targeted, with a metric or outcome question open), `user_answer` (cites
  an `answer:`), `gap` (`result` is `null`).
- `how_basis`: `direct` (a source states it), `inferred` (deduced from a quote with `supports: ["how"]`),
  `user_answer`, `gap`.
- Card bullets are dated by the script; do not add dates. Each bullet must be supported by `cites`.
- `open_questions[].type`: `metric`, `outcome`, `role`, `praise`, `mentee_outcome`, `other`.
