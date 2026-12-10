"""Render a session trace from state/logs/runs.jsonl and optional payloads."""

from __future__ import annotations

import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

from scripts.common.paths import repo_root, state_dir


def _load_lines(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    out: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return out


def _parse_ts(ts: str) -> datetime | None:
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError:
        return None


def last_session_id(root: Path) -> str | None:
    lines = _load_lines(state_dir(root) / "logs" / "runs.jsonl")
    for rec in reversed(lines):
        sid = rec.get("session")
        if sid:
            return sid
    return None


def report_session(root: Path, session_id: str) -> str:
    lines = [r for r in _load_lines(state_dir(root) / "logs" / "runs.jsonl") if r.get("session") == session_id]
    if not lines:
        return f"No log lines for session {session_id}\n"

    by_gen: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in lines:
        gen = r.get("generation") or "_"
        by_gen[gen].append(r)

    parts = [f"# Session {session_id}", f"Lines: {len(lines)}", ""]
    prompts = [r for r in lines if r.get("event") == "prompt_submitted"]
    if prompts:
        p = prompts[-1]
        parts.append(f"Prompt: command={p.get('command')} length={p.get('prompt_length')} attachments={p.get('attachment_count')}")
    skills = sorted({r.get("skill") for r in lines if r.get("event") == "skill_loaded" and r.get("skill")})
    if skills:
        parts.append(f"Skills loaded: {', '.join(skills)}")
    parts.append("")

    for gen, recs in sorted(by_gen.items()):
        starts = [r for r in recs if r.get("event") == "prompt_submitted"]
        ends = [r for r in recs if r.get("event") == "turn_end"]
        latency = None
        if starts and ends:
            t0, t1 = _parse_ts(starts[0]["ts"]), _parse_ts(ends[-1]["ts"])
            if t0 and t1:
                latency = int((t1 - t0).total_seconds() * 1000)
        parts.append(f"## Turn {gen}")
        if latency is not None:
            parts.append(f"Turn latency_ms: {latency}")
        for r in recs:
            ev = r.get("event")
            if ev == "mcp_call":
                parts.append(
                    f"  MCP {r.get('tool')} @{r.get('mcp_server')} {r.get('status')} "
                    f"{r.get('duration_ms')}ms result_bytes={r.get('result_bytes')} path={r.get('payload_path')}"
                )
            elif ev == "shell":
                parts.append(f"  Shell {r.get('duration_ms')}ms {r.get('command')}")
            elif ev == "turn_end":
                tok = _token_fields_line(r)
                parts.append(f"  Turn end status={r.get('status')} loop={r.get('loop_count')} {tok}")
            elif ev == "ingest_done":
                parts.append(f"  Ingest run_id={r.get('run_id')} manifest={r.get('manifest')}")
        parts.append("")

    return "\n".join(parts) + "\n"


def _token_fields_line(r: dict[str, Any]) -> str:
    keys = ("input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens")
    bits = [f"{k}={r[k]}" for k in keys if k in r and r[k] is not None]
    return " ".join(bits)


def spike_report(root: Path) -> str:
    spike = state_dir(root) / "raw" / "trace" / "_spike"
    if not spike.is_dir():
        return "No spike dumps. Set CC_HARNESS_SPIKE=1 and run a sync.\n"
    files = sorted(spike.glob("*.json"))
    lines = [f"# Spike report ({len(files)} files)", ""]
    token_seen = False
    for path in files:
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        event = doc.get("hook_event_name", path.name)
        keys = sorted(doc.keys())
        lines.append(f"- {path.name}: event={event} keys={keys[:12]}{'...' if len(keys) > 12 else ''}")
        if any(k in doc for k in ("input_tokens", "output_tokens")):
            token_seen = True
        if event == "afterMCPExecution" and "result_json" in doc:
            lines.append(f"    result_json bytes={len(doc.get('result_json') or '')}")
    lines.append("")
    lines.append(f"Token fields on stop/afterAgentResponse: {'yes (in spike files)' if token_seen else 'not seen yet — run /cc-daily-sync in IDE'}")
    return "\n".join(lines) + "\n"