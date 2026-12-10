from __future__ import annotations

import json
from pathlib import Path

from scripts.ingest.models import Event


def atomic_write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(content, encoding="utf-8")
    tmp.replace(path)


def write_events_jsonl(path: Path, events: list[Event]) -> None:
    lines = [json.dumps(e.to_dict(), ensure_ascii=False) for e in events]
    atomic_write_text(path, "\n".join(lines) + ("\n" if lines else ""))


def write_brief(path: Path, brief: dict) -> None:
    atomic_write_text(path, json.dumps(brief, indent=2, ensure_ascii=False))


def write_pending_patch(path: Path, patch: dict) -> None:
    atomic_write_text(path, json.dumps(patch, indent=2))