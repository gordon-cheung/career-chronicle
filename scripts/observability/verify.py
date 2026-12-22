"""verify --date D --step 2|3: re-check a finished step's output from the files alone. Read-only."""

from __future__ import annotations

import json
from pathlib import Path

from scripts.common.validate import validate_doc
from scripts.criteria.load import Criteria
from scripts.memory.patch import patch_path
from scripts.step2.prep import discern_path, load_events, step2_input_hash
from scripts.step3.prep import synth_path


def verify_step(root: Path, date_str: str, step: int, crit: Criteria) -> tuple[list[str], list[str]]:
    """Return (errors, warnings)."""
    errors: list[str] = []
    warnings: list[str] = []
    dpath = discern_path(root, date_str)
    if not dpath.exists():
        return [f"{dpath.relative_to(root)} is missing"], warnings
    discern = json.loads(dpath.read_text(encoding="utf-8"))
    if step == 2:
        errors += validate_doc("discern.schema.json", discern)
        events = load_events(root, date_str)
        ids = [e for c in discern["clusters"] for e in c["events"]] + [d["event_id"] for d in discern["rule_discards"]]
        if sorted(ids) != sorted(e["id"] for e in events):
            errors.append("clusters and rule discards do not account for every event exactly once")
        acc = discern["accounting"]
        if acc["kept_events"] + acc["discarded_events"] + acc["rule_discarded"] != acc["events"]:
            errors.append("accounting does not add up")
        if discern["input_hash"] != step2_input_hash(root, date_str, crit):
            warnings.append("inputs changed since discern ran (expected after commit-state; otherwise re-run Step 2)")
        return errors, warnings

    spath = synth_path(root, date_str)
    if not spath.exists():
        return [f"{spath.relative_to(root)} is missing"], warnings
    synth = json.loads(spath.read_text(encoding="utf-8"))
    errors += validate_doc("synth.schema.json", synth)
    kept = {c["id"] for c in discern["clusters"] if c["decision"] == "keep"}
    covered = [e["cluster"] for e in synth["entries"]]
    if sorted(covered) != sorted(kept):
        errors.append("synth entries do not match the kept clusters one to one")
    day_file = root / "worklog" / date_str[:4] / f"{date_str}.md"
    ppath = patch_path(root)
    if ppath.exists():
        patch = json.loads(ppath.read_text(encoding="utf-8"))
        errors += validate_doc("memory_patch.schema.json", patch)
        paths = {f["path"] for f in patch["files"]}
        if patch["created_by"] == "synthesize" and str(day_file.relative_to(root)) not in paths:
            errors.append("pending memory patch does not include the day's worklog")
    elif not day_file.exists():
        errors.append(f"neither a pending memory patch nor {day_file.relative_to(root)} exists")
    return errors, warnings
