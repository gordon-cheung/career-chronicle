from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


def content_version(payload: str) -> str:
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


@dataclass
class Event:
    id: str
    source: str
    kind: str
    version: str
    when: str
    my_role: str
    title: str
    url: str
    text: str = ""
    refs: list[str] = field(default_factory=list)
    group_ids: list[str] = field(default_factory=list)
    flags: list[dict[str, Any]] = field(default_factory=list)
    people: list[dict[str, str]] = field(default_factory=list)
    private_source: bool = False
    stats: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        return d

    @staticmethod
    def from_dict(d: dict[str, Any]) -> Event:
        return Event(
            id=d["id"],
            source=d["source"],
            kind=d["kind"],
            version=d["version"],
            when=d["when"],
            my_role=d["my_role"],
            title=d.get("title", ""),
            url=d.get("url", ""),
            text=d.get("text", ""),
            refs=list(d.get("refs") or []),
            group_ids=list(d.get("group_ids") or []),
            flags=list(d.get("flags") or []),
            people=list(d.get("people") or []),
            private_source=bool(d.get("private_source")),
            stats=dict(d.get("stats") or {}),
        )


def make_event_id(source: str, *parts: str) -> str:
    return f"{source}:" + ":".join(parts)


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")