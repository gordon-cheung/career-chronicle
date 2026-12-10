"""Weekly brag doc update and 1:1 view generation."""

from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path

from scripts.ingest.writers import atomic_write_text
from scripts.paths import repo_root


def collect_daily_logs(root: Path, days: int = 14) -> list[Path]:
    daily = root / "logs" / "daily"
    if not daily.exists():
        return []
    files = sorted(daily.glob("*.md"), reverse=True)[:days]
    return list(reversed(files))


def update_brag_doc(root: Path) -> Path:
    path = root / "brag-doc.md"
    if not path.exists():
        template = (root / "templates" / "brag-doc.md").read_text(encoding="utf-8")
        atomic_write_text(path, template)
    sections = ["# Brag document\n", f"_Updated {datetime.utcnow().date().isoformat()}_\n\n"]
    sections.append("## Results delivered (What)\n\n")
    for log in collect_daily_logs(root, 30):
        sections.append(f"### From {log.stem}\n\n")
        sections.append(log.read_text(encoding="utf-8"))
        sections.append("\n---\n\n")
    sections.append("## Gaps\n\nSee initiative cards `## Open gaps`.\n")
    atomic_write_text(path, "".join(sections))
    return path


def generate_1on1_view(root: Path, date_str: str | None = None) -> Path:
    date_str = date_str or datetime.utcnow().date().isoformat()
    out = root / "views" / f"1on1-{date_str}.md"
    logs = collect_daily_logs(root, 14)
    lines = [
        f"# 1:1 prep {date_str}\n",
        "## Recent wins\n",
    ]
    for log in logs[-7:]:
        lines.append(f"- See [{log.stem}](../logs/daily/{log.name})\n")
    lines.extend(
        [
            "\n## Challenges\n\n- [add in daily note or work log]\n",
            "\n## Help needed\n\n- \n",
            "\n## Praise and feedback\n\n- Pull from daily logs `Praise` lines\n",
            "\n## Items to raise\n\n- Open gaps from initiative cards\n",
            "\n## Open gaps\n\n- `[needs metric]` and `[follow up]` from recent logs\n",
        ]
    )
    atomic_write_text(out, "".join(lines))
    return out