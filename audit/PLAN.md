# Audit Plan — BioNexus 10/10

Baseline: `de36b89` on branch `audit/bionexus-10`, annotated tag `audit-baseline`.
Project root: `D:\BioNexus-Flagship\bionexus` (the parent directory is not a Git
repository with commits; this nested-repository layout is itself recorded as
baseline friction).

Status: Phases 0–3 are complete. Phase 4 independent verification is pending;
the branch is left unpushed for human review.

Priority order was severity, then exploitability, then scientific impact. Each
finding was fixed on its own commit with the finding ID. Failing tests and
pre-fix outputs are preserved under `audit/baseline/` or `audit/verification/`.

The authoritative source of truth is `audit/ledger.json`; all generated
`audit/*.md` reports come from `scripts/generate_audit_reports.py`.

## Findings and acceptance checks

| ID | Severity | Status | Commit | Finding | Acceptance check |
| --- | --- | --- | --- | --- | --- |
| SEC-001 | Critical | fixed | `6760eaa` | `/api/biokit` passes user-supplied paths directly to FASTA/GFF3/BED/BLAST parsers, allowing arbitrary host file reads. | `tests/nexus/test_api_biokit_path_safety.py` proves external, traversal, and wrong-extension paths return 400 while in-root files and inline text succeed. |
| SEC-002 | Medium | fixed | `27838b0` | BLAST/PubMed XML use `xml.etree.ElementTree` without entity restrictions. | `tests/unit/test_xml_hardening.py` proves entity declarations and external references are rejected while benign NCBI DOCTYPEs and normal XML parse. |
| SEC-003 | Medium | fixed | `1280ee2` | Rate-limiter eviction can delete the identity currently being checked, resetting its window and bypassing the limit. | `tests/nexus/test_rate_limiter_eviction.py::test_checked_identity_is_never_evicted_by_its_own_check` proves 10 checks under limit 2 yield exactly 2 allows. |
| SEC-004 | Medium | fixed | `dc4195c` | API request fields (`question`, `claim`, `content`, `q`, `limit`, report questions) and bodies are unbounded. | `tests/nexus/test_api_request_limits.py` proves oversized fields return 422 and oversized bodies return 413. |
| SEC-005 | Medium | fixed | `4e59a0d` | `glm` extra resolves PyJWT 2.8.0, which `pip-audit` flags with 19 advisories (including auth bypass classes). | Clean install with `.[glm]` plus `pip-audit` reports no PyJWT vulnerability; the GLM provider uses a direct `httpx` client. |
| API-001 | Medium | fixed | `730f126` | `/api/report` swallows every per-question exception and returns HTTP 200 with missing sections. | `tests/nexus/test_report_errors.py` proves provider failure returns 502 and unknown failure returns 500, not 200. |
| SCI-001 | High | fixed | `b8b2702` | Reverse-strand ORF `start`/`end` are reverse-complement coordinates, not forward-genome coordinates. | `tests/unit/test_orf.py` proves a minus ORF maps to the original sequence interval and its nucleotide sequence is still the gene-oriented ORF. |
| SCI-002 | High | fixed | `2ef795c` | `rmsd`/`kabsch_rmsd` pair atoms by iteration order instead of model/chain/residue/insertion/atom identity. | `tests/unit/test_structural.py` proves reversed atom order gives RMSD 0 and mismatched identities raise `StructuralError`. |
| SCI-003 | High | fixed | `79ca628` | `tm_nearest_neighbor` mixes initiation tables and applies a Tm-level salt term, producing 9–12 °C bias against SantaLucia 1998. | `tests/unit/test_primer.py` differential test against Biopython `Tm_NN(DNA_NN3, saltcorr=5)` is ≤0.02 °C for multiple sequences. |
| SCI-004 | High | fixed | `db28b22` | `weir_cockerham_fst` computes only the first sorted allele; multiallelic F_ST changes when labels are renamed. | `tests/unit/test_popgen.py` proves allele-label invariance and agreement with an independent multi-allele formula; biallelic regression unchanged. |
| COMPAT-001 | Medium | fixed | `daa6218` | Python 3.10 is claimed but `enum.StrEnum` requires 3.11. | `mypy nexus bridge biokit evals` (python_version=3.10) exits 0; enum definitions avoid 3.11-only `StrEnum`. |
| TEST-001 | Medium | fixed | `8c905a9` | Normalization tests were stale and not collected by default. | `pytest nexus/normalization/tests` reports 19 passed. |
| TYPE-001 | Medium | fixed | `5b2de67` (+`29d2f6f`) | Strict mypy gate fails with 54 errors. | `mypy nexus bridge biokit evals` exits 0 under strict config. |
| LINT-001 | Low | fixed | `826b38d` | `ruff check .` reports 155 errors, mostly from vendored `.agents` and audit scripts. | `ruff check .` exits 0 with explicit excludes for vendored tooling/evidence. |
| DOC-001 | Low | fixed | `eaf1f31` (+`6929b59`, `8d05a71`, `67095e7`) | Docs advertise nonexistent CLI commands and a broken REST example. | `scripts/verify_docs_examples.py` exits 0; CLI tests pass; documented commands match the installed CLI. |
| EXP-001 | Medium | fixed | `76ef8d6` | Unvalidated heuristics were not labelled EXPERIMENTAL. | `tests/nexus/test_experimental_labels.py` proves registry, CLI, API, and docs labels are consistent (17 modules, 4 bridge programs). |
| PROV-001 | Medium | fixed | `b1654c5` | No provenance manifests or deterministic replay. | `tests/nexus/test_provenance.py` proves manifest fields, deterministic replay hashes, and tamper/forged fingerprint detection. |
| AI-001 | High | fixed | `f960d7e` | Missing AI grounding, citation, injection, dual-use, and provider error checks. | `tests/nexus/test_ai_reliability.py` proves grounding, citation, injection, dual-use refusal, and provider error mapping. |
| SCI-005 | High | fixed | `5417359` | Scientific routines lacked independent differential validation with fresh seeds. | `BIONEXUS_AUDIT_SEED=<fresh> pytest tests/differential --no-cov -q` reports 15 passed against Biopython/SciPy/brute-force references. |
| VAL-001 | Medium | fixed | `b634987` | BLAST parsers lacked golden tabular/XML tests. | `tests/unit/test_blast.py` reports 9 passed including multi-HSP tabular and XML golden cases. |
| EVAL-001 | High | fixed | `c6592e5` | No offline evaluation harness with versioned dataset, checksums, JSON metrics, and thresholds. | `python -m evals.run_eval --no-write` reports 30/30 and `Thresholds: PASS`; harness tests pass. |
| PKG-001 | Medium | fixed | `9e8053c` | Dockerfile packages/entrypoint, citation metadata, and project URLs were inconsistent. | `python -m build` produces sdist and wheel at final HEAD; Docker build remains NOT_VERIFIED locally. |
| CI-001 | Medium | fixed | `b9eceaa` | CI lacked honest OS/Python matrix and complete quality gates. | `.github/workflows/ci.yml` parses and defines 3 OS × 4 Python with lint/types/tests/security/benchmark/build gates; workflow not executed locally. |
| SCI-006 | Medium | fixed | `b47975e` | XML hardening rejected benign NCBI DOCTYPE declarations. | `tests/unit/test_xml_hardening.py` proves benign DOCTYPEs parse while entities/external refs are rejected. |
| CLAIM-001 | Low | fixed | `86751ab` | README/CHANGELOG/project metadata disagree with measured state. | Full suite reports 502 passed / 78.44% coverage; badges, URLs, CHANGELOG, and paper match measurements. |
| CLAIM-002 | Medium | needs_human | — | `Development Status :: 5 - Production/Stable` is not supported by deployment, load, monitoring, or incident-response evidence. | `NEEDS_HUMAN`: owner must either supply operational evidence or downgrade the classifier (HR-002). |
| CLAIM-003 | Medium | fixed | `dee2292` | Module/program counts and completeness claims exceed measured coverage. | Counts verify as 23 BioKit subpackages, 19 NEXUS subpackages, 23 programs, 17 EXPERIMENTAL modules, 4 EXPERIMENTAL programs; `EVALUATION.md` classifies every subpackage. |

## Scientific validation approach

- **ORF coordinates:** independent reference is the forward genome interval
  computed from the reverse-complement mapping; nucleotide sequence is checked
  against the gene-oriented ORF.
- **RMSD/Kabsch:** independent reference is the identity-matched atom set;
  reordered identical structures must yield 0; Kabsch calculated only after
  matching.
- **Tm:** independent reference is Biopython `MeltingTemp.Tm_NN` using
  `DNA_NN3` (Allawi & SantaLucia 1997 / SantaLucia 1998 parameters) and
  `saltcorr=5` (SantaLucia 1998 entropy salt correction).
- **F_ST:** independent reference is the multi-allele Weir & Cockerham (1984)
  variance-component sum; biallelic results must match the prior implementation.
- **Differential validation:** randomized sequences/samples with a fresh
  `BIONEXUS_AUDIT_SEED` against Biopython, SciPy, and brute-force references for
  translation, ORFs, Needleman-Wunsch, Smith-Waterman, Gotoh, HWE, F_ST, Tm,
  UPGMA heights, CRISPR off-target enumeration, and reverse complement.
- **Experimental heuristics:** partial scoring matrices, greedy assemblers,
  primer/CRISPR scoring, simplified ML, simple phylogeny/Newick/RF, popgen
  linkage, structural secondary structure, and RAG/reasoning/router heuristics
  are labelled EXPERIMENTAL and await domain-expert review (HR-001).

## Security validation approach

- Static: Ruff `S` rules, strict mypy, manual review of API and parser boundaries.
- Dynamic: FastAPI `TestClient` reproductions for file read, XML entities,
  rate-limit eviction, report swallowing, and request bounds.
- Supply chain: `pip-audit` on the clean Python 3.12 environment; only
  `pillow 13.0.0 CVE-2026-137940` (no fixed release) remains and is tracked as
  HR-004; CI ignores only that advisory.
- Secrets: patterns for API keys/tokens in tracked files; environment files are
  git-ignored. No secrets were printed in evidence; any discovered value would
  be redacted and flagged for rotation.
- Not available locally: `bandit`, `semgrep`, `docker`, `mkdocs`; recorded as
  `NOT_VERIFIED`.

## Commit sequence (actual)

1. `b0f0f00 docs(audit): add audit plan, threat model, ledger, progress`
2. `6760eaa fix(SEC-001): confine API file inputs to configured root`
3. `27838b0 fix(SEC-002): reject DTD and entities in XML parsers`
4. `1280ee2 fix(SEC-003): never evict the identity being checked`
5. `dc4195c fix(SEC-004): bound API fields and request bodies`
6. `730f126 fix(API-001): surface report generation failures`
7. `b8b2702 fix(SCI-001): report forward-strand ORF coordinates`
8. `2ef795c fix(SCI-002): match structural atoms by identity`
9. `79ca628 fix(SCI-003): align nearest-neighbour Tm with SantaLucia 1998`
10. `db28b22 fix(SCI-004): sum Weir-Cockerham components over all alleles`
11. `4e59a0d fix(SEC-005): replace vulnerable zhipuai SDK with direct httpx client`
12. `daa6218 fix(COMPAT-001): replace Python 3.11-only StrEnum with str Enum`
13. `8c905a9 fix(TEST-001): correct stale normalization tests and collect them`
14. `5b2de67 fix(TYPE-001): resolve strict mypy errors`
15. `826b38d fix(LINT-001): clean lint findings and scope scans to project code`
16. `6929b59 docs(DOC-001): add CLAUDE.md agent ground rules`
17. `76ef8d6 fix(EXP-001): label unvalidated heuristics EXPERIMENTAL in code, CLI, API, and docs`
18. `b1654c5 fix(PROV-001): add provenance manifests, deterministic replay, and verified evidence fingerprints`
19. `f960d7e fix(AI-001): add grounding/citation/injection/dual-use checks and provider error mapping`
20. `5417359 test(SCI-005): add independent differential reference validation with fresh seeds`
21. `b634987 test(VAL-001): add BLAST tabular and XML golden tests`
22. `c6592e5 feat(EVAL-001): add offline evaluation harness with checksums, metrics, and thresholds`
23. `9e8053c fix(PKG-001): correct Dockerfile packages/entrypoint, citation metadata, and project URLs`
24. `b9eceaa ci(CI-001): add honest OS/Python matrix with lint, types, tests, security, benchmarks, and build checks`
25. `b47975e fix(SCI-006): allow benign NCBI DOCTYPEs while rejecting XML entities`
26. `eaf1f31 docs(DOC-001): align CLI registration and documentation with actual behavior`
27. `dee2292 fix(CLAIM-003): align module counts and experimental labels with measured codebase`
28. `86751ab fix(CLAIM-001): align badges, docs, metadata, and paper with measured state`
29. `29d2f6f fix(TYPE-001): keep strict mypy green with typed google SDK`
30. `8d05a71 docs(DOC-001): add reproducible docs example runner and agent commands`
31. `67095e7 docs(DOC-001): make evals README command portable`
32. Audit artifacts commit: ledger, generated reports, acceptance manifest, auditor instructions, final gate logs, updated plan/progress.

## Stop conditions

- Three failed attempts on one finding → mark `BLOCKED` with the failing output.
- Any test that would need weakening → stop and mark `NEEDS_HUMAN`.
- Any fix that changes public scientific semantics beyond the cited defect →
  isolate, document, and require human review.
