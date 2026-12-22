# Gap research queries

Variables: `CLOUD` = `identities.atlassian_cloud_id`, `SLACKID` = `identities.slack_user_id`, `LOGIN` =
`identities.github_login` (all in `config/sources.yaml`). `KEY` = a `jira:` alias of the initiative (without the
prefix), `REPO` = a `repo:` alias, `TERMS` = two or three distinctive words from the initiative name or the question.

Every call MUST set `write_to_file: true`. Prefer the narrowest query first. Name staged results after the query
(`jira-epic`, `confluence-terms`, ...); a second try of the same query gets a suffix (`confluence-terms-2`).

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
| `jira-issue` | `plugin-atlassian-atlassian` | `getJiraIssue` | `cloudId: CLOUD`, `issueIdOrKey: KEY` |
| `jira-children` | `plugin-atlassian-atlassian` | `searchJiraIssuesUsingJql` | `cloudId: CLOUD`, `jql: parent = KEY OR "Epic Link" = KEY ORDER BY updated DESC`, `maxResults: 30`, `fields: [summary,status,assignee,resolution,updated]` |
| `confluence-terms` | `plugin-atlassian-atlassian` | `searchConfluence` | `cloudId: CLOUD`, `cql: type = page AND text ~ "TERMS" ORDER BY lastmodified DESC`, `limit: 10` |
| `github-prs` | `user-github` | `search_pull_requests` | `query: "repo:REPO TERMS"`, `perPage: 20` |
| `slack-terms` | `plugin-slack-slack` | `slack_search_public_and_private` | `keywords: ["TERMS"]`, `filters: ""`, `limit: 20`, `sort: timestamp`, `response_format: detailed`, `include_context: false` |
| `slack-thanks` | `plugin-slack-slack` | `slack_search_public_and_private` | `keywords: ["<@SLACKID>", "thanks"]`, other arguments as `slack-terms` |

Constraints:
- Read-only tools only. Never comment, transition, post or edit.
- A Confluence page found by search may need `getConfluenceContent` to see the number; that counts as a call.
- Slack MAY answer `ratelimited`: wait 30 seconds, retry once, then stage an error.
- A metric about the team's or company's results is `TEAM-CONTEXT` unless the user's own work produced it.
