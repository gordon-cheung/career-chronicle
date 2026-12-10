"""Write daily work log from brief + run ingestion."""

from __future__ import annotations

import json
from pathlib import Path

from scripts.ingest.pipeline import run_ingest
from scripts.ingest.writers import atomic_write_text
from scripts.paths import repo_root, state_dir


def render_work_log_entry(date_str: str, group: dict) -> str:
    title = group.get("title", "Work")
    kinds = ", ".join(group.get("flags") or ["Produce"])[:40]
    platform = "[needs product_or_platform]"
    radius = "team"
    lines = [
        f"**[{date_str}] {title}** ({platform}, Produce, {radius})",
        "",
        f"- **What I did:** {title}",
        "- **Why it mattered:** [needs why]",
        f"- **Result:** {'[needs metric]' if 'metric' in group.get('missing', []) else '[metric not available]'}",
        "- **How:** [competency]",
        f"- **Tags:** Produce, {platform}, {radius}",
        "- **Evidence:** " + ", ".join(f"`{e}`" for e in (group.get("events") or [])[:5]),
    ]
    if group.get("evidence"):
        for ev in group["evidence"]:
            if ev.get("quote"):
                lines.append(f"- **Praise:** {ev.get('quote')}")
    if group.get("my_note_claims"):
        for c in group["my_note_claims"]:
            lines.append(f"- **My note:** {c.get('quote')}")
    return "\n".join(lines) + "\n"


def write_daily_log(root: Path, date_str: str, brief: dict) -> Path:
    path = root / "logs" / "daily" / f"{date_str}.md"
    sections = [f"# Work log {date_str}\n"]
    for g in brief.get("groups", []):
        if not g.get("flags") and not g.get("my_note_claims"):
            continue
        sections.append(render_work_log_entry(date_str, g))
    if brief.get("self_reported_only"):
        sections.append("## Self-reported\n")
        for s in brief["self_reported_only"]:
            sections.append(f"- {s.get('quote')}\n")
    if brief.get("not_mentioned"):
        sections.append("## Also noticed\n")
        for n in brief["not_mentioned"]:
            sections.append(f"- `{n.get('group_id')}`: {', '.join(n.get('reason', []))}\n")
    atomic_write_text(path, "\n".join(sections))
    return path


def run_daily_sync(root: Path, date_str: str, **kwargs) -> tuple[Path, dict]:
    _, brief = run_ingest(root, date_str, **kwargs)
    log_path = write_daily_log(root, date_str, brief)
    return log_path, brief