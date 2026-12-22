"""Honesty guards shared by Steps 2 and 3 and gap research. Each returns a list of error strings (empty = pass).

Hard guards: a failure is a fabrication risk, so the write is blocked.
"""

from __future__ import annotations

import re
from typing import Iterable

URL_RE = re.compile(r"https?://[^\s<>|)\]\"'`]+")
# Text in straight or curly double quotes with at least three words is treated as a quotation.
QUOTED_RE = re.compile(r"[\"“]([^\"“”]{3,}?)[\"”]")


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def quote_in_source(quote: str, source_text: str) -> bool:
    """Exact substring, ignoring only differences in whitespace."""
    return bool(quote.strip()) and _norm(quote) in _norm(source_text)


def check_quote(label: str, quote: str, source_text: str | None) -> list[str]:
    if source_text is None:
        return [f"{label}: cites an unknown source"]
    if not quote_in_source(quote, source_text):
        return [f"{label}: quote is not an exact substring of its source: {quote[:80]!r}"]
    return []


def check_embedded_quotes(label: str, prose: str, sources: Iterable[str]) -> list[str]:
    """Quotations inside generated prose must appear in one of the cited sources."""
    pool = [_norm(s) for s in sources]
    errors = []
    for m in QUOTED_RE.finditer(prose or ""):
        q = m.group(1)
        if len(q.split()) < 3:
            continue
        if not any(_norm(q) in s for s in pool):
            errors.append(f"{label}: quoted text not found in cited sources: {q[:80]!r}")
    return errors


def check_urls(label: str, prose: str, sources: Iterable[str]) -> list[str]:
    pool = " ".join(sources)
    return [
        f"{label}: URL not found in any source: {u}"
        for u in URL_RE.findall(prose or "")
        if u.rstrip(".,;:") not in pool
    ]


def check_citations(label: str, cites: Iterable[str], allowed: set[str]) -> list[str]:
    cites = list(cites)
    if not cites:
        return [f"{label}: cites nothing"]
    return [f"{label}: cites {c!r}, which is not an allowed source here" for c in cites if c not in allowed]


def check_what_how(label: str, result: str | None, result_gap: str | None, how: str | None, how_gap: str | None) -> list[str]:
    errors = []
    if not (result or "").strip() and not (result_gap or "").strip():
        errors.append(f"{label}: needs a result (the What) or an explicit result_gap")
    if not (how or "").strip() and not (how_gap or "").strip():
        errors.append(f"{label}: needs a how (the How) or an explicit how_gap")
    return errors
