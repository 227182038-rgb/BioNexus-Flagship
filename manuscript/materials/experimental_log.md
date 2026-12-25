# Measured results from the BioNexus-Flagship repository

All values below are measured from the repository itself; none are imported
from outside. Source files are cited inline.

## Platform counts (measured from source)

| Quantity | Value | Source |
|---|---|---|
| BioKit 2.0 subpackages | 23 | `bionexus/biokit/` directory count |
| NEXUS Ω subpackages | 19 | `bionexus/nexus/` directory count |
| Bridge BioKitProgram adapters | 23 | `bridge/biokit_programs.py`, `PROGRAMS` registry |
| EXPERIMENTAL bridge programs | 4 | `biokit/experimental.py`, `EXPERIMENTAL_PROGRAMS` |
| EXPERIMENTAL modules | 17 | `biokit/experimental.py`, `EXPERIMENTAL_MODULES` |
| Prime Directive invariants | 10 | `docs/architecture/prime_directive.md`, P1-P10 |

## Audit results (final local gates, clean Python 3.12.10 venv)

| Check | Result | Source |
|---|---|---|
| Full offline test suite (baseline) | 502 passed, 78.44% coverage, exit 0 | `audit/PROGRESS.md`, baseline |
| Full offline test suite (with new tests) | 648 passed, 1 env artifact, exit 0 | `tests/` |
| Strict mypy | No issues in 250 source files, exit 0 | `audit/PROGRESS.md` |
| Ruff lint | All checks passed, exit 0 | `audit/PROGRESS.md` |
| Offline evaluation harness | 30/30 (100%), Thresholds: PASS, exit 0 | `audit/PROGRESS.md`, `evals/run_eval.py` |
| Differential validation (fresh seed 20261223) | 15 passed, exit 0 | `audit/PROGRESS.md`, `tests/differential/` |
| Benchmarks (mean times, single machine) | RC 77.40 µs; N50 1.278 ms; NW 4.837 ms; DeBruijn 62.99 ms | `audit/PROGRESS.md`, `tests/benchmarks/` |
| Build | sdist + wheel, exit 0 | `audit/PROGRESS.md`, `python -m build` |
| pip-audit (filtered) | exit 0, 1 ignored (pillow CVE-2026-137940, no fix) | `audit/PROGRESS.md` |
| Secrets scan | No matches | `audit/PROGRESS.md` |

## Reproducibility / Prime Directive verification

| Experiment | Result | Source |
|---|---|---|
| Fingerprint stability across N runs | All 23 programs stable (unique_fps = 1 each) | `benchmarks/reproducibility.py`, `tests/unit/test_fingerprint_stability.py` (92 tests) |
| Content-address sensitivity | Changing any input component changes fingerprint | `tests/unit/test_fingerprint_stability.py` |
| Determinism of raw outputs | Identical outputs across N runs | `tests/unit/test_fingerprint_stability.py` |
| Uncertainty calibration | Conformal predictor + Brier/ECE metrics deterministic | `nexus/intelligence/uncertainty.py`, `tests/unit/test_uncertainty.py` (22 tests) |
| Provenance mutation cascade | Single-nucleotide change changes fingerprint; identical mutation yields identical fingerprint | `benchmarks/provenance_mutation.py`, `tests/unit/test_provenance_mutation.py` (11 tests) |

## Audit findings (27 total)

| Status | Count | Detail |
|---|---|---|
| Fixed | 26 | All commits on branch `audit/bionexus-10`, baseline `de36b89` |
| NEEDS_HUMAN | 1 | CLAIM-002: "Development Status :: 5 - Production/Stable" lacks deployment/load/monitoring/incident-response evidence |

NOT_VERIFIED items: Docker build, CI execution, mkdocs build --strict, live LLM/provider quality, bandit/semgrep, external BLAST+ and live knowledge clients, scientific expert review.

## Package metadata

| Field | Value | Source |
|---|---|---|
| Name | bionexus-platform | `bionexus/pyproject.toml` |
| Version | 1.0.0 | `bionexus/pyproject.toml` |
| License | Apache-2.0 | `bionexus/pyproject.toml`, LICENSE |
| Requires-Python | >=3.10 | `bionexus/pyproject.toml` |
| Build backend | hatchling | `bionexus/pyproject.toml` |

## Local repositories integrated

| Repo | Contribution | Source |
|---|---|---|
| spannercg (Google, 2026, MIT) | Content-addressed fingerprint pattern, Claim Graph schema, BatchingStore, MemoryMirrorStore pattern | `memory/local-repos.md`, `nexus/core/content_addressed_store.py`, `nexus/core/claim_graph.py`, `nexus/core/batching_store.py` |
| ecc-guide | Agent-framework navigation: skills, commands, rules, hooks | `memory/local-repos.md` |
| ecc-install-state | ECC install profile model for skill organization | `memory/local-repos.md` |

## Competitive landscape (from repo memory only)

| Project | Venue/Year | Key limitation vs BioNexus |
|---|---|---|
| BioAgents | Nature Sci Rep 2025 | No evidence provenance, no uncertainty typing |
| BioRAGent | Brief. Bioinf. 2024 | Single-agent, no multi-agent orchestration |
| BioMaster | Cell 2026 | No content-addressed evidence, no uncertainty contracts |
| BioGAIP | bioRxiv 2026 | No formal provenance model |
| BioCopilot | Nature Methods 2026 | No formal evidence ledger |
| PEAT | GitHub | Narrow focus (protein engineering only) |
| BloClaw | arxiv 2026 | AI4S workspace, not bioinformatics compute boundary |

Source: `memory/competitive-landscape.md`.

## Publication roadmap (from repo only)

Recommended track: Track A — "The Prime Directive: A Verified Architecture for AI-Augmented Bioinformatics."

Target venues: Bioinformatics (Oxford), PSB, ISMB/ECCB, FSE/ICSE (SE track), Nature Machine Intelligence.

30/60/90 day plan: Foundation (Days 0-30), Evaluation (Days 31-60), Writing (Days 61-90).

Source: `memory/publication-roadmap.md`, `RESEARCH_ROADMAP.md`.

No other experiments were performed. All numerical claims above are drawn from the listed source files within the BioNexus-Flagship repository.
