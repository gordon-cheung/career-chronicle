"""JSON Schema validation for event, brief, and sync_state."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from scripts.paths import schemas_dir

SCHEMA_VERSION = "1"
RULE_VERSION = "1"


def _load_schema(name: str) -> dict[str, Any]:
    path = schemas_dir() / name
    return json.loads(path.read_text(encoding="utf-8"))


def validator_for(name: str) -> Draft202012Validator:
    schema = _load_schema(name)
    return Draft202012Validator(schema)


def validate_event(doc: dict[str, Any]) -> list[str]:
    v = validator_for("event.schema.json")
    return [f"{e.message}" for e in sorted(v.iter_errors(doc), key=lambda x: x.path)]


def validate_brief(doc: dict[str, Any]) -> list[str]:
    v = validator_for("brief.schema.json")
    return [f"{e.message}" for e in sorted(v.iter_errors(doc), key=lambda x: x.path)]


def validate_sync_state(doc: dict[str, Any]) -> list[str]:
    v = validator_for("sync_state.schema.json")
    return [f"{e.message}" for e in sorted(v.iter_errors(doc), key=lambda x: x.path)]


def quote_is_substring(quote: str, source: str) -> bool:
    return quote.strip() in source


def verify_brief_quotes(brief: dict[str, Any], note_text: str, events_by_id: dict[str, dict]) -> list[str]:
    errors: list[str] = []
    for g in brief.get("groups", []):
        for c in g.get("my_note_claims", []):
            q = c.get("quote", "")
            if q and not quote_is_substring(q, note_text):
                errors.append(f"Note claim not in daily note: {q[:60]!r}")
        for ev in g.get("evidence", []):
            q = ev.get("quote", "")
            if not q:
                continue
            found = False
            for eid in g.get("events", []):
                evdoc = events_by_id.get(eid, {})
                hay = (evdoc.get("text", "") + " " + evdoc.get("title", "")).strip()
                if quote_is_substring(q, hay):
                    found = True
                    break
            if not found and not quote_is_substring(q, note_text):
                errors.append(f"Evidence quote not found in sources: {q[:60]!r}")
    for s in brief.get("self_reported_only", []):
        q = s.get("quote", "")
        if q and not quote_is_substring(q, note_text):
            errors.append(f"Self-reported quote not in note: {q[:60]!r}")
    return errors