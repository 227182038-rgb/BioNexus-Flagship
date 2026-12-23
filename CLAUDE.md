# CLAUDE.md — Working in this repository

This file tells AI coding agents how to work on **BioNexus Platform** without
breaking the scientific, security, or reproducibility guarantees of the audit.

## Read first

1. `audit/PROGRESS.md` — current audit state, commits, and open items.
2. `audit/PLAN.md` — findings, acceptance checks, and priorities.
3. `audit/ledger.json` — single source of truth for claims, evidence, and scores.
4. `audit/HUMAN_REVIEW.md` — items a human scientist must still review.

## Ground rules

- Work only on branch `audit/bionexus-10`; never push, force-push, rewrite
  history, or delete files outside temp directories without explicit approval.
- Make one finding per commit and include the finding ID in the commit message
  (for example `fix(SEC-001): ...`).
- Every finding, fix, and verdict needs command output or `file:line` evidence.
  Without evidence the status is `NOT_VERIFIED`, never `PASS`.
- Never weaken, skip, or delete tests; never loosen tolerances; never add
  catch-all exception handlers just to get green; never mock or hardcode
  scientific results.
- Do not print, log, or commit secrets. If a secret is found, redact it and flag
  it for rotation.
- Default test suite is offline, CPU-only, and must finish in minutes. Do not
  make live or paid LLM API calls by default.
- Keep diffs minimal; justify any new runtime dependency in `pyproject.toml`.
- Generated audit reports under `audit/` are produced by
  `scripts/generate_audit_reports.py`; never hand-edit them.

## Project layout

- `biokit/` — deterministic bioinformatics toolkit (23 subpackages).
  Algorithms whose scientific validity is not independently established are
  labelled `EXPERIMENTAL` (see `biokit/experimental.py`).
- `nexus/` — orchestration, providers, RAG, API, memory, reports (19 subpackages).
- `bridge/` — 23 registered BioKit program wrappers and the unified `bionexus`
  CLI (`bridge/cli.py`) plus `bridge.quickstart()`.
- `tests/` — offline pytest suite (`unit/`, `nexus/`, `integration/`,
  `property/`, `benchmarks/`, `differential/`, `eval/`).
- `evals/` — offline evaluation dataset metadata and stored JSON metrics.

## Commands

```powershell
# Targeted tests (no coverage)
python -m pytest tests/unit/test_orf.py --no-cov -q

# Full test suite (coverage, benchmarks disabled by pyproject addopts)
python -m pytest

# Differential validation with a fresh random seed
$env:BIONEXUS_AUDIT_SEED = "20261221"
python -m pytest tests/differential --no-cov -q

# Type check (strict, includes evals)
python -m mypy nexus bridge biokit evals

# Lint
python -m ruff check .

# Dependency audit (run in a clean environment)
python -m pip_audit
# pillow 13.0.0 CVE-2026-137940 has no fixed release; risk accepted and
# documented in audit/SECURITY.md. CI ignores only that advisory:
python -m pip_audit --ignore-vuln CVE-2026-137940

# Offline evaluation harness (no live LLM calls)
python -m evals.run_eval --no-write

# Performance benchmarks (opt in explicitly; pyproject addopts disables them)
python -m pytest tests/benchmarks --benchmark-only -o addopts="" -q

# Execute the documented Python and REST examples offline
python scripts/verify_docs_examples.py

# Regenerate audit reports from ledger.json
python scripts/generate_audit_reports.py
```

## Scientific honesty

- `EXPERIMENTAL` marks heuristics or algorithms that lack independent
  reference validation (see `biokit/experimental.py`).
- Deterministic BioKit outputs are not automatically biologically valid;
  check `audit/HUMAN_REVIEW.md` before drawing scientific conclusions.
- Live-LLM quality, provider production readiness, and cross-platform CI
  results are `NOT_VERIFIED` unless raw command output exists in `audit/`.
