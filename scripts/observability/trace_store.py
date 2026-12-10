"""MCP trace payloads under state/raw/trace/. Git-ignored."""

from __future__ import annotations

import hashlib
import json
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from scripts.common.redact import redact_text
from scripts.common.paths import config_dir, repo_root, state_dir

SLACK_SERVER_PATTERNS = re.compile(r"slack", re.I)


def trace_root(root: Path) -> Path:
    return state_dir(root) / "raw" / "trace"


def load_trace_config(root: Path) -> dict[str, Any]:
    path = config_dir(root) / "sources.yaml"
    if not path.exists():
        return {"retention_days": 30, "slack_max_chars": 2000}
    cfg = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    t = cfg.get("trace") or {}
    return {
        "retention_days": int(t.get("retention_days", 30)),
        "slack_max_chars": int(t.get("slack_max_chars", 2000)),
    }


def _is_slack_server(name: str) -> bool:
    return bool(SLACK_SERVER_PATTERNS.search(name or ""))


def _claim_seq(session_dir: Path) -> int:
    """Reserve the next sequence number. Hooks run as parallel processes, so the claim is an exclusive create."""
    session_dir.mkdir(parents=True, exist_ok=True)
    nums = [
        int(m.group(1))
        for p in session_dir.iterdir()
        if (m := re.match(r"^(?:\.claim-)?(\d+)(?:-|$)", p.name))
    ]
    seq = max(nums, default=0) + 1
    while True:
        try:
            fd = os.open(session_dir / f".claim-{seq:04d}", os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            seq += 1
            continue
        os.close(fd)
        return seq


def write_mcp_payload(
    root: Path,
    conversation_id: str,
    *,
    tool_name: str,
    mcp_server_name: str,
    tool_input: str,
    result_json: str,
    duration_ms: int | None,
) -> Path | None:
    cfg = load_trace_config(root)
    slack = _is_slack_server(mcp_server_name)
    result_body = result_json or ""
    truncated = False
    if slack and len(result_body) > cfg["slack_max_chars"]:
        result_body = result_body[: cfg["slack_max_chars"]]
        truncated = True
    result_body = redact_text(result_body)
    tool_input_red = redact_text(tool_input or "")

    session_dir = trace_root(root) / conversation_id
    seq = _claim_seq(session_dir)
    safe_server = re.sub(r"[^\w.-]+", "_", mcp_server_name or "unknown")[:40]
    safe_tool = re.sub(r"[^\w.-]+", "_", tool_name or "tool")[:40]
    path = session_dir / f"{seq:04d}-{safe_server}-{safe_tool}.json"
    doc = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        "conversation_id": conversation_id,
        "tool_name": tool_name,
        "mcp_server_name": mcp_server_name,
        "tool_input": tool_input_red,
        "result_json": result_body,
        "duration_ms": duration_ms,
        "truncated": truncated,
    }
    try:
        path.write_text(json.dumps(doc, indent=2), encoding="utf-8")
        return path
    except OSError:
        return None


def prune_trace(root: Path | None = None) -> int:
    root = root or repo_root()
    cfg = load_trace_config(root)
    days = cfg["retention_days"]
    if days <= 0:
        return 0
    cutoff = time.time() - days * 86400
    removed = 0
    base = trace_root(root)
    if not base.exists():
        return 0
    for path in base.rglob("*.json"):
        if path.name.startswith("_"):
            continue
        try:
            if path.stat().st_mtime < cutoff:
                path.unlink()
                removed += 1
        except OSError:
            continue
    for d in sorted(base.iterdir(), reverse=True):
        if d.is_dir() and not any(d.iterdir()):
            try:
                d.rmdir()
            except OSError:
                pass
    return removed


def _args_key(tool: str | None, arguments: Any) -> str:
    payload = {"tool": tool, "arguments": arguments}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def _parse_tool_input(tool_input: str) -> dict[str, Any] | None:
    try:
        return json.loads(tool_input) if tool_input else {}
    except json.JSONDecodeError:
        return None


def find_trace_match(
    root: Path,
    conversation_id: str | None,
    tool: str | None,
    arguments: Any,
) -> dict[str, Any] | None:
    """Return parsed trace document whose tool and arguments match meta."""
    if not conversation_id or not tool:
        return None
    session_dir = trace_root(root) / conversation_id
    if not session_dir.is_dir():
        return None
    want = _args_key(tool, arguments)
    best: tuple[float, dict[str, Any]] | None = None
    for path in sorted(session_dir.glob("*.json")):
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if doc.get("tool_name") != tool:
            continue
        got_in = _parse_tool_input(doc.get("tool_input") or "")
        if got_in is None:
            continue
        if _args_key(tool, got_in) != want:
            continue
        ts = path.stat().st_mtime
        if best is None or ts > best[0]:
            best = (ts, doc)
    return best[1] if best else None


def _unwrap_hook_result(outer: Any) -> Any:
    """Cursor afterMCPExecution wraps tool JSON in {content: [{type:text, text:...}]}."""
    if not isinstance(outer, dict) or "content" not in outer:
        return outer
    texts = [
        block.get("text") or ""
        for block in outer.get("content") or []
        if isinstance(block, dict) and block.get("type") == "text"
    ]
    if len(texts) != 1:
        return outer
    try:
        return json.loads(texts[0])
    except json.JSONDecodeError:
        return outer


def trace_result_as_payload(doc: dict[str, Any]) -> dict[str, Any] | None:
    """Parse result_json from a trace file into the dict ingest parsers expect."""
    raw = doc.get("result_json") or ""
    try:
        outer = json.loads(raw)
    except json.JSONDecodeError:
        return None
    body = _unwrap_hook_result(outer)
    return body if isinstance(body, dict) else None


def conversation_id_from_env() -> str | None:
    return os.environ.get("CURSOR_CONVERSATION_ID") or os.environ.get("CURSOR_SESSION_ID")