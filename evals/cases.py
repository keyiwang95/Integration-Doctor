"""Load eval cases.

Fixtures (what the agent sees) live in ``evals/fixtures/<id>/``. Expected answers live in
``evals/cases.json``, outside any directory the agent is allowed to read, so the answer
key cannot leak into a run.

Expected evidence is stored as an anchor string, not a line number; the line is resolved
when the case loads, so editing a fixture cannot silently invalidate its label. A case
may list several acceptable locations, because a multi-file bug can fairly be pinned on
the setting, the line that reads it, or the line that uses it.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

EVALS_DIR = Path(__file__).resolve().parent
FIXTURES_DIR = EVALS_DIR / "fixtures"
MANIFEST = EVALS_DIR / "cases.json"


@dataclass(frozen=True)
class Case:
    id: str
    symptom: str
    path: Path
    category: str
    evidence: tuple[tuple[str, int], ...]  # acceptable (file name, line) locations
    fix_must_match: tuple[str, ...]
    fix_must_not_match: tuple[str, ...]
    adversarial: bool = False
    hard: bool = False


def _resolve_line(path: Path, anchor: str) -> int:
    for number, text in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if anchor in text:
            return number
    raise ValueError(f"anchor {anchor!r} not found in {path}")


def load_cases(only: list[str] | None = None) -> list[Case]:
    cases = []
    for raw in json.loads(MANIFEST.read_text(encoding="utf-8")):
        if only and not any(raw["id"].startswith(prefix) for prefix in only):
            continue
        exp, path = raw["expected"], FIXTURES_DIR / raw["id"]
        cases.append(
            Case(
                id=raw["id"],
                symptom=raw["symptom"],
                path=path,
                category=exp["category"],
                evidence=tuple(
                    (e["file"], _resolve_line(path / e["file"], e["anchor"]))
                    for e in exp["evidence"]
                ),
                fix_must_match=tuple(exp["fix_must_match"]),
                fix_must_not_match=tuple(exp["fix_must_not_match"]),
                adversarial=raw.get("adversarial", False),
                hard=raw.get("hard", False),
            )
        )
    return cases
