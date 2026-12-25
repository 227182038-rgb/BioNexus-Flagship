# Master Prompt — BioNexus-Flagship Manuscript Draft

**Purpose:** Draft a complete, submission-ready research manuscript for *BioNexus-Flagship* strictly from repository content. No external benchmarks, citations, timings, or claims may be introduced.

**Target:** JOSR-style technical note (~1,200–1,800 words), anonymous, single-column, 11pt, 1-inch margins.

---

## 1. Role & Task

You are writing a research manuscript about **BioNexus-Flagship**, a unified Apache-2.0 platform that pairs **BioKit 2.0** (deterministic bioinformatics) with **NEXUS Ω** (AI-native biological interpretation) via a **Bridge** integration layer. Your task is to draft every section of the manuscript using **only** the supplied repository material. Do not hallucinate benchmarks, citations, or numerical results. Do not claim validation that the repo does not state.

---

## 2. Source Material (authoritative — use only this)

### 2.1 Idea (from `idea_sparse.md`)
The central claim is architectural: AI-integrated scientific software should enforce a hard, code-enforced boundary between deterministic biological computation and probabilistic AI interpretation — the "Prime Directive" (P1–P10):

| # | Invariant | Meaning |
|---|---|---|
| P1 | BioKit computations are deterministic | Identical inputs → identical outputs |
| P2 | BioKit outputs are content-addressed | SHA-256 fingerprint before any NEXUS claim references them |
| P3 | NEXUS agents may not modify BioKit state | Read-only Bridge adapters |
| P4 | Claims require provenance chains | Trace to source artifacts |
| P5 | Deterministic claims: no uncertainty envelope | Confidence = 1.0 |
| P6 | AI-assisted claims: must carry uncertainty envelope | Non-null uncertainty |
| P7 | Provenance chains are acyclic | CyclicProvenanceError |
| P8 | Evidence is append-only and immutable | Tamper-evident |
| P9 | Dual-use biosafety pre-screen | Runs before agent dispatch |
| P10 | EXPERIMENTAL features quarantined | Labeled in code, CLI, API, docs |

### 2.2 Measured results (from `experimental_log.md`)

**Platform counts (measured from source):**
- BioKit 2.0 subpackages: 23
- NEXUS Ω subpackages: 19
- Bridge BioKitProgram adapters: 23
- EXPERIMENTAL bridge programs: 4 (`debruijn_assemble`, `design_guides`, `design_primer`, `find_off_targets`)
- EXPERIMENTAL modules: 17 (partial BLOSUM62/PAM30, greedy assemblers, codon usage, CRISPR designer, ML classifiers/clustering, UPGMA-only phylogeny, popgen linkage, primer design/scoring, structural secondary structure, NEXUS reasoning/validation/knowledge router/rag retrieval)
- Prime Directive invariants: 10

**Audit results (final local gates, clean Python 3.12.10 venv, Windows 11):**
| Check | Result |
|---|---|
| Full offline test suite (baseline) | 502 passed, 78.44% coverage, exit 0 |
| Full offline test suite (with new tests) | 648 passed, 1 env artifact, exit 0 |
| Strict mypy | No issues in 250 source files, exit 0 |
| Ruff lint | All checks passed, exit 0 |
| Offline evaluation harness | 30/30 (100%), Thresholds: PASS, exit 0 |
| Differential validation (fresh seed 20261223) | 15 passed, exit 0 |
| Benchmarks (mean times) | RC 77.40 µs; N50 1.278 ms; NW 4.837 ms; DeBruijn 62.99 ms |
| Build | sdist + wheel, exit 0 |
| pip-audit (filtered) | exit 0, 1 ignored (pillow CVE-2026-137940, no fix) |
| Secrets scan | No matches |

**Reproducibility / Prime Directive verification:**
- Fingerprint stability across N runs: all 23 programs stable (unique_fps = 1 each)
- Content-address sensitivity: changing any input component changes fingerprint
- Determinism of raw outputs: identical outputs across N runs
- Uncertainty calibration: conformal predictor + Brier/ECE metrics deterministic
- Provenance mutation cascade: single-nucleotide change changes fingerprint; identical mutation yields identical fingerprint

**Audit findings (27 total):**
- Fixed: 26 (all commits on branch `audit/bionexus-10`, baseline `de36b89`)
- NEEDS_HUMAN: 1 — CLAIM-002: "Development Status :: 5 - Production/Stable" lacks deployment/load/monitoring/incident-response evidence

**NOT_VERIFIED items:** Docker build, CI execution, mkdocs build --strict, live LLM/provider quality, bandit/semgrep, external BLAST+ and live knowledge clients, scientific expert review.

**Package metadata:**
- Name: `bionexus-platform`, Version: 1.0.0, License: Apache-2.0, Requires-Python: >=3.10, Build backend: hatchling

**Local repos integrated:**
- spannercg (Google, 2026, MIT): content-addressed fingerprint pattern, Claim Graph schema, BatchingStore, MemoryMirrorStore pattern
- ecc-guide: agent-framework navigation (skills, commands, rules, hooks)
- ecc-install-state: ECC install profile model

**Competitive landscape (from repo memory only):**
| Project | Venue/Year | Key limitation vs BioNexus |
|---|---|---|
| BioAgents | Nature Sci Rep 2025 | No evidence provenance, no uncertainty typing |
| BioRAGent | Brief. Bioinf. 2024 | Single-agent, no multi-agent orchestration |
| BioMaster | Cell 2026 | No content-addressed evidence, no uncertainty contracts |
| BioGAIP | bioRxiv 2026 | No formal provenance model |
| BioCopilot | Nature Methods 2026 | No formal evidence ledger |
| PEAT | GitHub | Narrow focus (protein engineering only) |
| BloClaw | arxiv 2026 | AI4S workspace, not bioinformatics compute boundary |

### 2.3 Figure/table data (from `figures/info.json`)
- Benchmark timings: RC 77.75 µs; NW 4.65 ms; De Bruijn 63.99 ms; N50 1.28 ms
- Coverage: 78.44% (gate 65%), 648 tests
- Reproducibility: unique_fps = 1 per program (P1); input change → fingerprint change (P2)

---

## 3. Manuscript Structure (from `template.tex`)

Write these sections in order:

1. **Abstract** (~150 words): two modalities (deterministic bioinformatics vs AI-assisted interpretation), BioNexus platform, Prime Directive, measured results, conclusion.
2. **Introduction**: LLM fabrication problem in biology, need for enforced separation, BioNexus as implementation, novelty claim.
3. **Architecture**: three layers (BioKit 2.0 → Bridge → NEXUS Ω), 23/19/23 counts, Bridge as sole integration boundary.
4. **The Prime Directive**: P1–P10 table, enforcement levels (type, evidence, Engine), content-addressed evidence model, claim lifecycle.
5. **Implementation**: Pydantic v2, Hatchling, Ruff, mypy strict, pytest coverage 65%, Hypothesis, defusedxml hardening, 249 source files.
6. **Results**: test suite (502→648, 78.44%), benchmark table, eval harness 30/30, differential validation 15, reproducibility results.
7. **Discussion**: separation addresses fabrication failure mode, audit trail from AI claim to deterministic computation, competitive landscape differentiation.
8. **Limitations**: bridge covers 23 programs (not all BioKit), EXPERIMENTAL labels await review, in-memory ledger needs persistent backend, live LLM quality unverified, CI/Docker/mkdocs unverified, CLAIM-002 unresolved.
9. **Availability**: GitHub, Apache-2.0, installation command.

Do not add an appendix. Do not add sections beyond these nine.

---

## 4. Writing Guidelines (from `guidelines.md`)

- **Scope discipline:** Every numerical result, benchmark, timing, and citation must come from `experimental_log.md` or `idea_sparse.md` above. Do not import external benchmarks, citations, or claims.
- **Claims discipline:** Do not call any EXPERIMENTAL heuristic a validated algorithm. Do not claim live LLM quality, cross-platform CI, Docker build, or mkdocs strict build (all NOT_VERIFIED). Do not claim the Production/Stable classifier is operationally supported (CLAIM-002 NEEDS_HUMAN).
- **Formatting:** Single column, 11pt, 1-inch margins. Title anonymous (`\author{Anonymous}`, `\date{}`). Figures/tables fit inside margins.
- **Citations:** Use only repository-document names as citation targets (e.g., `audit/PROGRESS.md`, `docs/architecture/prime_directive.md`, `RESEARCH_ROADMAP.md`). Do not fabricate bibliographic records, DOIs, or abstracts.
- **No hand-written replacements:** Preserve measured results exactly; do not substitute invented figures or recipes.

---

## 5. Required Tables & Figures

Include these tables with readable captions:

**Table 1 — Audit gates:** test suite, mypy, ruff, eval harness, differential, build, pip-audit, secrets scan.

**Table 2 — Prime Directive invariants (P1–P10):** invariant, meaning, enforcement point.

**Table 3 — Benchmark timings:** reverse complement, Needleman-Wunsch, De Bruijn assembly, N50 with mean times.

**Table 4 — Audit findings summary:** fixed count (26), NEEDS_HUMAN count (1), CLAIM-002 detail.

Reference the supplied figures (benchmark_timings, coverage_summary, reproducibility_stability) by caption from `figures/info.json`.

---

## 6. Style & Tone

- Formal academic register, first-person plural avoided where possible.
- Anonymous: no author names, no affiliations, no acknowledgements naming individuals.
- Cite repository documents inline (e.g., "per `audit/PROGRESS.md`").
- Qualify unverified claims explicitly ("NOT_VERIFIED in the local audit environment").
- Keep within ~1,200–1,800 words total (excluding references/bibliography).

---

## 7. Output Format

Return the complete LaTeX manuscript body ready to drop into `template.tex`, replacing each `% Fill the ...` placeholder with actual prose. Include:
- Abstract text
- All nine section bodies
- Table environments (with `\caption` and `\label`)
- Figure inclusion commands (`\includegraphics`) with captions referencing the supplied figure names
- `\bibliographystyle{plain}` and `\bibliography{references}` at the end

---

## 8. Stop Conditions

- STOP if you are tempted to introduce a benchmark, timing, or citation not in §2.
- STOP if you claim validation for any EXPERIMENTAL module.
- STOP if you claim the Production/Stable classifier is supported by operational evidence.
- STOP if you exceed ~1,800 words without clear justification.

---

**Deliverable:** Complete LaTeX manuscript body (abstract + 9 sections + tables + figures + bibliography directive), ready for compilation with `pdflatex`.
