"""Normalize raw MCP query results into events.

The skill cc-step-ingest calls the Atlassian, GitHub and Slack MCP tools and stages each raw response at
``state/raw/mcp/<date>/<name>.json`` (or ``<name>.error`` when a call failed), with the tool and arguments used in
``<name>.meta.json``. This module parses, normalizes and redacts them, and reports per-query status. No LLM is involved.

Expected query names (all optional; a missing file is reported as ``missing`` in health):

    github-author, github-reviewed, github-commented   -> GitHub search_pull_requests results
    jira-assigned, jira-reported                       -> Atlassian searchJiraIssuesUsingJql results
    confluence-contrib                                 -> Atlassian searchConfluence results
    slack-mine, slack-mentions, slack-with             -> Slack slack_search_public_and_private results
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from scripts.ingest.models import Event, content_version, make_event_id
from scripts.common.redact import is_bot_author, redact_text
from scripts.observability.trace_store import (
    conversation_id_from_env,
    find_trace_match,
    trace_result_as_payload,
    trace_root,
)

TRACE_SOURCES = frozenset({"github", "jira", "confluence"})

QUERIES: dict[str, list[str]] = {
    "github": ["github-author", "github-reviewed", "github-commented"],
    "jira": ["jira-assigned", "jira-reported"],
    "confluence": ["confluence-contrib"],
    "slack": ["slack-mine", "slack-mentions", "slack-with"],
}

ROLE_PRIORITY = ["author", "assignee", "reviewer", "commenter", "mentioned", "attendee", "self_reported"]
MAX_TEXT = 1000

TZ_OFFSETS = {
    "UTC": 0, "GMT": 0,
    "CST": -6, "CDT": -5, "MST": -7, "MDT": -6,
    "EST": -5, "EDT": -4, "PST": -8, "PDT": -7,
}


def raw_dir(root: Path, date_str: str) -> Path:
    return root / "state" / "raw" / "mcp" / date_str


def _better_role(a: str, b: str) -> str:
    return a if ROLE_PRIORITY.index(a) <= ROLE_PRIORITY.index(b) else b


def _merge(events: dict[str, Event], ev: Event) -> None:
    prev = events.get(ev.id)
    if prev is None:
        events[ev.id] = ev
        return
    prev.my_role = _better_role(prev.my_role, ev.my_role)
    if prev.my_role == ev.my_role:
        prev.kind = ev.kind if prev.kind == "discussion" else prev.kind


def _iso(value: str) -> str:
    """Normalize assorted ISO-ish timestamps to ...Z."""
    if not value:
        return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    v = value.strip()
    v = re.sub(r"([+-]\d{2})(\d{2})$", r"\1:\2", v)  # +0000 -> +00:00
    v = v.replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(v)
    except ValueError:
        return value
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


# ---------------------------------------------------------------- GitHub

def parse_github(payload: dict[str, Any], query: str, login: str, drops: list[dict] | None = None) -> list[Event]:
    role_for = {"github-author": "author", "github-reviewed": "reviewer", "github-commented": "commenter"}
    kind_for = {"author": "code_change", "reviewer": "review_given", "commenter": "discussion"}
    out: list[Event] = []
    for item in payload.get("items", []):
        author = (item.get("user") or {}).get("login", "")
        repo = (item.get("repository_url") or "").split("/repos/")[-1] or "unknown"
        number = item.get("number")
        if is_bot_author(author):
            if drops is not None:
                drops.append(
                    {
                        "id": make_event_id("gh", "pr", repo, str(number)),
                        "source": "github",
                        "when": _iso(item.get("updated_at", "")),
                        "reason": "bot",
                    }
                )
            continue
        title = item.get("title", "")
        role = role_for[query]
        if role == "author" and author != login:
            role = "commenter"
        if role == "reviewer" and author == login:
            role = "author"
        out.append(
            Event(
                id=make_event_id("gh", "pr", repo, str(number)),
                source="github",
                kind=kind_for[role],
                version=content_version(f"{title}|{item.get('updated_at')}|{item.get('state')}|{item.get('comments')}"),
                when=_iso(item.get("updated_at", "")),
                my_role=role,
                title=title,
                url=item.get("html_url", ""),
                text=redact_text(title),
                people=[{"name": author, "role": "author"}] if author and author != login else [],
                stats={"comments": item.get("comments", 0), "state": item.get("state")},
            )
        )
    return out


# ------------------------------------------------------------------ Jira

def parse_jira(payload: dict[str, Any], query: str, base_url: str) -> list[Event]:
    role = "assignee" if query == "jira-assigned" else "author"
    data = payload.get("data", payload)
    out: list[Event] = []
    for issue in data.get("issues", []):
        key = issue.get("key", "")
        f = issue.get("fields") or {}
        summary = f.get("summary", "")
        status = (f.get("status") or {}).get("name", "")
        itype = (f.get("issuetype") or {}).get("name", "")
        parent = (f.get("parent") or {}).get("key")
        out.append(
            Event(
                id=make_event_id("jira", key),
                source="jira",
                kind="other",
                version=content_version(f"{summary}|{status}|{f.get('updated')}"),
                when=_iso(f.get("updated", "")),
                my_role=role,
                title=f"{key}: {summary}",
                url=f"{base_url.rstrip('/')}/browse/{key}" if base_url else "",
                text=redact_text(f"{summary} [{status}] ({itype})" + (f" parent {parent}" if parent else "")),
                refs=[f"jira:{key}"] + ([f"jira:{parent}"] if parent else []),
                stats={"status": status, "issuetype": itype},
            )
        )
    return out


# ------------------------------------------------------------ Confluence

def parse_confluence(payload: dict[str, Any], base_url: str) -> list[Event]:
    data = payload.get("data", payload)
    wiki = (data.get("_links") or {}).get("base") or base_url
    out: list[Event] = []
    for r in data.get("results", []):
        c = r.get("content", r)
        pid = str(c.get("id", ""))
        title = c.get("title", r.get("title", ""))
        when = (c.get("version") or {}).get("when") or r.get("lastModified") or ""
        webui = (c.get("_links") or {}).get("webui") or (r.get("url") or "")
        out.append(
            Event(
                id=make_event_id("confluence", pid),
                source="confluence",
                kind="design_doc",
                version=content_version(f"{title}|{when}|{(c.get('version') or {}).get('number')}"),
                when=_iso(when),
                my_role="author",
                title=title,
                url=f"{wiki.rstrip('/')}{webui}" if webui.startswith("/") else webui,
                text=redact_text(title),
            )
        )
    return out


# ----------------------------------------------------------------- Slack
# The Slack MCP returns one markdown blob ("results"), not structured JSON, so this parser is tolerant
# and covered by a fixture test. Each result starts with "N. <where> - <who> (ID: Uxxx): <timestamp>".

_BLOCK_SPLIT = re.compile(r"(?m)^\d+\.\s+(?=\S)")
_HEADER = re.compile(r"^(?P<where>.*) - (?P<who>[^\n]*?) \(ID: (?P<uid>\w+)\): ", re.S)
_TS = re.compile(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) ([A-Z]{2,4})")
_LINK = re.compile(r"https://[\w.-]+\.slack\.com/archives/\S+?(?=[>|\s]|$)")


def _slack_ts(ts: str, tz: str) -> str:
    dt = datetime.strptime(ts, "%Y-%m-%d %H:%M:%S")
    off = TZ_OFFSETS.get(tz, 0)
    return (dt - timedelta(hours=off)).replace(tzinfo=timezone.utc).isoformat().replace("+00:00", "Z")


# The detailed response format ("### Result N of M" blocks with Channel/From/Time/Message_ts/Permalink/Text fields).
_RESULT_SPLIT = re.compile(r"(?m)^### Result \d+ of \d+\s*$")
_FIELD = re.compile(r"(?m)^(Channel|Participants|From|Time|Message_ts|Permalink):[ \t]*(.*)$")
_ID = re.compile(r"\(ID: (\w+)\)")
_PERMALINK = re.compile(r"\((https://[^)\s]+)\)")
_THREAD_TS = re.compile(r"[?&]thread_ts=([\d.]+)")


def _parse_slack_detailed(
    text: str, my_id: str, include_self_dm: bool, drops: list[dict] | None
) -> list[Event]:
    out: list[Event] = []
    for block in _RESULT_SPLIT.split(text)[1:]:
        fields = {k: v.strip() for k, v in _FIELD.findall(block)}
        body_match = re.search(r"(?ms)^Text:[ \t]*\n?(.*?)(?=^---\s*$|\Z)", block)
        body = body_match.group(1) if body_match else ""
        body = "\n".join(re.sub(r"^>\s?", "", line) for line in body.splitlines()).strip()
        channel = fields.get("Channel", "")
        cid = (_ID.search(channel) or _ID.search("(ID: unknown)")).group(1)
        sender = fields.get("From", "")
        sender_id = (_ID.search(sender).group(1) if _ID.search(sender) else "")
        sender_name = re.split(r"\s*[<(]", sender, maxsplit=1)[0].strip()
        msg_ts = fields.get("Message_ts", "")
        ts = _TS.search(fields.get("Time", ""))
        if not (msg_ts and ts and body):
            continue
        when = _slack_ts(ts.group(1), ts.group(2))
        eid = make_event_id("slack", cid, msg_ts)
        participants = _ID.findall(fields.get("Participants", ""))
        is_dm = channel.startswith("DM") or channel.startswith("Group DM")
        if "[BOT]" in sender:
            if drops is not None:
                drops.append({"id": eid, "source": "slack", "when": when, "reason": "bot"})
            continue
        if is_dm and participants and set(participants) == {my_id}:
            if not include_self_dm:
                if drops is not None:
                    drops.append({"id": eid, "source": "slack", "when": when, "reason": "self_dm"})
                continue
        link = _PERMALINK.search(fields.get("Permalink", ""))
        url = link.group(1) if link else ""
        thread = _THREAD_TS.search(url)
        direction = "outbound" if sender_id == my_id else "inbound"
        people = [{"name": sender_name, "role": "author"}]
        names = [n.strip() for n in re.sub(r"\s*\(ID: \w+\)", "", fields.get("Participants", "")).split(",")]
        people += [{"name": n, "role": "participant"} for n in names if n and n != sender_name]
        out.append(
            Event(
                id=eid,
                source="slack",
                kind="discussion",
                version=content_version(body),
                when=when,
                my_role="commenter" if direction == "outbound" else "mentioned",
                title=body.splitlines()[0][:80],
                url=url,
                text=redact_text(body[:MAX_TEXT]),
                refs=[f"slack:thread:{cid}:{thread.group(1) if thread else msg_ts}"],
                people=people,
                private_source=not channel.startswith("#"),
                direction=direction,
                stats={"channel": channel.split(" (ID:")[0]},
            )
        )
    return out


def parse_slack(
    payload: dict[str, Any],
    query: str,
    include_self_dm: bool = False,
    drops: list[dict] | None = None,
    my_id: str = "",
) -> list[Event]:
    text = payload.get("results", "") if isinstance(payload, dict) else ""
    if "### Result " in text:
        return _parse_slack_detailed(text, my_id, include_self_dm, drops)
    if "## Messages" in text:
        text = text.split("## Messages", 1)[1]
    role = "commenter" if query == "slack-mine" else "mentioned"
    out: list[Event] = []
    for block in _BLOCK_SPLIT.split(text)[1:]:
        m = _HEADER.match(block)
        if not m:
            continue
        where, who = m.group("where").strip(), m.group("who").strip()
        body = block[m.end():]
        ts = _TS.search(body)
        if not ts:
            continue
        body = (body[: ts.start()] + body[ts.end():]).strip()
        body = "\n".join(re.sub(r"^>\s?", "", line) for line in body.splitlines()).strip()
        body = re.sub(r"\(\d+ results?\)", "", body).strip()
        if not body:
            continue
        self_dm = where == f"DM with {who}, {who}"
        private = not where.startswith("#")
        link = _LINK.search(body)
        when = _slack_ts(ts.group(1), ts.group(2))
        sig = hashlib.sha1(f"{where}|{when}|{body[:80]}".encode()).hexdigest()[:12]
        if self_dm and not include_self_dm:
            if drops is not None:
                drops.append({"id": make_event_id("slack", sig), "source": "slack", "when": when, "reason": "self_dm"})
            continue
        out.append(
            Event(
                id=make_event_id("slack", sig),
                source="slack",
                kind="discussion",
                version=content_version(body),
                when=when,
                my_role=role,
                title=body.splitlines()[0][:80],
                url=link.group(0) if link else "",
                text=redact_text(body[:MAX_TEXT]),
                people=[{"name": who, "role": "speaker"}],
                private_source=private,
            )
        )
    return out


# ------------------------------------------------------------ orchestration

@dataclass
class ImportResult:
    events: list[Event] = field(default_factory=list)
    health: dict[str, str] = field(default_factory=dict)
    queries: list[dict[str, Any]] = field(default_factory=list)
    drops: list[dict[str, Any]] = field(default_factory=list)


def _rollup(statuses: list[str]) -> str:
    if all(s == "ok" for s in statuses):
        return "ok"
    if any(s == "ok" or s.startswith("truncated") for s in statuses):
        return "partial"
    return "failed" if any(s.startswith("failed") for s in statuses) else "missing"


def _truncated(source: str, payload: Any) -> bool:
    """True when the tool says more results exist than the staged page holds."""
    if not isinstance(payload, dict):
        return False
    if source == "github":
        return int(payload.get("total_count") or 0) > len(payload.get("items") or [])
    data = payload.get("data", payload)
    if source == "jira":
        return isinstance(data, dict) and data.get("isLast") is False
    if source == "confluence":
        return isinstance(data, dict) and bool((data.get("_links") or {}).get("next"))
    return "cursor" in str(payload.get("pagination_info", "")).lower()


def _read_meta(path: Path) -> dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    except json.JSONDecodeError:
        return {}


def import_mcp(
    root: Path, date_str: str, config: dict[str, Any], *, snapshot: bool = False, historical: bool = False
) -> ImportResult:
    base = raw_dir(root, date_str)
    ids = config.get("identities") or {}
    login = ids.get("github_login", "")
    jira_base = (config.get("jira") or {}).get("base_url", "")
    include_self_dm = bool((config.get("slack") or {}).get("include_self_dm", False))

    events: dict[str, Event] = {}
    result = ImportResult()
    conv = conversation_id_from_env()

    for source, names in QUERIES.items():
        statuses: list[str] = []
        for name in names:
            data_file, err_file = base / f"{name}.json", base / f"{name}.error"
            meta = _read_meta(base / f"{name}.meta.json")
            record: dict[str, Any] = {
                "name": name,
                "source": source,
                "status": "missing",
                "tool": meta.get("tool"),
                "arguments": meta.get("arguments"),
                "staged_file": None,
                "error": None,
                "events_parsed": 0,
                "warnings": [],
            }
            result.queries.append(record)
            if err_file.exists():
                reason = err_file.read_text(encoding="utf-8").strip()[:120]
                record.update(status="failed", error=reason)
                statuses.append("failed: " + reason)
                continue
            payload: dict[str, Any] | None = None
            staged_ref: str | None = None
            staged: dict[str, Any] | None = None
            if data_file.exists():
                staged = json.loads(data_file.read_text(encoding="utf-8"))
            trace_doc = (
                find_trace_match(root, conv, meta.get("tool"), meta.get("arguments"))
                if source in TRACE_SOURCES
                else None
            )
            trace_payload = trace_result_as_payload(trace_doc) if trace_doc else None
            if trace_payload is not None:
                # The current session's capture is fresher than any leftover staged file, so it wins.
                payload = trace_payload
                tid = trace_doc.get("conversation_id") or conv or "unknown"
                staged_ref = str((trace_root(root) / tid).relative_to(root)) + " (trace)"
                if staged is not None and staged != trace_payload:
                    record["warnings"].append(
                        f"staged file {data_file.relative_to(root)} differs from this session's trace; trace used"
                    )
                if snapshot:
                    data_file.parent.mkdir(parents=True, exist_ok=True)
                    data_file.write_text(json.dumps(trace_payload, indent=2), encoding="utf-8")
            elif staged is not None:
                payload = staged
                staged_ref = str(data_file.relative_to(root))
            if source == "jira" and historical:
                record["warnings"].append(
                    "past day: Jira `updated` reflects the latest change, so issues touched since may be missing; "
                    "rerun from the snapshot in state/raw/mcp/<date>/ instead of re-querying"
                )
            if payload is None:
                statuses.append("missing")
                continue
            record["staged_file"] = staged_ref
            try:
                if source == "github":
                    evs = parse_github(payload, name, login, result.drops)
                elif source == "jira":
                    evs = parse_jira(payload, name, jira_base)
                elif source == "confluence":
                    evs = parse_confluence(payload, (config.get("confluence") or {}).get("base_url", ""))
                else:
                    evs = parse_slack(payload, name, include_self_dm, result.drops, ids.get("slack_user_id", ""))
            except (KeyError, TypeError, ValueError) as e:
                reason = f"unparsable ({type(e).__name__})"
                record.update(status="failed", error=reason)
                statuses.append("failed: " + reason)
                continue
            for ev in evs:
                _merge(events, ev)
            record["events_parsed"] = len(evs)
            if _truncated(source, payload):
                record["status"] = "truncated"
                statuses.append(f"truncated: {name} has more pages")
            else:
                record["status"] = "ok"
                statuses.append("ok")
        health = _rollup(statuses)
        detail = sorted({s for s in statuses if s not in ("ok", health)})
        result.health[source] = f"{health} ({'; '.join(detail)[:160]})" if detail else health
    result.events = list(events.values())
    return result
