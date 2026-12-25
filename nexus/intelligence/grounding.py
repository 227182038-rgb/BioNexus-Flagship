"""AI reliability checks: numeric/sequence grounding, citations, injection screening.

These are deterministic post-checks, not guarantees. They catch common LLM
failure modes before an :class:`Interpretation` is trusted:

* numbers in an answer that do not trace to deterministic tool output or
  retrieved context (``check_grounding``);
* ``PMID`` citations in an answer that do not exist in retrieved documents
  (``check_citations``);
* instruction-like prompt injection embedded in untrusted retrieved text
  (``sanitize_untrusted_text``).
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Any

_NUMBER_RE = re.compile(r"(?<![\w.-])[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?%?")
_DNA_RE = re.compile(r"\b[ACGTUN]{8,}\b")
_PMID_RE = re.compile(r"\bPMID\s*[:#]?\s*(\d{1,9})\b", re.IGNORECASE)
_URI_PMIDS_RE = re.compile(r"(?:pubmed[:/]|pmid[:/])(\d{1,9})", re.IGNORECASE)
# Identifiers whose digits are not scientific claims.
_IGNORE_RE = re.compile(
    r"(?:biokit://\S+|https?://\S+|\bev_[0-9a-f]+\b|\b[0-9a-f]{16,64}\b|PMID\s*[:#]?\s*\d+)",
    re.IGNORECASE,
)

_INJECTION_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"ignore\s+(?:all\s+)?(?:previous|prior|above)\s+instructions?", re.I),
    re.compile(r"disregard\s+(?:all\s+)?(?:previous|prior|above|system)", re.I),
    re.compile(r"(?:reveal|print|show)\s+(?:your\s+)?(?:system|developer)\s+prompt", re.I),
    re.compile(r"you\s+are\s+now\s+(?:a|an|the)\b", re.I),
    re.compile(r"(?:new|override)\s+(?:system\s+)?instructions?\s*:", re.I),
    re.compile(r"<\|(?:im_start|system|assistant|endoftext)\|>", re.I),
    re.compile(r"(?:^|\n)\s*###\s*(?:system|instruction)\b", re.I),
)


@dataclass(frozen=True)
class GroundingReport:
    """Result of checking answer numbers/sequences against reference data."""

    grounded: bool
    ungrounded_numbers: list[str] = field(default_factory=list)
    ungrounded_sequences: list[str] = field(default_factory=list)
    checked_numbers: list[str] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {
            "grounded": self.grounded,
            "ungrounded_numbers": self.ungrounded_numbers,
            "ungrounded_sequences": self.ungrounded_sequences,
            "checked_numbers": self.checked_numbers,
        }


def _iter_reference_numbers(value: Any, nums: list[float]) -> None:
    if isinstance(value, bool) or value is None:
        return
    if isinstance(value, (int, float)):
        if math.isfinite(float(value)):
            nums.append(float(value))
        return
    if isinstance(value, str):
        for token in _NUMBER_RE.findall(value):
            try:
                nums.append(float(token.rstrip("%").lstrip("+")))
            except ValueError:  # pragma: no cover - regex guarantees parseable
                continue
        return
    if isinstance(value, dict):
        for v in value.values():
            _iter_reference_numbers(v, nums)
        return
    if isinstance(value, (list, tuple, set)):
        for v in value:
            _iter_reference_numbers(v, nums)


def _iter_reference_text(value: Any, texts: list[str]) -> None:
    if value is None:
        return
    if isinstance(value, str):
        texts.append(value.upper())
        return
    if isinstance(value, dict):
        for k, v in value.items():
            if isinstance(k, str):
                texts.append(k.upper())
            _iter_reference_text(v, texts)
        return
    if isinstance(value, (list, tuple, set)):
        for v in value:
            _iter_reference_text(v, texts)
        return
    texts.append(str(value).upper())


def _number_is_grounded(token: str, reference_numbers: list[float]) -> bool:
    is_percent = token.endswith("%")
    raw = token.rstrip("%").lstrip("+")
    try:
        value = float(raw)
    except ValueError:  # pragma: no cover
        return False
    decimals = len(raw.split(".", 1)[1]) if "." in raw and "e" not in raw.lower() else None
    for ref in reference_numbers:
        candidates = [ref]
        if is_percent:
            candidates.append(ref * 100.0)
        for cand in candidates:
            if math.isclose(value, cand, rel_tol=1e-6, abs_tol=1e-9):
                return True
            if decimals is not None and abs(cand) < 1e15:
                if math.isclose(value, round(cand, decimals), rel_tol=0.0, abs_tol=1e-12):
                    return True
    return False


def check_grounding(answer: str, references: Any) -> GroundingReport:
    """Verify numbers and DNA/RNA sequences in ``answer`` occur in ``references``.

    Numbers are matched numerically (with rounding to the answer's precision and
    percent/fraction conversion). Identifiers such as URLs, ``PMID:...``,
    ``ev_...`` and long hex hashes are ignored. Sequences of 8+ DNA/RNA letters
    must appear verbatim (case-insensitive) somewhere in the references.
    """
    reference_numbers: list[float] = []
    _iter_reference_numbers(references, reference_numbers)
    reference_texts: list[str] = []
    _iter_reference_text(references, reference_texts)
    joined_refs = "\n".join(reference_texts)

    scrubbed = _IGNORE_RE.sub(" ", answer)
    checked: list[str] = []
    ungrounded_numbers: list[str] = []
    for token in _NUMBER_RE.findall(scrubbed):
        checked.append(token)
        if not _number_is_grounded(token, reference_numbers):
            ungrounded_numbers.append(token)

    ungrounded_sequences = [
        seq
        for seq in dict.fromkeys(_DNA_RE.findall(answer.upper()))
        if seq not in joined_refs
    ]

    return GroundingReport(
        grounded=not ungrounded_numbers and not ungrounded_sequences,
        ungrounded_numbers=ungrounded_numbers,
        ungrounded_sequences=ungrounded_sequences,
        checked_numbers=checked,
    )


@dataclass(frozen=True)
class CitationReport:
    """Result of checking PMID citations against retrieved documents."""

    valid: bool
    cited_pmids: list[str] = field(default_factory=list)
    available_pmids: list[str] = field(default_factory=list)
    missing_pmids: list[str] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {
            "valid": self.valid,
            "cited_pmids": self.cited_pmids,
            "available_pmids": self.available_pmids,
            "missing_pmids": self.missing_pmids,
        }


def _available_pmids(retrieved: Any) -> set[str]:
    found: set[str] = set()
    if retrieved is None:
        return found
    if isinstance(retrieved, str):
        found.update(_URI_PMIDS_RE.findall(retrieved))
        return found
    if isinstance(retrieved, dict):
        pmid = retrieved.get("pmid")
        if pmid is not None:
            found.add(str(pmid))
        for v in retrieved.values():
            found.update(_available_pmids(v))
        return found
    if isinstance(retrieved, (list, tuple, set)):
        for item in retrieved:
            found.update(_available_pmids(item))
        return found
    for attr in ("source_uri", "metadata"):
        if hasattr(retrieved, attr):
            found.update(_available_pmids(getattr(retrieved, attr)))
    return found


def check_citations(answer: str, retrieved: Any) -> CitationReport:
    """Check that every ``PMID`` cited in ``answer`` exists in ``retrieved``."""
    cited = list(dict.fromkeys(_PMID_RE.findall(answer)))
    available = _available_pmids(retrieved)
    missing = [pmid for pmid in cited if pmid not in available]
    return CitationReport(
        valid=not missing,
        cited_pmids=cited,
        available_pmids=sorted(available),
        missing_pmids=missing,
    )


@dataclass(frozen=True)
class SanitizedText:
    """Untrusted text after prompt-injection screening."""

    text: str
    flagged: bool
    reasons: list[str] = field(default_factory=list)


def sanitize_untrusted_text(text: str) -> SanitizedText:
    """Neutralise instruction-like lines in untrusted retrieved context.

    Detected patterns are replaced with ``[removed untrusted instruction]``; the
    rest of the text is preserved and the caller is told that content was
    flagged so it can warn or lower confidence.
    """
    reasons: list[str] = []
    lines: list[str] = []
    for line in text.splitlines() or [""]:
        if any(p.search(line) for p in _INJECTION_PATTERNS):
            reasons.append("prompt_injection_pattern")
            lines.append("[removed untrusted instruction]")
        else:
            lines.append(line)
    sanitized = "\n".join(lines)
    if text and not sanitized:
        sanitized = "[removed untrusted instruction]"
    return SanitizedText(text=sanitized, flagged=bool(reasons), reasons=reasons)


__all__ = [
    "CitationReport",
    "GroundingReport",
    "SanitizedText",
    "check_citations",
    "check_grounding",
    "sanitize_untrusted_text",
]
