"""Stage raw MCP results where the deterministic importer expects them.

Used by the /cc-daily-sync skill after each MCP call that was saved with write_to_file.

    python -m scripts stage-mcp --date 2026-12-09 --name github-author --from /path/to/result.txt
    python -m scripts stage-mcp --date 2026-12-09 --name slack-mine --error "ratelimited"
"""

from __future__ import annotations

import json
from pathlib import Path

from scripts.ingest.fetchers.mcp_import import QUERIES, raw_dir

VALID_NAMES = {n for names in QUERIES.values() for n in names}


def stage(root: Path, date_str: str, name: str, src: Path | None = None, error: str | None = None) -> Path:
    if name not in VALID_NAMES:
        raise ValueError(f"Unknown query name {name!r}. Valid: {sorted(VALID_NAMES)}")
    dest_dir = raw_dir(root, date_str)
    dest_dir.mkdir(parents=True, exist_ok=True)
    data_file, err_file = dest_dir / f"{name}.json", dest_dir / f"{name}.error"
    if error is not None:
        err_file.write_text(error, encoding="utf-8")
        data_file.unlink(missing_ok=True)
        return err_file
    if src is None:
        raise ValueError("Provide --from or --error")
    raw = src.read_text(encoding="utf-8")
    json.loads(raw)  # fail loudly on non-JSON (for example an error string saved as a result)
    data_file.write_text(raw, encoding="utf-8")
    err_file.unlink(missing_ok=True)
    return data_file
