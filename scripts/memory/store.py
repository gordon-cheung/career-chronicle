"""Long-lived memory shared by Steps 2 and 3 and gap research: initiative cards, open questions, user answers,
and the day's research findings.

Nothing here writes to memory/ directly. Changes go out as full file contents in a memory patch (see patch.py).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from scripts.common.paths import state_dir
from scripts.common.validate import validate_doc
from scripts.ingest.writers import atomic_write_text

CARD_SECTIONS = ("What it is and why it exists", "Impact", "My part", "Evidence log", "Open gaps")
EMPTY_MARK = "_none found yet_"
UNCATEGORIZED = "uncategorized"
_FRONT = re.compile(r"\A---\n(.*?)\n---\n?", re.S)


def initiative_id(raw: str) -> str:
    return raw.removeprefix("new:")


def initiative_name(iid: str, cards: dict[str, Card], fallback: str | None = None) -> str:
    if iid == UNCATEGORIZED:
        return "Uncategorized"
    return cards[iid].name if iid in cards else fallback or iid


def initiatives_dir(root: Path) -> Path:
    return root / "memory" / "initiatives"


def questions_path(root: Path) -> Path:
    return root / "memory" / "open-questions.json"


def answers_path(root: Path, date_str: str) -> Path:
    return root / "inbox" / "answers" / f"{date_str}.md"


def review_notes_path(root: Path, date_str: str) -> Path:
    return root / "inbox" / "review" / f"{date_str}.md"


def load_review_notes(root: Path, date_str: str) -> str | None:
    """The user's corrections to earlier drafts of this day, verbatim. Direction for Steps 2 and 3, never evidence."""
    path = review_notes_path(root, date_str)
    return path.read_text(encoding="utf-8") if path.exists() else None


# ------------------------------------------------------------------ cards

@dataclass
class Card:
    id: str
    front: dict[str, Any]
    sections: dict[str, str] = field(default_factory=dict)

    @property
    def name(self) -> str:
        return str(self.front.get("name") or self.id)

    @property
    def aliases(self) -> list[str]:
        return [str(a) for a in self.front.get("aliases") or []]

    def section_lines(self, title: str) -> list[str]:
        body = self.sections.get(title, "").strip()
        return [] if not body or body == EMPTY_MARK else body.splitlines()


def parse_card(card_id: str, text: str) -> Card:
    m = _FRONT.match(text)
    front = (yaml.safe_load(m.group(1)) or {}) if m else {}
    body = text[m.end():] if m else text
    sections: dict[str, str] = {}
    current: str | None = None
    lines: list[str] = []
    for line in body.splitlines():
        if line.startswith("## "):
            if current is not None:
                sections[current] = "\n".join(lines).strip()
            current, lines = line[3:].strip(), []
        elif current is not None:
            lines.append(line)
    if current is not None:
        sections[current] = "\n".join(lines).strip()
    return Card(id=card_id, front=front, sections=sections)


def render_card(card: Card) -> str:
    front = yaml.safe_dump(card.front, sort_keys=False, allow_unicode=True, width=1000).strip()
    order = list(CARD_SECTIONS) + [s for s in card.sections if s not in CARD_SECTIONS]
    parts = [f"---\n{front}\n---"]
    for title in order:
        body = card.sections.get(title, "").strip()
        parts.append(f"## {title}\n\n{body or EMPTY_MARK}")
    return "\n\n".join(parts) + "\n"


def load_cards(root: Path) -> dict[str, Card]:
    cards: dict[str, Card] = {}
    d = initiatives_dir(root)
    if not d.is_dir():
        return cards
    for path in sorted(d.glob("*.md")):
        if path.name.startswith("_") or path.stem == UNCATEGORIZED:
            continue
        card = parse_card(path.stem, path.read_text(encoding="utf-8"))
        cards[card.id] = card
    return cards


def new_card(card_id: str, name: str, date_str: str) -> Card:
    return Card(
        id=card_id,
        front={
            "id": card_id,
            "name": name,
            "aliases": [],
            "status": "active",
            "period": f"{date_str[:7]} to present",
            "my_role": None,
            "kind": None,
            "competencies": [],
            "first_seen": date_str,
            "last_activity": date_str,
        },
        sections={title: "" for title in CARD_SECTIONS},
    )


# --------------------------------------------------------- open questions

def load_questions(root: Path) -> dict[str, Any]:
    path = questions_path(root)
    if not path.exists():
        return {"schema_version": "1", "next_id": 1, "questions": []}
    return json.loads(path.read_text(encoding="utf-8"))


def dump_questions(doc: dict[str, Any]) -> str:
    errors = validate_doc("open_questions.schema.json", doc)
    if errors:
        raise ValueError(f"open-questions.json schema errors: {errors[:5]}")
    return json.dumps(doc, indent=2, ensure_ascii=False) + "\n"


def _norm(text: str) -> str:
    return re.sub(r"\W+", " ", text.lower()).strip()


def add_question(doc: dict[str, Any], *, initiative: str, qtype: str, ask: str, date_str: str,
                 who_to_ask: str | None = None, follow_up_on: str | None = None) -> str:
    """Add a question unless one with the same initiative, type and wording exists (even resolved). Returns its id."""
    for q in doc["questions"]:
        if q["initiative"] == initiative and q["type"] == qtype and _norm(q["ask"]) == _norm(ask):
            return q["id"]
    qid = f"Q{doc['next_id']}"
    doc["next_id"] += 1
    q: dict[str, Any] = {
        "id": qid, "initiative": initiative, "type": qtype, "ask": ask, "status": "open", "created": date_str,
    }
    if who_to_ask:
        q["who_to_ask"] = who_to_ask
    if follow_up_on:
        q["follow_up_on"] = follow_up_on
    doc["questions"].append(q)
    return qid


def open_questions(doc: dict[str, Any]) -> list[dict[str, Any]]:
    return [q for q in doc["questions"] if q["status"] != "resolved"]


def answered_impact_lines(doc: dict[str, Any], initiative: str, date_str: str) -> list[str]:
    """Card Impact lines for metric/outcome questions resolved on this date (from an answer or gap research)."""
    lines = []
    for q in doc["questions"]:
        if q["initiative"] != initiative or q.get("resolved_on") != date_str or q["type"] not in ("metric", "outcome"):
            continue
        ev = (q.get("evidence") or [{}])[-1]
        source = ev.get("url") or ev.get("source") or "your answer"
        lines.append(f"- {date_str}: {q['answer']} ({q.get('label', 'UNVERIFIED')}; {q['id']}; {source})")
    return lines


# ---------------------------------------------------------------- answers

# `Q12:` answers a committed open question; `c-1a2b3c4d:` answers a thin cluster of a day still under review.
_ANSWER = re.compile(r"^\s*(Q\d+|c-[0-9a-f]{8})\s*:\s*(.*)$")


def load_answers(root: Path, date_str: str) -> dict[str, str]:
    """Parse inbox/answers/<date>.md: 'Q12: answer', continuation lines belong to the previous answer."""
    path = answers_path(root, date_str)
    if not path.exists():
        return {}
    answers: dict[str, list[str]] = {}
    current: str | None = None
    for line in path.read_text(encoding="utf-8").splitlines():
        m = _ANSWER.match(line)
        if m:
            current = m.group(1)
            answers[current] = [m.group(2).strip()]
        elif current and line.strip():
            answers[current].append(line.strip())
    return {k: " ".join(v).strip() for k, v in answers.items() if " ".join(v).strip()}


def record_reply(root: Path, date_str: str, text: str) -> tuple[int, int]:
    """File a review reply verbatim, by paragraph: one whose first line is `Q<n>:` or `c-<hex>:` is an answer
    (evidence, inbox/answers/), any other is a change request (direction, inbox/review/). Returns both counts."""
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    answers = [p for p in paras if _ANSWER.match(p.splitlines()[0])]
    notes = [p for p in paras if not _ANSWER.match(p.splitlines()[0])]
    for path, items in ((answers_path(root, date_str), answers), (review_notes_path(root, date_str), notes)):
        if items:
            old = path.read_text(encoding="utf-8").rstrip("\n") + "\n\n" if path.exists() else ""
            atomic_write_text(path, old + "\n\n".join(items) + "\n")
    return len(answers), len(notes)


# ------------------------------------------------------- research findings

def gaps_delta_path(root: Path, date_str: str) -> Path:
    return state_dir(root) / "deltas" / f"{date_str}.gaps.json"


def load_gap_delta(root: Path, date_str: str) -> dict[str, Any] | None:
    """state/deltas/<date>.gaps.json: what impact fill searched for the day's thin clusters, and what it verified."""
    path = gaps_delta_path(root, date_str)
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def finding_text(finding: dict[str, Any]) -> str:
    """What a gap finding may be quoted for: its verified quotes and URLs, never the paraphrased answer."""
    return "\n".join(f"{ev['quote']}\n{ev.get('url', '')}" for ev in finding["evidence"])


@dataclass(frozen=True)
class Source:
    """A citable source that is not an event: a user answer or a verified research finding."""

    text: str
    owner: str | None = None
    events: frozenset[str] = frozenset()

    def citable_by(self, cluster: dict[str, Any]) -> bool:
        """`answer:Q<n>` is open to every cluster. A cluster answer or finding belongs to its cluster, and to any
        cluster that shares an event with it, so it survives Step 2 regrouping but never leaks to unrelated work."""
        return self.owner is None or cluster.get("id") == self.owner or bool(self.events & set(cluster.get("events") or []))


def day_sources(root: Path, date_str: str) -> dict[str, Source]:
    gdoc = load_gap_delta(root, date_str) or {"clusters": []}
    researched = {r["cluster_id"]: frozenset(r["events"]) for r in gdoc["clusters"]}
    out = {f"answer:{k}": Source(t, None if k.startswith("Q") else k, researched.get(k, frozenset()))
           for k, t in load_answers(root, date_str).items()}
    for r in gdoc["clusters"]:
        for f in r["findings"]:
            out[f["id"]] = Source(finding_text(f), r["cluster_id"], frozenset(r["events"]))
    return out
