"""Bounded read-only gap research (metrics, praise, impact)."""

from __future__ import annotations

import json
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import yaml

from scripts.ingest.writers import atomic_write_text
from scripts.paths import config_dir, repo_root


NUMBER_LINE = re.compile(
    r"(?P<value>\d+(?:\.\d+)?)\s*(?P<unit>%|ms|users?|clients?|teams?|\$|p\d{2})",
    re.I,
)


def load_initiative_cards(root: Path) -> list[Path]:
    base = root / "memory" / "initiatives"
    return list(base.glob("*.md")) if base.exists() else []


def initiative_needs_impact(text: str) -> bool:
    if "status: done" not in text and "status: archived" not in text:
        return False
    if "## Impact" in text and "ACTUAL" in text:
        return False
    if "none found" in text.lower() and "searched" in text.lower():
        return False
    return True


def search_local_artifacts(root: Path, initiative_id: str, config: dict) -> list[dict[str, Any]]:
    """Search deltas and inbox for numbers related to initiative aliases."""
    findings: list[dict[str, Any]] = []
    aliases = [initiative_id]
    card = root / "memory" / "initiatives" / f"{initiative_id}.md"
    if card.exists():
        body = card.read_text(encoding="utf-8")
        for m in re.finditer(r"name:\s*(.+)", body):
            aliases.append(m.group(1).strip())
    deltas = root / "state" / "deltas"
    if not deltas.exists():
        return findings
    for path in sorted(deltas.glob("*.brief.json"))[-30:]:
        brief = json.loads(path.read_text(encoding="utf-8"))
        for g in brief.get("groups", []):
            if g.get("initiative_id") != initiative_id:
                continue
            for ev in g.get("evidence", []):
                findings.append({"type": "praise", "source": path.name, "payload": ev})
            for flag in g.get("flags", []):
                if flag == "number_candidate":
                    findings.append({"type": "number_flag", "source": path.name, "group": g.get("group_id")})
    max_q = int((config.get("research") or {}).get("max_queries_per_initiative", 12))
    return findings[:max_q]


def append_proposed_impact(card_path: Path, lines: list[str]) -> None:
    text = card_path.read_text(encoding="utf-8")
    block = "\n".join(["", "### Proposed findings [found, please confirm]", *lines, ""])
    if "## Open gaps" in text:
        text = text.replace("## Open gaps", block + "\n## Open gaps")
    else:
        text += block
    atomic_write_text(card_path, text)


def run_research(root: Path | None = None) -> list[str]:
    root = root or repo_root()
    cfg = yaml.safe_load((config_dir(root) / "sources.yaml").read_text(encoding="utf-8")) or {}
    log: list[str] = []
    for card in load_initiative_cards(root):
        text = card.read_text(encoding="utf-8")
        if not initiative_needs_impact(text):
            continue
        iid = card.stem
        findings = search_local_artifacts(root, iid, cfg)
        if findings:
            lines = [f"- {datetime.utcnow().date()}: found {len(findings)} lead(s) in local deltas (label UNVERIFIED until confirmed)"]
            append_proposed_impact(card, lines)
            log.append(f"{iid}: proposed {len(findings)} leads")
        else:
            searched = "state/deltas (30 days), initiative card"
            gap = f"- {datetime.utcnow().date()}: searched {searched}; nothing found; ask product owner or check Confluence GA report"
            if "## Open gaps" in text:
                atomic_write_text(card, text.replace("## Open gaps", f"\n{gap}\n## Open gaps"))
            log.append(f"{iid}: no findings ({searched})")
    return log