"""Stage one raw MCP result where the importer expects it.

    python -m scripts stage-mcp --date D --name github-author --from RESULT_FILE --tool search_pull_requests --args '{"query": "..."}'
    python -m scripts stage-mcp --date D --name slack-mine --error "ratelimited" --tool slack_search_public_and_private --args '{...}'

Writes state/raw/mcp/<date>/<name>.json (or .error) and <name>.meta.json (tool and arguments used).
"""

from __future__ import annotations

import json
from pathlib import Path

from scripts.ingest.fetchers.mcp_import import QUERIES, raw_dir

VALID_NAMES = {n for names in QUERIES.values() for n in names}


def stage(
    root: Path,
    date_str: str,
    name: str,
    src: Path | None = None,
    error: str | None = None,
    tool: str | None = None,
    args: str | None = None,
) -> Path:
    if name not in VALID_NAMES:
        raise ValueError(f"Unknown query name {name!r}. Valid: {sorted(VALID_NAMES)}")
    arguments = json.loads(args) if args else None
    dest_dir = raw_dir(root, date_str)
    dest_dir.mkdir(parents=True, exist_ok=True)
    data_file, err_file = dest_dir / f"{name}.json", dest_dir / f"{name}.error"
    (dest_dir / f"{name}.meta.json").write_text(
        json.dumps({"tool": tool, "arguments": arguments}, indent=2), encoding="utf-8"
    )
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
