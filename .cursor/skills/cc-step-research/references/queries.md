# Research queries

Variables: `CLOUD` = `identities.atlassian_cloud_id`, `SLACKID` = `identities.slack_user_id`, `LOGIN` =
`identities.github_login` (all in `config/sources.yaml`). `KEY` = a `jira:` ref or alias (without the prefix), `REPO` =
a `repo:` alias, `TERMS` = two or three distinctive words from the initiative name, the cluster label or the question.
From a cluster's `refs`: `gh:pr:OWNER/NAME:N` gives `OWNER`, `NAME`, `N`; `slack:thread:CHANNEL:TS` gives `CHANNEL`, `TS`.

Every call MUST set `write_to_file: true`. Prefer the narrowest query first. Name staged results after the query
(`pr-details`, `confluence-terms`, ...); a second try of the same query gets a suffix (`confluence-terms-2`).

Thin clusters (`--scope pending`), by missing field:

| Missing | Try, in order |
|---|---|
| `result` | `pr-details`, `jira-issue` or `jira-parent`, `slack-thread`, `confluence-terms` |
| `how` | `pr-details`, `slack-thread`, `confluence-terms` |
| `impact_kind`, `radius` | `jira-parent`, `confluence-terms`, `slack-thread` |

Open questions (`--scope committed`), by question type:

| Question type | Try, in order |
|---|---|
| `metric` | `jira-issue` on the keys, `confluence-terms` (release notes, PRD success metrics, post-release reports), `slack-terms` |
| `outcome` | `jira-issue` (status, resolution, linked incidents), `jira-children`, `confluence-terms`, `slack-terms` |
| `role` | `jira-children` (assignees), `github-prs` (authors and reviewers), `confluence-terms` (page contributors) |
| `praise` | `slack-thanks`; most praise must come from asking a person |
| `mentee_outcome` | `github-prs` by the mentee if named; otherwise ask the person |
| `other` | the query that best matches the question |

| name | namespace | tool | arguments |
|---|---|---|---|
| `pr-details` | `user-github` | `pull_request_read` | `method: get` (then `get_comments` as `pr-comments` if needed), `owner: OWNER`, `repo: NAME`, `pullNumber: N` |
| `jira-issue` | `plugin-atlassian-atlassian` | `getJiraIssue` | `cloudId: CLOUD`, `issueIdOrKey: KEY` |
| `jira-parent` | `plugin-atlassian-atlassian` | `getJiraIssue` | `cloudId: CLOUD`, `issueIdOrKey:` the parent or epic key named in `jira-issue`, or KEY's parent when known |
| `jira-children` | `plugin-atlassian-atlassian` | `searchJiraIssuesUsingJql` | `cloudId: CLOUD`, `jql: parent = KEY OR "Epic Link" = KEY ORDER BY updated DESC`, `maxResults: 30`, `fields: [summary,status,assignee,resolution,updated]` |
| `slack-thread` | `plugin-slack-slack` | `slack_read_thread` | `channel_id: CHANNEL`, `message_ts: TS`, `limit: 50` |
| `confluence-terms` | `plugin-atlassian-atlassian` | `searchConfluence` | `cloudId: CLOUD`, `cql: type = page AND text ~ "TERMS" ORDER BY lastmodified DESC`, `limit: 10` |
| `github-prs` | `user-github` | `search_pull_requests` | `query: "repo:REPO TERMS"`, `perPage: 20` |
| `slack-terms` | `plugin-slack-slack` | `slack_search_public_and_private` | `keywords: ["TERMS"]`, `filters: ""`, `limit: 20`, `sort: timestamp`, `response_format: detailed`, `include_context: false` |
| `slack-thanks` | `plugin-slack-slack` | `slack_search_public_and_private` | `keywords: ["<@SLACKID>", "thanks"]`, other arguments as `slack-terms` |

Constraints:
- Read-only tools only. Never comment, transition, post or edit.
- One hop from what the item names: a ref, its parent, its thread. Do not wander to unrelated work.
- A Confluence page found by search may need `getConfluenceContent` to see the number; that counts as a call.
- Slack MAY answer `ratelimited`: wait 30 seconds, retry once, then stage an error.
- A metric about the team's or company's results is `TEAM-CONTEXT` unless the user's own work produced it.
