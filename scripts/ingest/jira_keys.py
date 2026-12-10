from __future__ import annotations

import re

JIRA_KEY = re.compile(r"\b([A-Z][A-Z0-9]+-\d+)\b")


def extract_jira_keys(text: str) -> list[str]:
    return list(dict.fromkeys(JIRA_KEY.findall(text or "")))


def primary_group_key(event: "HasTitle") -> str:
    keys = extract_jira_keys(f"{event.title} {event.text}")
    if keys:
        return f"jira:{keys[0]}"
    if event.id.startswith("gh:pr:"):
        return event.id
    return event.id


class HasTitle:
    id: str
    title: str
    text: str