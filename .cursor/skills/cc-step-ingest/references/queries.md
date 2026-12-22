# Step 1 queries

Variables: `LOGIN` = `identities.github_login`, `CLOUD` = `identities.atlassian_cloud_id`, `SLACKID` =
`identities.slack_user_id` (all in `config/sources.yaml`). `DATE` is the logged day. `PREV` = `DATE` minus 1 day,
`SINCE` = `DATE` minus 2 days, `NEXT` = `DATE` plus 1 day.

Every call MUST set `write_to_file: true`. Every query MUST be bounded above by `NEXT`.

| name | namespace | tool | arguments |
|---|---|---|---|
| `github-author` | `user-github` | `search_pull_requests` | `query: "author:LOGIN updated:SINCE..NEXT"`, `perPage: 50`, `sort: updated`, `order: desc`, `fields: [number,title,state,html_url,user,updated_at,repository_url,comments]` |
| `github-reviewed` | `user-github` | `search_pull_requests` | `query: "reviewed-by:LOGIN -author:LOGIN updated:SINCE..NEXT"`, other arguments as `github-author` |
| `github-commented` | `user-github` | `search_pull_requests` | `query: "commenter:LOGIN -author:LOGIN updated:SINCE..NEXT"`, other arguments as `github-author` |
| `jira-assigned` | `plugin-atlassian-atlassian` | `searchJiraIssuesUsingJql` | `cloudId: CLOUD`, `jql: assignee = currentUser() AND updated >= "SINCE" AND updated < "NEXT" ORDER BY updated DESC`, `maxResults: 50`, `fields: [summary,status,updated,issuetype,parent]` |
| `jira-reported` | `plugin-atlassian-atlassian` | `searchJiraIssuesUsingJql` | as `jira-assigned` with `reporter = currentUser()` |
| `confluence-contrib` | `plugin-atlassian-atlassian` | `searchConfluence` | `cloudId: CLOUD`, `cql: type = page AND contributor = currentUser() AND lastmodified >= "SINCE" AND lastmodified < "NEXT" ORDER BY lastmodified DESC`, `limit: 30`, `expand: version,space` |
| `slack-mine` | `plugin-slack-slack` | `slack_search_public_and_private` | `keywords: []`, `filters: "from:<@SLACKID> after:PREV before:NEXT"`, `natural_language_query: ""`, `limit: 20`, `sort: timestamp`, `response_format: detailed`, `include_context: false` |
| `slack-mentions` | `plugin-slack-slack` | `slack_search_public_and_private` | `keywords: ["<@SLACKID>"]` (no extra quotes), `filters: "after:PREV before:NEXT"`, other arguments as `slack-mine` |
| `slack-with` | `plugin-slack-slack` | `slack_search_public_and_private` | `keywords: []`, `filters: "with:<@SLACKID> after:PREV before:NEXT"`, `channel_types: "im,mpim"`, other arguments as `slack-mine` |

Constraints:
- The Jira site has no `commenter` JQL field. Jira covers assigned and reported tickets only.
- Slack MAY answer `ratelimited`. Wait 30 seconds, retry once, then stage an error.
- A result with more pages MUST still be staged (first page). The importer marks the source `partial`.
- Slack queries use `response_format: detailed`: it carries permalinks, thread ids, the sender and a `[BOT]` marker.
  `slack-with` returns DMs from other people (inbound); bot messages in it are dropped as `bot`.
- `slack-mentions` with the id wrapped in extra quotes returned nothing (2026-12-09). If it returns nothing, report it.
