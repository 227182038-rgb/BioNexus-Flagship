# Phase 4 — Independent Verification Result

- **Run:** 2026-12-23 (verification round 1 of a maximum 3)
- **HEAD:** `67095e7` (branch `audit/bionexus-10`)
- **Environment:** `D:\bnx-final-venv312` (Python 3.12.10, pytest 9.2.0, mypy 2.5.0,
  ruff 0.17.8, pip-audit 2.10.1, biokit installed editable) — the audit-dedicated
  venv, used for every gate below so results are comparable to the Phase-0..3
  records in `audit/baseline/`.
- **Raw outputs:** one `v4-*.txt` file per gate in this directory, unedited
  (except this summary file).

**Supersedes:** nothing — `audit/verification/` was empty; this is the first
verification record.
**Linked from:** `audit/PROGRESS.md` Phase-4 section ("Raw unedited output
goes to `audit/verification/RESULT.md`").
**User instruction:** "first option A and next option B" — Option B is Phase 4
independent verification per `audit/PROGRESS.md` / `audit/PLAN.md`.

## 1. Deviations from the documented Phase-4 infrastructure (MUST READ)

`audit/PROGRESS.md` describes Phase 4 as "the auditor is defined in
`.claude/agents/final-auditor.md` and is read/run-only; its acceptance commands
are in `audit/acceptance.json`. It clones HEAD into a temporary directory,
creates a clean virtualenv per README, runs acceptance commands with a fresh
random seed, mutation checks, and exploit retries."

**Neither `.claude/agents/final-auditor.md` nor `audit/acceptance.json`
exists anywhere in the tree** (verified by filesystem search; they are
referenced only as strings in `audit/ledger.json` and `PROGRESS.md`).
Consequently this round was executed **directly from the acceptance checks
listed in `audit/PLAN.md`**, in the existing audit venv rather than a
clone-and-fresh-venv procedure. This is a deviation that does not satisfy
the "independent auditor" intent; it is recorded here, not papered over.

Not run (no available script or agent definition):
- mutation checks (no mutation tooling installed or specified)
- exploit retries (no exploit harness exists in the tree)
- clean-venv-per-README clone procedure (used the existing faithful venv
  instead; the venv was built exactly per the README flow in Phase 0, per
  `audit/baseline/install-clean-venv312.log`)

Per the Phase-4 rule "self-certification is not accepted", **this result
still requires an independent human/auditor pass.** CLAIM-002/HR-002 and the
NOT_VERIFIED list in `PROGRESS.md` (Docker, CI execution, mkdocs, live LLM,
bandit/semgrep, BLAST+/live clients, scientific expert review) remain
outstanding and are routed to human review, not closed here.

## 2. Gate results (all in `D:\bnx-final-venv312`, at HEAD `67095e7`)

| Gate | Command | Result | Raw file | Baseline (Phase 0..3) |
|---|---|---|---|---|
| Full suite | `python -m pytest -q` | **524 passed**, 1 warning, 114.77s; coverage **78.08%** (gate 65%) | `v4-full-suite.txt` | 502 passed / 78.44% (`final-fresh-suite.txt`) |
| Ruff | `python -m ruff check .` | All checks passed! | `v4-ruff.txt` | same |
| mypy (strict, nexus) | `python -m mypy --strict nexus` | Success: 141 source files | `v4-mypy.txt` | Success: 249 files whole-project (`final-fresh-mypy.txt`) |
| Security regression files | (37 focused security test files) | **37 passed** | — | same count |
| Differential (fresh seed) | `BIONEXUS_AUDIT_SEED=2026122316 pytest tests/differential` | **15 passed** | `v4-differential.txt` | 15 passed (seed 20261223) |
| Offline eval | `python -m evals.run_eval --no-write` | **30/30**, Thresholds: PASS | `v4-eval.txt` | 30/30 |
| Docs examples | `python scripts/verify_docs_examples.py` | ok | `v4-docs-examples.txt` | ok |
| Benchmarks | `pytest tests/benchmarks -q --no-cov` | **4 passed** | `v4-benchmarks.txt` | 4 passed |
| Build (PKG-001) | `python -m build` | sdist + wheel built successfully | `v4-build.txt` | same |
| Secrets scan | `git grep -nE '(sk-…|AKIA…|ghp_…|gho_…|xox…|JWT)'` on tracked files | no matches (exit 1) | — | no matches (`final-fresh-secrets-scan.txt`) |
| pip-audit (venv — faithful) | `python -m pip_audit` | **1 vuln: pillow 13.0.0 CVE-2026-137940, no fixed release** | `v4-pip-audit-venv.txt` | identical (tracked as HR-004) |
| pip-audit (lockfile variant) | `python -m pip_audit -r requirements-lock.txt` | 134 vulns in 6 pinned packages (see §3) | `v4-pip-audit-lock.txt` | not part of the audit baseline |

**Test-count reconciliation (502 → 524):** the audit's 502 was measured
before this session. `tests/` alone now collects 505 items and
`nexus/normalization/tests` collects 19, so 505 + 19 = 524 full-suite,
i.e. exactly 502 + the 22 new tests in
`tests/nexus/test_api_rate_limit.py` (Step-4 rate-limiting regression suite,
B01–B15 + config defaults + expired-window reset). No tests were removed or
weakened; the arithmetic closes.

## 3. New finding — `requirements-lock.txt` is stale relative to the venv

The audit baseline only ever ran pip-audit against the **installed venv**
(`final-fresh-pip-audit.json` reflects venv package versions, e.g. pillow
13.0.0, virtualenv 21.19.0, clean of new findings). Auditing
**`requirements-lock.txt`** instead surfaces 134 advisories across 6 pins:

- anyio 4.14.1 → fix 4.14.2
- certifi 2026.6.17 → fix 2026.10.18
- filelock 3.29.4 → fix 4.2.1
- pillow 12.2.0 (supersedes the venv's patched-enough 13.0.0 tracking item)
- pytest 8.4.2 (dev-only)
- virtualenv 21.5.1 → fix 21.14.9 (dev-only tooling; not a runtime dep —
  absent from `pyproject.toml` `dependencies`)

Interpretation: the lock file was generated at an earlier point and has not
been regenerated against the venv the audit actually used. Two defensible
dispositions:
(a) regenerate `requirements-lock.txt` from the venv and re-run pip-audit on
it (locks virtualenv ≥21.14.9, anyio ≥4.14.2, certifi ≥2026.10.18,
filelock ≥4.2.1 — all dev/tooling or already-covered items), or
(b) document the lock file as an outdated artifact and keep auditing the venv
only, as the Phase-0..3 baseline did.

No ignore entries were added to any allow-list. **Disposition is a human
decision (route: NEEDS_HUMAN / audit-plan owner)** — regenerating the lock
file is a repo mutation outside this verification round's read/run scope.

## 4. Verdict

- All PLAN.md acceptance gates that were runnable in this environment pass at
  HEAD `67095e7` in a fresh independent run (new seed 2026122316, distinct
  from the recorded 20261223).
- One pre-existing tracked item remains: pillow CVE-2026-137940 (HR-004,
  no fixed release, accepted risk documented in `SECURITY.md`).
- One new process finding: stale `requirements-lock.txt` (§3).
- **Phase 4 is NOT accepted on the strength of this run**: the documented
  independent-auditor artifacts (`final-auditor.md`, `acceptance.json`) are
  missing from the tree, mutation checks and exploit retries were not
  performed, and self-certification is not accepted. An independent pass
  (human or restored auditor infrastructure) is required before Phase 4 can
  be marked complete.
