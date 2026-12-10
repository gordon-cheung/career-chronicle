from __future__ import annotations

import re
from pathlib import Path
from typing import Any

FRONTMATTER = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)


def load_initiative_aliases(root: Path) -> dict[str, list[str]]:
    """Parse initiative cards for id -> aliases list."""
    out: dict[str, list[str]] = {}
    base = root / "memory" / "initiatives"
    if not base.exists():
        return out
    for path in base.glob("*.md"):
        if path.name.startswith("_"):
            continue
        text = path.read_text(encoding="utf-8")
        m = FRONTMATTER.match(text)
        if not m:
            continue
        body = m.group(1)
        iid = path.stem
        aliases: list[str] = [iid]
        for line in body.splitlines():
            if line.strip().startswith("name:"):
                aliases.append(line.split(":", 1)[1].strip().strip('"'))
            if line.strip().startswith("aliases:"):
                rest = line.split(":", 1)[1].strip()
                if rest.startswith("[") and rest.endswith("]"):
                    inner = rest[1:-1]
                    for part in inner.split(","):
                        aliases.append(part.strip().strip('"'))
        out[iid] = list(dict.fromkeys([a for a in aliases if a]))
    return out


def match_initiative(group_id: str, events: list[Any], aliases_map: dict[str, list[str]]) -> str | None:
    hay = group_id.lower()
    for iid, aliases in aliases_map.items():
        for a in aliases:
            if a.lower() in hay:
                return iid
    for ev in events:
        t = f"{ev.title} {ev.text}".lower()
        for iid, aliases in aliases_map.items():
            for a in aliases:
                if len(a) > 2 and a.lower() in t:
                    return iid
    return None