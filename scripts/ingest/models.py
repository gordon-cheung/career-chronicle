from __future__ import annotations

import hashlib
from dataclasses import asdict, dataclass, field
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
    people: list[dict[str, str]] = field(default_factory=list)
    private_source: bool = False
    direction: str | None = None
    stats: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        if d["direction"] is None:
            del d["direction"]
        return d


def make_event_id(source: str, *parts: str) -> str:
    return f"{source}:" + ":".join(parts)
