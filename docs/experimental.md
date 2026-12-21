# EXPERIMENTAL Features

Features marked **EXPERIMENTAL** are implemented and deterministic, but their
scientific validity, parameterisation, or completeness has **not** been
established against an independent reference or published benchmark. They are
usable for exploration and must not be treated as validated scientific
instruments without expert review.

The machine-readable registry lives in `biokit/experimental.py`.

## EXPERIMENTAL bridge programs

The `bionexus programs` command shows the status of every registered program;
`bionexus run` prints a warning when an EXPERIMENTAL program runs and the
`POST /api/biokit` response includes `"experimental": true`.

| Program | Reason |
| --- | --- |
| `design_primer` | Primer score, GC clamp and hairpin/self-complementarity checks are heuristics. |
| `design_guides` | Guide score is an ad hoc GC/TTTT heuristic. |
| `find_off_targets` | Off-target search uses Hamming distance only. |
| `debruijn_assemble` | Greedy De Bruijn assembler; no reference-genome validation. |

## EXPERIMENTAL modules

| Module | Reason |
| --- | --- |
| `biokit.alignment.scoring` | BLOSUM62/PAM30 are partial matrices; scores not validated against full matrices. |
| `biokit.assembly.debruijn` | Greedy De Bruijn assembler heuristic. |
| `biokit.assembly.olc` | Greedy overlap-layout-consensus heuristic. |
| `biokit.codon.usage` | CAI is self-referential (no reference codon set); RSCU/counts descriptive. |
| `biokit.crispr.designer` | Ad hoc guide score; Hamming-only off-target search. |
| `biokit.machine_learning` | Simplified classifiers/clustering/splitters/metrics; no homology-aware splits. |
| `biokit.phylogeny.newick` | Simple-tree Newick parser/writer only. |
| `biokit.phylogeny.rf_distance` | Basic clade comparison only. |
| `biokit.phylogeny.upgma` | UPGMA only; no neighbor-joining, JC69 or bootstrap. |
| `biokit.popgen.linkage` | LD D'/r² composite estimate not validated against a reference. |
| `biokit.primer.designer` | Depends on experimental primer scoring. |
| `biokit.primer.scoring` | Score/hairpin/GC-clamp heuristics lack independent validation. |
| `biokit.structural.secondary` | Secondary-structure fractions use phi/psi heuristics. |
| `nexus.intelligence.reasoning` | Default mechanistic alternatives are templates. |
| `nexus.intelligence.validation` | Contradiction detection is a substring heuristic. |
| `nexus.knowledge.router` | Query intent classification is regex-based. |
| `nexus.rag.retrieval` | Lexical retrieval without an IR quality benchmark. |

Independent validation status and human-review questions are tracked in
`audit/SCIENTIFIC_VALIDATION.md` and `audit/HUMAN_REVIEW.md`.
