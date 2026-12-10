from __future__ import annotations

import re

SECRET_PATTERNS = [
    re.compile(r"(?i)(api[_-]?key|token|secret|password)\s*[=:]\s*\S+"),
    re.compile(r"Bearer\s+[A-Za-z0-9\-_.]+"),
    re.compile(r"ghp_[A-Za-z0-9]+"),
    re.compile(r"xox[baprs]-[A-Za-z0-9\-]+"),
]


def redact_text(text: str) -> str:
    out = text
    for pat in SECRET_PATTERNS:
        out = pat.sub("[REDACTED]", out)
    return out


BOT_AUTHORS = {"dependabot", "renovate", "github-actions", "bot"}


def is_bot_author(author: str) -> bool:
    a = (author or "").lower()
    return any(b in a for b in BOT_AUTHORS)