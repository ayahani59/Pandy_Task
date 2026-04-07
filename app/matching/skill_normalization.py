"""Skill normalization utilities."""

from __future__ import annotations

from typing import Iterable, List


ALIASES = {
    "js": "JavaScript",
    "javascript": "JavaScript",
    "ts": "TypeScript",
    "typescript": "TypeScript",
    "reactjs": "React",
    "react.js": "React",
    "node": "Node.js",
    "nodejs": "Node.js",
    "testing": "Testing Library",
    "rtl": "Testing Library",
    "a11y": "Accessibility",
    "css": "CSS",
    "html": "HTML",
}


def normalize_skill(skill: str) -> str:
    """Normalize one skill token into canonical title case."""
    if not isinstance(skill, str):
        return ""
    token = " ".join(skill.strip().split())
    if not token:
        return ""
    lowered = token.lower()
    if lowered in ALIASES:
        return ALIASES[lowered]
    if "." in token:
        # Keep common dotted forms as-is except aliases.
        return token
    return token.title()


def normalize_skills(skills: Iterable[str] | None) -> List[str]:
    """Normalize and dedupe while preserving deterministic order."""
    if not skills:
        return []
    out: List[str] = []
    seen = set()
    for raw in skills:
        normalized = normalize_skill(raw)
        if not normalized or normalized in seen:
            continue
        seen.add(normalized)
        out.append(normalized)
    return out

