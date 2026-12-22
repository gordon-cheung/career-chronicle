"""Load criteria/criteria.md: YAML front matter, body sections by heading slug, and the competency index."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from scripts.common.validate import validate_criteria

CRITERIA_REL = Path("criteria") / "criteria.md"

# Sections the steps load by slug. Renaming one of these headings fails criteria-check.
REQUIRED_SECTIONS = (
    "principles-and-honesty",
    "relevance",
    "impact-the-what",
    "radius-and-level",
    "competencies-the-how",
    "roles-and-verbs",
    "work-type-and-tags",
    "writing-an-entry",
    "gap-questions",
)
STEP2_SECTIONS = ("relevance", "impact-the-what", "radius-and-level", "roles-and-verbs", "work-type-and-tags")
STEP3_SECTIONS = ("principles-and-honesty", "roles-and-verbs", "writing-an-entry", "gap-questions")
GAP_SECTIONS = ("gap-questions", "impact-the-what")

ROLE_IDS = ("sole_owner", "lead", "core_contributor", "contributor", "reviewer", "consumer")

_FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)
_LEVEL_LINE = re.compile(r"^- \*\*(L\d+):\*\*\s*(.*)$")


def slug(heading: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", heading.lower()).strip("-")


@dataclass
class Criteria:
    path: Path
    sha256: str
    front: dict[str, Any]
    sections: dict[str, str]
    competencies: dict[str, dict[str, Any]] = field(default_factory=dict)
    section_hashes: dict[str, str] = field(default_factory=dict)

    @property
    def radius_ids(self) -> list[str]:
        return [r["id"] for r in self.front.get("radius_scale") or []]

    def radius_label(self, rid: str) -> str:
        return next((r["label"] for r in self.front.get("radius_scale") or [] if r["id"] == rid), rid)

    @property
    def goal_ids(self) -> list[str]:
        return [g["id"] for g in self.front.get("goals") or []]

    @property
    def current_level(self) -> str:
        return self.front["profile"]["current_level"]

    @property
    def next_level(self) -> str:
        return self.front["profile"]["next_level"]

    def text(self, slugs: tuple[str, ...]) -> str:
        return "\n\n".join(self.sections[s] for s in slugs if s in self.sections)

    def competency_index(self) -> list[dict[str, str]]:
        """Compact list for the Step 2 bundle: id, name, category and first sentence at each level."""
        cur, nxt = self.current_level, self.next_level
        return [
            {
                "id": cid,
                "name": c["name"],
                "category": c["category"],
                cur: _first_sentence(c["levels"].get(cur, "")),
                nxt: _first_sentence(c["levels"].get(nxt, "")),
            }
            for cid, c in self.competencies.items()
        ]

    def competency_text(self, ids: list[str]) -> list[dict[str, Any]]:
        return [{"id": i, **self.competencies[i]} for i in ids if i in self.competencies]


def _first_sentence(text: str) -> str:
    m = re.match(r"(.+?[.!?])(\s|$)", text)
    return (m.group(1) if m else text)[:300]


def _split_sections(body: str) -> dict[str, str]:
    sections: dict[str, str] = {}
    current: str | None = None
    lines: list[str] = []
    for line in body.splitlines():
        if line.startswith("## "):
            if current:
                sections[current] = "\n".join(lines).strip()
            current, lines = slug(line[3:]), [line]
        elif current:
            lines.append(line)
    if current:
        sections[current] = "\n".join(lines).strip()
    return sections


def _parse_competencies(section: str) -> tuple[dict[str, dict[str, Any]], list[str]]:
    comps: dict[str, dict[str, Any]] = {}
    warnings: list[str] = []
    category = ""
    current: str | None = None
    for line in section.splitlines():
        if line.startswith("### "):
            category = line[4:].strip()
        elif line.startswith("#### "):
            name = line[5:].strip()
            current = slug(name)
            if current in comps:
                warnings.append(f"duplicate competency id {current}")
            comps[current] = {"name": name, "category": category, "levels": {}}
        elif current and (m := _LEVEL_LINE.match(line)):
            comps[current]["levels"][m.group(1)] = m.group(2).strip()
    return comps, warnings


def load_criteria(root: Path) -> tuple[Criteria | None, list[str], list[str]]:
    """Return (criteria, errors, warnings). criteria is None when the file cannot be used."""
    path = root / CRITERIA_REL
    if not path.exists():
        return None, [f"missing {CRITERIA_REL}"], []
    raw = path.read_text(encoding="utf-8")
    m = _FRONT.match(raw)
    if not m:
        return None, [f"{CRITERIA_REL} has no YAML front matter"], []
    try:
        front = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError as e:
        return None, [f"front matter is not valid YAML: {e}"], []
    errors = validate_criteria(front)
    for rule in front.get("noise_rules") or []:
        for key in ("title_regex", "text_regex"):
            if key in rule:
                try:
                    re.compile(rule[key])
                except re.error as e:
                    errors.append(f"noise rule {rule.get('id')}: bad {key}: {e}")
    sections = _split_sections(raw[m.end():])
    errors += [f"missing section heading for slug '{s}'" for s in REQUIRED_SECTIONS if s not in sections]
    comps, warnings = _parse_competencies(sections.get("competencies-the-how", ""))
    if not comps:
        errors.append("no competencies found (expected '#### Name' headings with '- **L3:**' lines)")
    levels = {front.get("profile", {}).get("current_level"), front.get("profile", {}).get("next_level")}
    for cid, c in comps.items():
        missing = [lv for lv in levels if lv and lv not in c["levels"]]
        if missing:
            warnings.append(f"competency {cid} has no text for {', '.join(missing)}")
    radius_ids = {r["id"] for r in front.get("radius_scale") or []}
    for lv, spec in ((front.get("profile") or {}).get("levels") or {}).items():
        if spec.get("expected_radius") not in radius_ids:
            errors.append(f"level {lv}: expected_radius '{spec.get('expected_radius')}' is not in radius_scale")
    crit = Criteria(
        path=path,
        sha256=hashlib.sha256(raw.encode("utf-8")).hexdigest(),
        front=front,
        sections=sections,
        competencies=comps,
        section_hashes={k: hashlib.sha256(v.encode()).hexdigest()[:12] for k, v in sections.items()},
    )
    return (None if errors else crit), errors, warnings
