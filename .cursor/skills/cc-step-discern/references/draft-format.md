# Step 2 draft format

`state/raw/step2/DATE/draft.json`. Schema: `schemas/discern.schema.json` (the `cluster` definition). Omit `id`; the
script assigns it.

```json
{
  "clusters": [
    {
      "events": ["github:pr:org/repo#101", "jira:PROJ-123"],
      "decision": "keep",
      "label": "Fixed intermittent export failures with retry and backoff",
      "initiative": "export-reliability",
      "initiative_name": "Only when initiative is new:<id>",
      "work_type": ["produce"],
      "impact_kind": "product",
      "radius": "team",
      "role": "sole_owner",
      "competencies": [{ "id": "debugging-application-support", "next_level": false }],
      "inferred": ["radius"],
      "stretch": false,
      "goal_ids": [],
      "evidence": [{ "event_id": "github:pr:org/repo#101", "quote": "exact text from that event", "supports": ["radius"] }],
      "feedback": [
        {
          "from": "Name", "from_role": "PM", "seniority": "stakeholder",
          "words": "exact words from the event", "about": "what it was about",
          "event_id": "slack:C123:1764608000.000100", "kind": "praise"
        }
      ],
      "gaps": [{ "type": "metric", "ask": "What was the p95 in production?", "who_to_ask": "Name" }]
    },
    { "events": ["slack:C9:1764609000.000200"], "decision": "discard", "reason": "routine_no_impact",
      "label": "Scheduling chatter" }
  ]
}
```

## Field values

| Field | Values |
|---|---|
| `decision` | `keep`, `discard` |
| `reason` (discard) | `noise`, `routine_no_impact`, `duplicate`, `not_mine` |
| `initiative` (keep) | an id from `initiatives`; `new:<kebab-id>` with `initiative_name` for work that will continue; `uncategorized` (never `new:uncategorized`, no `initiative_name`) for one-off work |
| `work_type` | any of `produce`, `organize`, `publish` |
| `impact_kind` | `product`, `platform`, `both`, `unclear` |
| `radius` | an id from `criteria.radius_scale`, the widest reach a cited source shows; `unclear` when none shows it |
| `role` | an id from `criteria.roles` |
| `competencies[].id` | an id from `criteria.competencies`; `next_level: true` only when the evidence matches the next level's text |
| `inferred` | any of `impact_kind`, `radius`, `competencies`: classified from evidence rather than stated. Each needs an `evidence` quote whose `supports` lists it |
| `evidence[].event_id` | an event of the cluster, `answer:Q<n>`, this cluster's `answer:c-<hex>`, or a `gap:c-<hex>:<n>` finding whose events overlap the cluster |
| `stretch` | `true` only with evidence quoted from the daily note, a meeting or an answer |
| `goal_ids` | ids from `criteria.goals` |
| `gaps[].type` | `metric`, `outcome`, `role`, `praise`, `mentee_outcome`, `other` |
| `gaps[].follow_up_on` | `YYYY-MM-DD`, when the answer can only be known later (for example after a release) |

Keep a cluster when it shows impact, a decision, help given, feedback received, or progress on an initiative. Discard
pure logistics, bot output and duplicates. When unsure, keep it with `impact_kind: unclear` and a gap. Inferring a
customer link for an internal refactor, or wider reach from a repo name, is guessing: leave it `unclear`.
