"""verify --date D --step 2|3: re-check a finished step's output from the files alone. Read-only."""

from __future__ import annotations

import json
from pathlib import Path

from scripts.common.validate import validate_doc
from scripts.criteria.load import Criteria
from scripts.memory.patch import load_patch
from scripts.memory.render import entry_blocks
from scripts.step2.prep import discern_path, load_events, step2_input_hash
from scripts.step3.prep import load_synth, synth_path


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

    synth = load_synth(root, date_str)
    if synth is None:
        return [f"{synth_path(root, date_str).relative_to(root)} is neither staged in the pending memory patch "
                "nor written"], warnings
    errors += validate_doc("synth.schema.json", synth)
    kept = {c["id"] for c in discern["clusters"] if c["decision"] == "keep"}
    covered = [e["cluster"] for e in synth["entries"]]
    if sorted(covered) != sorted(kept):
        errors.append("synth entries do not match the kept clusters one to one")
    log_rel = "worklog/log.md"
    log = (root / log_rel).read_text(encoding="utf-8") if (root / log_rel).exists() else None
    patch = load_patch(root)
    if patch is not None:
        errors += validate_doc("memory_patch.schema.json", patch)
        staged = {f["path"]: f["content"] for f in patch["files"]}
        if (patch["created_by"], patch["date"]) == ("synthesize", date_str):
            if log_rel not in staged:
                errors.append(f"pending memory patch does not include {log_rel}")
            rel = patch["review_path"]
            if synth.get("review_path") != rel:
                errors.append(f"the staged synth delta names review {synth.get('review_path')!r}; the patch names {rel!r}")
            review = root / rel
            blocks = entry_blocks(review.read_text(encoding="utf-8"), date_str) if review.exists() else None
            if blocks is None:
                errors.append(f"{rel} is missing; re-run synthesize")
            elif len(blocks) != len(synth["entries"]) or any(b not in staged.get(log_rel, "") for b in blocks):
                errors.append(f"{rel} does not show the day's entries exactly as the staged {log_rel}")
        log = staged.get(log_rel, log)
    elif log is None:
        errors.append(f"neither a pending memory patch nor {log_rel} exists")
    if log is not None:
        n = sum(ln.startswith(f"### {date_str}: ") for ln in log.splitlines())
        if n != len(synth["entries"]):
            errors.append(f"{log_rel} has {n} entries for {date_str}; the synth delta has {len(synth['entries'])}")
    return errors, warnings
