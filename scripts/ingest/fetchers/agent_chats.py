"""Cursor and Claude Code agent transcripts from local workspace storage."""

from __future__ import annotations

import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from scripts.ingest.fetchers.base import FetchContext
from scripts.ingest.models import Event, content_version, make_event_id
from scripts.common.redact import redact_text

_CURSOR_SKIP_LINE_TYPES = frozenset({"turn_ended"})
_CLAUDE_SKIP_TYPES = frozenset(
    {
        "queue-operation",
        "api-request",
        "file-history-snapshot",
        "system",
        "attachment",
    }
)

_TS_TAG = re.compile(r"<timestamp>\s*(.*?)\s*</timestamp>", re.DOTALL)
_USER_QUERY = re.compile(r"<user_query>\s*(.*?)\s*</user_query>", re.DOTALL)
_UTC_OFFSET = re.compile(r"\(UTC([+-])(\d{1,2})(?::(\d{2}))?\)\s*$")


def _expand(path_str: str) -> Path:
    return Path(path_str).expanduser()


def _agent_cfg(config: dict[str, Any]) -> dict[str, Any]:
    return config.get("agent_chats") or {}


def _mtime_utc(path: Path) -> datetime:
    return datetime.utcfromtimestamp(path.stat().st_mtime).replace(tzinfo=timezone.utc)


def _as_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _mtime_passes_prefilter(path: Path, since: datetime) -> bool:
    return _mtime_utc(path) >= _as_utc(since)


def _parse_cursor_timestamp(text: str) -> datetime | None:
    m = _TS_TAG.search(text)
    if not m:
        return None
    inner = m.group(1).strip()
    off = _UTC_OFFSET.search(inner)
    date_part = _UTC_OFFSET.sub("", inner).strip().rstrip(",")
    try:
        naive = datetime.strptime(date_part, "%A, %b %d, %Y, %I:%M %p")
    except ValueError:
        return None
    if not off:
        return naive.replace(tzinfo=timezone.utc)
    sign = 1 if off.group(1) == "+" else -1
    hours = int(off.group(2))
    minutes = int(off.group(3) or 0)
    offset = timezone(timedelta(hours=sign * hours, minutes=sign * minutes))
    return naive.replace(tzinfo=offset).astimezone(timezone.utc)


def _cursor_user_text(block: str) -> str:
    m = _USER_QUERY.search(block)
    if m:
        return m.group(1).strip()
    stripped = _TS_TAG.sub("", block).strip()
    return stripped


def _format_tool_line(name: str, inp: Any) -> str:
    try:
        payload = json.dumps(inp, ensure_ascii=False, default=str)
    except (TypeError, ValueError):
        payload = str(inp)
    return f"### tool {name}\n{payload}\n"


def _content_blocks_to_lines(content: Any) -> list[str]:
    lines: list[str] = []
    if isinstance(content, str):
        if content.strip():
            lines.append(content.strip())
        return lines
    if not isinstance(content, list):
        return lines
    for block in content:
        if not isinstance(block, dict):
            continue
        btype = block.get("type")
        if btype == "text":
            t = (block.get("text") or "").strip()
            if t:
                lines.append(t)
        elif btype == "tool_use":
            lines.append(_format_tool_line(str(block.get("name") or "tool"), block.get("input")))
        elif btype == "tool_result":
            body = block.get("content")
            if isinstance(body, list):
                body = "\n".join(
                    b.get("text", "") for b in body if isinstance(b, dict) and b.get("type") == "text"
                )
            lines.append(f"### tool_result\n{str(body).strip()}\n")
    return lines


def _parse_cursor_jsonl(path: Path) -> tuple[str, datetime | None, dict[str, int]]:
    parts: list[str] = []
    counts = {"user_turns": 0, "assistant_turns": 0, "tool_uses": 0}
    first_when: datetime | None = None
    with path.open(encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if row.get("type") in _CURSOR_SKIP_LINE_TYPES:
                continue
            role = row.get("role")
            if role not in ("user", "assistant"):
                continue
            content = (row.get("message") or {}).get("content")
            if role == "user":
                counts["user_turns"] += 1
                texts = []
                if isinstance(content, list):
                    for block in content:
                        if isinstance(block, dict) and block.get("type") == "text":
                            texts.append(_cursor_user_text(block.get("text") or ""))
                if texts:
                    blob = "\n".join(t for t in texts if t)
                    if first_when is None:
                        first_when = _parse_cursor_timestamp(blob)
                    parts.append(f"### user\n{blob}\n")
            elif role == "assistant":
                counts["assistant_turns"] += 1
                if isinstance(content, list):
                    for block in content:
                        if isinstance(block, dict) and block.get("type") == "tool_use":
                            counts["tool_uses"] += 1
                    for segment in _content_blocks_to_lines(content):
                        if segment.startswith("### tool "):
                            parts.append(segment if segment.endswith("\n") else segment + "\n")
                        else:
                            parts.append(f"### assistant\n{segment}\n")
    return "".join(parts), first_when, counts


def _claude_message_text(message: dict[str, Any] | None) -> list[str]:
    if not message:
        return []
    return _content_blocks_to_lines(message.get("content"))


def _parse_claude_jsonl(path: Path) -> tuple[str, datetime | None, dict[str, int]]:
    parts: list[str] = []
    counts = {"user_turns": 0, "assistant_turns": 0, "tool_uses": 0}
    first_when: datetime | None = None
    with path.open(encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            rtype = row.get("type")
            if rtype in _CLAUDE_SKIP_TYPES:
                continue
            ts_raw = row.get("timestamp")
            row_when: datetime | None = None
            if ts_raw:
                try:
                    row_when = datetime.fromisoformat(str(ts_raw).replace("Z", "+00:00"))
                    if row_when.tzinfo is None:
                        row_when = row_when.replace(tzinfo=timezone.utc)
                    else:
                        row_when = row_when.astimezone(timezone.utc)
                except ValueError:
                    row_when = None
            if rtype == "user":
                counts["user_turns"] += 1
                if first_when is None and row_when:
                    first_when = row_when
                segments = _claude_message_text(row.get("message"))
                if segments:
                    parts.append(f"### user\n" + "\n".join(segments) + "\n")
            elif rtype == "assistant":
                counts["assistant_turns"] += 1
                if first_when is None and row_when:
                    first_when = row_when
                msg = row.get("message") or {}
                content = msg.get("content")
                if isinstance(content, list):
                    for block in content:
                        if isinstance(block, dict) and block.get("type") == "tool_use":
                            counts["tool_uses"] += 1
                for segment in _claude_message_text(msg):
                    if segment.startswith("### tool ") or segment.startswith("### tool_result"):
                        parts.append(segment if segment.endswith("\n") else segment + "\n")
                    else:
                        parts.append(f"### assistant\n{segment}\n")
    return "".join(parts), first_when, counts


def _append_cursor_subagents(parent_dir: Path, base_text: str) -> tuple[str, int]:
    sub_dir = parent_dir / "subagents"
    if not sub_dir.is_dir():
        return base_text, 0
    chunks = [base_text]
    n = 0
    for path in sorted(sub_dir.glob("*.jsonl")):
        n += 1
        stext, _, _ = _parse_cursor_jsonl(path)
        chunks.append(f"### subagent {path.stem}\n{stext}\n")
    return "".join(chunks), n


def _workspace_from_cursor(path: Path) -> str:
    # .../projects/<slug>/agent-transcripts/<uuid>/<uuid>.jsonl
    parts = path.parts
    try:
        idx = parts.index("agent-transcripts")
        if idx >= 1:
            return parts[idx - 1]
    except ValueError:
        pass
    return path.parent.parent.name


def _workspace_from_claude(path: Path) -> str:
    return path.parent.name


def _title_line(workspace: str, body: str) -> str:
    for line in body.splitlines():
        if line.startswith("### user"):
            continue
        t = line.strip()
        if t and not t.startswith("###"):
            snippet = t[:80]
            return f"{workspace}: {snippet}" if workspace else snippet
    return workspace or "agent chat"


def _discover_cursor_sessions(root: Path) -> list[Path]:
    if not root.is_dir():
        return []
    paths: list[Path] = []
    for transcripts in root.glob("*/agent-transcripts"):
        for session_dir in transcripts.iterdir():
            if not session_dir.is_dir():
                continue
            session_id = session_dir.name
            main = session_dir / f"{session_id}.jsonl"
            if main.is_file():
                paths.append(main)
    return paths


def _discover_claude_sessions(root: Path) -> list[Path]:
    if not root.is_dir():
        return []
    paths: list[Path] = []
    for project_dir in root.iterdir():
        if not project_dir.is_dir():
            continue
        for path in project_dir.glob("*.jsonl"):
            paths.append(path)
    return paths


def _session_event(
    *,
    source: str,
    session_id: str,
    path: Path,
    workspace: str,
    body: str,
    when: datetime,
    stats: dict[str, Any],
) -> Event:
    text = redact_text(body)
    when_iso = when.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    stats = {**stats, "chars": len(text)}
    return Event(
        id=make_event_id(source, session_id),
        source=source,
        kind="discussion",
        version=content_version(text),
        when=when_iso,
        my_role="self_reported",
        title=_title_line(workspace, body)[:200],
        url=f"file://{path}",
        text=text,
        private_source=True,
        stats=stats,
    )


def fetch_agent_chats(
    ctx: FetchContext,
) -> tuple[list[Event], list[dict[str, Any]], dict[str, str]]:
    cfg = _agent_cfg(ctx.config)
    if cfg.get("enabled") is False:
        return [], [], {"cursor": "absent", "claude": "absent"}

    cursor_root = _expand(cfg.get("cursor_projects_dir") or "~/.cursor/projects")
    claude_root = _expand(cfg.get("claude_projects_dir") or "~/.claude/projects")

    health: dict[str, str] = {
        "cursor": "ok" if cursor_root.is_dir() else "absent",
        "claude": "ok" if claude_root.is_dir() else "absent",
    }

    events: list[Event] = []
    local_inputs: list[dict[str, Any]] = []

    for path in _discover_cursor_sessions(cursor_root):
        if not _mtime_passes_prefilter(path, ctx.since):
            continue
        body, first_when, counts = _parse_cursor_jsonl(path)
        body, sub_n = _append_cursor_subagents(path.parent, body)
        if not body.strip():
            continue
        when = first_when or _mtime_utc(path)
        session_id = path.parent.name
        workspace = _workspace_from_cursor(path)
        stats = {
            "provider": "cursor",
            "workspace": workspace,
            **counts,
            "subagents": sub_n,
        }
        events.append(
            _session_event(
                source="cursor",
                session_id=session_id,
                path=path,
                workspace=workspace,
                body=body,
                when=when,
                stats=stats,
            )
        )
        local_inputs.append(
            {
                "kind": "agent_chat",
                "path": str(path),
                "status": "present",
                "sha256": _sha256_file(path),
            }
        )

    for path in _discover_claude_sessions(claude_root):
        if not _mtime_passes_prefilter(path, ctx.since):
            continue
        body, first_when, counts = _parse_claude_jsonl(path)
        session_id = path.stem
        sub_dir = path.parent / session_id / "subagents"
        sub_n = 0
        if sub_dir.is_dir():
            extra = []
            for sub_path in sorted(sub_dir.glob("*.jsonl")):
                sub_n += 1
                stext, _, _ = _parse_claude_jsonl(sub_path)
                extra.append(f"### subagent {sub_path.stem}\n{stext}\n")
            body = body + "".join(extra)
        if not body.strip():
            continue
        when = first_when or _mtime_utc(path)
        workspace = _workspace_from_claude(path)
        stats = {
            "provider": "claude",
            "workspace": workspace,
            **counts,
            "subagents": sub_n,
        }
        events.append(
            _session_event(
                source="claude",
                session_id=session_id,
                path=path,
                workspace=workspace,
                body=body,
                when=when,
                stats=stats,
            )
        )
        local_inputs.append(
            {
                "kind": "agent_chat",
                "path": str(path),
                "status": "present",
                "sha256": _sha256_file(path),
            }
        )

    return events, local_inputs, health


def _sha256_file(path: Path) -> str:
    import hashlib

    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()