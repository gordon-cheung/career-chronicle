"""Cursor hook entrypoint. Reads JSON from stdin; logs metadata and optional trace payloads."""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any

from scripts.common.redact import redact_text
from scripts.common.paths import repo_root
from scripts.observability.runlog import SKILL_PATH_RE, write_hook_event
from scripts.observability.trace_store import prune_trace, trace_root, write_mcp_payload

SPIKE = os.environ.get("CC_HARNESS_SPIKE", "").lower() in ("1", "true", "yes")


def _root() -> Path:
    return Path(os.environ.get("CURSOR_PROJECT_DIR") or repo_root())


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _emit_permission(allow: bool = True) -> None:
    print(json.dumps({"permission": "allow" if allow else "deny"}))


def _emit_continue(cont: bool = True) -> None:
    print(json.dumps({"continue": cont}))


def _spike_dump(payload: dict[str, Any]) -> None:
    if not SPIKE:
        return
    root = _root()
    spike_dir = trace_root(root) / "_spike"
    spike_dir.mkdir(parents=True, exist_ok=True)
    event = payload.get("hook_event_name", "unknown")
    ts = payload.get("generation_id", "x")[:8]
    path = spike_dir / f"{event}-{ts}-{os.getpid()}.json"
    try:
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    except OSError:
        pass


def _token_fields(payload: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key in ("input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens"):
        if key in payload and payload[key] is not None:
            out[key] = payload[key]
    return out


def handle(payload: dict[str, Any]) -> int:
    root = _root()
    event = payload.get("hook_event_name", "")
    _spike_dump(payload)

    if event == "sessionStart":
        prune_trace(root)
        write_hook_event(
            root,
            "session_start",
            payload,
            model=payload.get("model"),
            cursor_version=payload.get("cursor_version"),
        )
        return 0

    if event == "sessionEnd":
        write_hook_event(
            root,
            "session_end",
            payload,
            duration_ms=payload.get("duration_ms"),
            reason=payload.get("reason"),
        )
        return 0

    if event == "beforeSubmitPrompt":
        prompt = payload.get("prompt") or ""
        cmd = None
        stripped = prompt.lstrip()
        if stripped.startswith("/"):
            cmd = stripped.split(None, 1)[0]
        write_hook_event(
            root,
            "prompt_submitted",
            payload,
            command=cmd,
            prompt_length=len(prompt),
            prompt_sha256=_sha256_text(prompt) if prompt else None,
            attachment_count=len(payload.get("attachments") or []),
        )
        return 0

    if event == "beforeReadFile":
        path = payload.get("file_path") or ""
        content = payload.get("content") or ""
        skill = None
        m = SKILL_PATH_RE.search(path.replace("\\", "/"))
        if m:
            skill = m.group(1)
            write_hook_event(root, "skill_loaded", payload, skill=skill, path=path)
        write_hook_event(
            root,
            "file_read",
            payload,
            path=path,
            bytes=len(content.encode("utf-8")),
            sha256=_sha256_text(content) if content else None,
            skill=skill,
        )
        for att in payload.get("attachments") or []:
            write_hook_event(
                root,
                "context_attached",
                payload,
                kind=att.get("type"),
                path=att.get("file_path"),
            )
        return 0

    if event == "afterMCPExecution":
        conv = payload.get("conversation_id") or "unknown"
        tool_input = payload.get("tool_input") or ""
        result_json = payload.get("result_json") or ""
        payload_path = write_mcp_payload(
            root,
            conv,
            tool_name=payload.get("tool_name") or "",
            mcp_server_name=payload.get("mcp_server_name") or "",
            tool_input=tool_input,
            result_json=result_json,
            duration_ms=payload.get("duration"),
        )
        write_hook_event(
            root,
            "mcp_call",
            payload,
            mcp_server=payload.get("mcp_server_name"),
            tool=payload.get("tool_name"),
            duration_ms=payload.get("duration"),
            status="ok",
            result_bytes=len(result_json.encode("utf-8")),
            payload_path=str(payload_path.relative_to(root)) if payload_path else None,
        )
        return 0

    if event == "postToolUseFailure":
        write_hook_event(
            root,
            "mcp_call",
            payload,
            tool=payload.get("tool_name"),
            duration_ms=payload.get("duration"),
            status="failed",
            error_type=payload.get("error_type"),
            error=redact_text(str(payload.get("error_message") or ""))[:200],
        )
        return 0

    if event == "afterShellExecution":
        cmd = payload.get("command") or ""
        write_hook_event(
            root,
            "shell",
            payload,
            command=redact_text(cmd)[:200],
            duration_ms=payload.get("duration"),
        )
        return 0

    if event == "stop":
        write_hook_event(
            root,
            "turn_end",
            payload,
            status=payload.get("status"),
            loop_count=payload.get("loop_count"),
            **_token_fields(payload),
        )
        return 0

    if event == "subagentStop":
        write_hook_event(
            root,
            "subagent",
            payload,
            subagent_type=payload.get("subagent_type"),
            duration_ms=payload.get("duration_ms"),
            status=payload.get("status"),
        )
        return 0

    return 0


def main() -> None:
    try:
        raw = sys.stdin.read()
        payload: dict[str, Any] = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        payload = {}
    event = payload.get("hook_event_name", "")
    code = 0
    try:
        code = handle(payload)
    except Exception:
        code = 0
    if event == "beforeReadFile":
        _emit_permission(True)
    elif event == "beforeSubmitPrompt":
        _emit_continue(True)
    sys.exit(code)


if __name__ == "__main__":
    main()