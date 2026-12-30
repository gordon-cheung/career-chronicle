"""JSON Schema validation for events, the read manifest and sync state."""

from __future__ import annotations

import json
from typing import Any

from jsonschema import Draft202012Validator

from scripts.common.paths import schemas_dir


def _errors(schema_name: str, doc: dict[str, Any]) -> list[str]:
    schema = json.loads((schemas_dir() / schema_name).read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(doc), key=lambda x: [str(p) for p in x.path])
    return [f"{'/'.join(str(p) for p in e.path) or '(root)'}: {e.message}" for e in errors]


def validate_event(doc: dict[str, Any]) -> list[str]:
    return _errors("event.schema.json", doc)


def validate_read(doc: dict[str, Any]) -> list[str]:
    return _errors("read.schema.json", doc)


def validate_sync_state(doc: dict[str, Any]) -> list[str]:
    return _errors("sync_state.schema.json", doc)


def validate_criteria(doc: dict[str, Any]) -> list[str]:
    return _errors("criteria.schema.json", doc)


def validate_doc(schema_name: str, doc: dict[str, Any]) -> list[str]:
    return _errors(schema_name, doc)
