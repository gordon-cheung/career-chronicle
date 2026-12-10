"""Exercise hook spike dumps (CC_HARNESS_SPIKE=1). Simulates documented payloads + optional live MCP JSON."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from scripts.common.paths import repo_root, state_dir


def _invoke(root: Path, payload: dict[str, Any]) -> None:
    env = {**os.environ, "CC_HARNESS_SPIKE": "1", "CURSOR_PROJECT_DIR": str(root)}
    proc = subprocess.run(
        [sys.executable, "-m", "scripts.observability.hook"],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        cwd=root,
        env=env,
    )
    if proc.returncode != 0:
        print(proc.stderr, file=sys.stderr)


def run_spike(root: Path, *, mcp_result_json: str | None = None) -> dict[str, Any]:
    spike = state_dir(root) / "raw" / "trace" / "_spike"
    if spike.exists():
        shutil.rmtree(spike)
    spike.mkdir(parents=True, exist_ok=True)

    sid, gen = "spike-session", "spike-gen-1"
    base = {"conversation_id": sid, "generation_id": gen, "cursor_version": "spike", "model": "spike-model"}

    events: list[dict[str, Any]] = [
        {**base, "hook_event_name": "sessionStart", "session_id": sid, "is_background_agent": False},
        {
            **base,
            "hook_event_name": "beforeSubmitPrompt",
            "prompt": "/cc-daily-sync for 2026-12-09\nnote line",
            "attachments": [{"type": "rule", "file_path": str(root / ".cursor/skills/cc-daily-sync/SKILL.md")}],
        },
        {
            **base,
            "hook_event_name": "beforeReadFile",
            "file_path": str(root / ".cursor/skills/cc-step-ingest/SKILL.md"),
            "content": "# cc-step-ingest",
            "attachments": [],
        },
        {
            **base,
            "hook_event_name": "afterMCPExecution",
            "tool_name": "get_me",
            "mcp_server_name": "user-github",
            "tool_input": "{}",
            "result_json": mcp_result_json or '{"login":"example"}',
            "duration": 120,
        },
        {
            **base,
            "hook_event_name": "postToolUseFailure",
            "tool_name": "get_me",
            "error_message": "simulated MCP failure for spike",
            "duration": 50,
        },
        {
            **base,
            "hook_event_name": "afterShellExecution",
            "command": ".venv/bin/python -m scripts check-prereqs",
            "output": "[OK] config:sources",
            "duration": 400,
        },
        {
            **base,
            "hook_event_name": "stop",
            "status": "completed",
            "loop_count": 0,
            "input_tokens": 1000,
            "output_tokens": 200,
            "cache_read_tokens": 800,
            "cache_write_tokens": 100,
        },
        {**base, "hook_event_name": "sessionEnd", "session_id": sid, "duration_ms": 60000, "reason": "completed"},
        {
            **base,
            "hook_event_name": "subagentStop",
            "subagent_type": "explore",
            "duration_ms": 3000,
            "status": "completed",
        },
    ]
    for p in events:
        _invoke(root, p)

    findings: dict[str, Any] = {"event_count": len(list(spike.glob("*.json"))), "token_fields_on_stop": False}
    for path in spike.glob("*.json"):
        doc = json.loads(path.read_text(encoding="utf-8"))
        if doc.get("hook_event_name") == "stop" and "input_tokens" in doc:
            findings["token_fields_on_stop"] = True
            break
    return findings