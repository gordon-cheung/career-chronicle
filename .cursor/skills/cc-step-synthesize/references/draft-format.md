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
      "how": "Traced the failures to timeouts and added retry with backoff.",
      "how_gap": null,
      "quotes": [{ "event_id": "github:pr:org/repo#101", "quote": "Export p95 dropped from 9s to 4s in staging." }],
      "cites": ["github:pr:org/repo#101", "jira:PROJ-123"]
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
- `how`: the competency in action, in one or two sentences, grounded in the events.
- Card bullets are dated by the script; do not add dates. Each bullet must be supported by `cites`.
- `open_questions[].type`: `metric`, `outcome`, `role`, `praise`, `mentee_outcome`, `other`.
