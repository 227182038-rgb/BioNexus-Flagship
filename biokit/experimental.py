"""Registry of EXPERIMENTAL features.

Features listed here are implemented and deterministic, but their scientific
validity, parameterisation, or completeness has **not** been established
against an independent reference or published benchmark. They remain usable for
exploration and must be labelled ``EXPERIMENTAL`` in code, CLI, API and docs.

Nothing in this module changes computation; it only records honest status.
"""

from __future__ import annotations

#: Bridge program names whose scientific scoring/behaviour is EXPERIMENTAL.
EXPERIMENTAL_PROGRAMS: frozenset[str] = frozenset(
    {
        "debruijn_assemble",
        "design_guides",
        "design_primer",
        "find_off_targets",
    }
)

#: Module dotted paths labelled EXPERIMENTAL, with a short reason.
EXPERIMENTAL_MODULES: dict[str, str] = {
    "biokit.alignment.scoring": (
        "BLOSUM62/PAM30 are partial matrices; scores are not validated against full matrices"
    ),
    "biokit.assembly.debruijn": "greedy De Bruijn assembler is heuristic; no reference-genome validation",
    "biokit.assembly.olc": "greedy overlap-layout-consensus assembler is heuristic",
    "biokit.codon.usage": "CAI has no reference codon set; RSCU/counts are descriptive only",
    "biokit.crispr.designer": (
        "guide score is an ad hoc heuristic; off-target search is Hamming-only"
    ),
    "biokit.machine_learning": (
        "simplified classifiers/clustering/splitters/metrics; no homology-aware split validation"
    ),
    "biokit.phylogeny.newick": "Newick parser/writer handles simple trees only",
    "biokit.phylogeny.rf_distance": "RF distance covers basic clade comparison only",
    "biokit.phylogeny.upgma": "UPGMA only; no neighbor-joining, JC69 or bootstrap support",
    "biokit.popgen.linkage": "LD D'/r^2 composite estimate is not validated against a reference",
    "biokit.primer.designer": "sliding-window design depends on experimental primer scoring",
    "biokit.primer.scoring": "primer score/hairpin/GC-clamp heuristics lack independent validation",
    "biokit.structural.secondary": "secondary-structure fractions use phi/psi heuristics",
    "nexus.intelligence.reasoning": "mechanistic alternatives are template defaults",
    "nexus.intelligence.validation": "contradiction detection is a substring heuristic",
    "nexus.knowledge.router": "query intent classification is regex-based",
    "nexus.rag.retrieval": "lexical TF-IDF retrieval without an IR quality benchmark",
}


def is_experimental_program(name: str) -> bool:
    """Return ``True`` when ``name`` is an EXPERIMENTAL bridge program."""
    return name in EXPERIMENTAL_PROGRAMS


__all__ = [
    "EXPERIMENTAL_MODULES",
    "EXPERIMENTAL_PROGRAMS",
    "is_experimental_program",
]
