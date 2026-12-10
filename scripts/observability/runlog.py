"""Execution log. Appends one JSON object per line to state/logs/runs.jsonl. See docs/process.md section 8."""

from __future__ import annotations

import json
import os
import re
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from scripts.common.redact import redact_text
from scripts.common.paths import state_dir

MAX_ERROR_CHARS = 200
SKILL_PATH_RE = re.compile(r"[/\\]skills[/\\]([^/\\]+)[/\\]SKILL\.md$", re.I)


def log_path(root: Path) -> Path:
    return state_dir(root) / "logs" / "runs.jsonl"


def session_from_env() -> str | None:
    return os.environ.get("CURSOR_CONVERSATION_ID") or os.environ.get("CURSOR_SESSION_ID")


def append_record(root: Path, record: dict[str, Any]) -> None:
    try:
        path = log_path(root)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    except (OSError, TypeError, ValueError):
        pass


def base_record(
    *,
    source: str,
    event: str,
    command: str | None = None,
    date: str | None = None,
    invocation: str | None = None,
    session: str | None = None,
    generation: str | None = None,
) -> dict[str, Any]:
    return {
        "schema_version": "1",
        "ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        "source": source,
        "event": event,
        "command": command,
        "date": date,
        "invocation": invocation,
        "session": session,
        "generation": generation,
    }


class RunLog:
    """One instance per CLI invocation."""

    def __init__(self, root: Path, command: str, date: str | None) -> None:
        self.root = root
        self.command = command
        self.date = date
        self.invocation = uuid.uuid4().hex[:8]
        self.session = session_from_env()
        self._started = time.monotonic()

    def write(self, event: str, **fields: Any) -> None:
        rec = base_record(
            source="script",
            event=event,
            command=self.command,
            date=self.date,
            invocation=self.invocation,
            session=self.session,
        )
        rec.update(fields)
        append_record(self.root, rec)

    def start(self) -> None:
        self.write("command_start")

    def end(self, exit_code: int, error: BaseException | None = None) -> None:
        fields: dict[str, Any] = {
            "exit_code": exit_code,
            "duration_ms": int((time.monotonic() - self._started) * 1000),
        }
        if error is not None:
            fields["error_type"] = type(error).__name__
            fields["error"] = redact_text(str(error))[:MAX_ERROR_CHARS]
        self.write("command_end", **fields)


def write_hook_event(root: Path, event: str, payload: dict[str, Any], **fields: Any) -> None:
    rec = base_record(
        source="hook",
        event=event,
        command=None,
        date=None,
        invocation=None,
        session=payload.get("conversation_id") or payload.get("session_id"),
        generation=payload.get("generation_id"),
    )
    rec.update(fields)
    append_record(root, rec)


def query_staged_pointer(name: str, tool: str | None, path: Path) -> dict[str, Any]:
    return {
        "query": name,
        "tool": tool,
        "status": "error" if path.suffix == ".error" else "ok",
        "bytes": path.stat().st_size if path.exists() else 0,
    }


def ingest_summary_pointer(read: dict[str, Any], dry_run: bool, manifest_rel: str) -> dict[str, Any]:
    return {
        "run_id": read["run_id"],
        "dry_run": dry_run,
        "manifest": manifest_rel,
    }