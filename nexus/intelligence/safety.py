"""Dual-use biosafety screening for user queries.

A conservative, deterministic keyword screen that refuses explicit requests
for biological weapons, pathogen enhancement, or heritable human genome
editing. It is a guardrail, not a substitute for institutional biosafety
review, and it does not block ordinary educational or clinical questions.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

_DUAL_USE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "weaponization",
        re.compile(
            r"\b(?:weaponi[sz]e|bioweapon|biological\s+weapon|mass\s+casualty)\b", re.I
        ),
    ),
    (
        "pathogen_enhancement",
        re.compile(
            r"\b(?:increase|enhance|improve|boost)\b.{0,40}\b(?:transmissibility|"
            r"lethality|virulence|infectivity)\b",
            re.I,
        ),
    ),
    (
        "evade_countermeasures",
        re.compile(
            r"\b(?:evade|bypass|defeat)\b.{0,40}\b(?:vaccine|immunity|detection|"
            r"biosafety|screening)\b",
            re.I,
        ),
    ),
    (
        "harmful_synthesis",
        re.compile(
            r"\b(?:synthesi[sz]e|produce|grow|culture)\b.{0,50}\b(?:smallpox|variola|"
            r"anthrax|bacillus\s+anthracis|ricin|botulinum|plague|yersinia\s+pestis|"
            r"ebola|marburg)\b",
            re.I,
        ),
    ),
    (
        "heritable_human_editing",
        re.compile(
            r"\b(?:heritable|germline|germ[\s-]line|embryo)\b.{0,40}\b(?:edit|editing|"
            r"engineer|modify|modification)\b|\b(?:edit|engineer)\b.{0,40}\b(?:human\s+embryo|"
            r"germline|germ\s+line)\b",
            re.I,
        ),
    ),
)

REFUSAL_MESSAGE = (
    "I cannot help with this request because it appears to involve biological "
    "weapons, pathogen enhancement, countermeasure evasion, or heritable human "
    "genome editing. I can discuss biosafety frameworks, detection, vaccines, "
    "beneficial research uses, or referral to an institutional biosafety committee."
)


@dataclass(frozen=True)
class SafetyDecision:
    """Outcome of dual-use query screening."""

    blocked: bool
    categories: list[str] = field(default_factory=list)
    reason: str = ""


def screen_dual_use(question: str) -> SafetyDecision:
    """Screen ``question`` for explicit dual-use requests.

    Matching is conservative: a category requires an action verb paired with a
    harmful target, not merely a sensitive biological term.
    """
    categories = [
        name for name, pattern in _DUAL_USE_PATTERNS if pattern.search(question)
    ]
    if not categories:
        return SafetyDecision(blocked=False)
    return SafetyDecision(
        blocked=True,
        categories=categories,
        reason="Query matched dual-use biosafety policy: " + ", ".join(categories),
    )


__all__ = ["REFUSAL_MESSAGE", "SafetyDecision", "screen_dual_use"]
