# Audit Progress

Updated: 2026-12-23
Branch: `audit/bionexus-10`
Baseline commit: `de36b8919fd859471a6dac6c42f7743e3a42f1a0`
Baseline tag: `audit-baseline`
Status: Phases 0–3 complete; Phase 4 independent verification pending; branch unpushed.

## Phase 0 — Baseline (complete)

| Item | Result | Raw evidence |
| --- | --- | --- |
| Repository layout | Project is nested at `D:\BioNexus-Flagship\bionexus`; parent has no commits. | `git -C bionexus status`; `git -C .. log` (fatal: no commits) |
| OS | Windows 11 Home Single Language 10.0.26300, 64-bit | `Get-CimInstance Win32_OperatingSystem` |
| Default interpreter | Python 3.13.14 (scipy wheel install stalled) | install log |
| Audit interpreter | Python 3.12.10; baseline venv `D:\bnx-audit-venv312`; final clean venv `D:\bnx-final-venv312` | `python --version` |
| Install command (baseline) | `pip install -e ".[dev,openai,anthropic,glm,ollama]"` | `audit/baseline/install-clean-venv312.log` |
| Install command (final) | `pip install -e ".[dev,ml,viz,web,openai,anthropic,gemini,glm,ollama]"` | `audit/baseline/fresh-install.txt` |
| Install result | exit 0 | same |
| Baseline tests (existing venv) | `360 passed, 1 warning, 75.80% coverage`, 107.71 s | `audit/baseline/pytest-existing-venv.txt` |
| Baseline tests (clean venv) | `360 passed, 1 warning, 75.80% coverage`, 107.93 s | `audit/baseline/pytest-clean-venv312.txt` |
| Baseline Ruff | 155 errors, exit 1 (74 `.agents`, 57 `nexus`, 14 `tests`, 10 `audit`) | `audit/baseline/ruff-clean-venv312.txt` |
| Baseline Mypy | 54 errors in 17 files, exit 1 (clean venv) | `audit/baseline/mypy-clean-venv312.txt` |
| Baseline pip-audit | 2 packages with advisories: PyJWT 2.8.0 (19 IDs), pytest 8.4.2 (1 ID) | `audit/baseline/pip-audit.json` |

Friction recorded: Python 3.13 scipy wheel stalled with `incomplete-download`;
one install attempt hit `MemoryError`; resolved with Python 3.12 and staged
installs on the D: drive. `C:` had ~120 MB free, `D:` ~98 GB free. `docker`,
`mkdocs`, `bandit`, and `semgrep` were unavailable locally.

## Phase 1 — Read-only evaluation (complete)

- [x] Read API, BioKit bridge, ORF, structural, primer, popgen, rate limiter,
  BLAST/PubMed parsers, config, docs, README, CHANGELOG, SECURITY, paper.
- [x] Reproduce SEC-001 path traversal, SEC-002 XML entity behaviour, SEC-003
  rate-limit eviction, API-001 report swallowing, SEC-004 unbounded fields.
- [x] Reproduce SCI-001 ORF coordinates, SCI-002 RMSD/Kabsch order dependence,
  SCI-003 Tm bias, SCI-004 F_ST label dependence.
- [x] Add reproducible scripts under `audit/repro/`.
- [x] Classify 46 units (23 BioKit subpackages, 19 NEXUS subpackages, bridge,
  evals, scripts, audit/repro) with evidence and 13 placeholder files.
- [x] Complete claims audit (27 claims) against measured state.
- [x] Record security scan summaries (pip-audit, Ruff S rules, secrets scan,
  manual review; bandit/semgrep unavailable).
- [x] Threat model documented in `audit/THREAT_MODEL.md` (generated).

## Phase 2 — Plan (complete)

`audit/PLAN.md` lists all 27 findings with severity, status, commit,
acceptance check, and the actual commit sequence.

## Phase 3 — Fixes (complete; independent verification pending)

Legend: `open` → not fixed; `fixed` → code/test committed, local gates green;
`verified` → independent auditor reproduced the acceptance check (pending
Phase 4).

| Finding | Severity | Status | Commit | Acceptance test / evidence |
| --- | --- | --- | --- | --- |
| SEC-001 | Critical | fixed | `6760eaa` | `tests/nexus/test_api_biokit_path_safety.py` (6 passed) |
| SEC-002 | Medium | fixed | `27838b0` | `tests/unit/test_xml_hardening.py` (8 passed) |
| SEC-003 | Medium | fixed | `1280ee2` | `tests/nexus/test_rate_limiter_eviction.py` (7 passed) |
| SEC-004 | Medium | fixed | `dc4195c` | `tests/nexus/test_api_request_limits.py` (10 passed) |
| SEC-005 | Medium | fixed | `4e59a0d` | `pip_audit --ignore-vuln CVE-2026-137940` exit 0; PyJWT gone |
| API-001 | Medium | fixed | `730f126` | `tests/nexus/test_report_errors.py` (2 passed) |
| SCI-001 | High | fixed | `b8b2702` | `tests/unit/test_orf.py`; differential brute-force test |
| SCI-002 | High | fixed | `2ef795c` | `tests/unit/test_structural.py` (10 passed) |
| SCI-003 | High | fixed | `79ca628` | `tests/unit/test_primer.py`; differential Biopython Tm test |
| SCI-004 | High | fixed | `db28b22` | `tests/unit/test_popgen.py`; differential F_ST test |
| COMPAT-001 | Medium | fixed | `daa6218` | mypy python_version=3.10; `StrEnum` removed |
| TEST-001 | Medium | fixed | `8c905a9` | `nexus/normalization/tests` 19 passed |
| TYPE-001 | Medium | fixed | `5b2de67`, `29d2f6f` | `mypy nexus bridge biokit evals` exit 0 (249 files) |
| LINT-001 | Low | fixed | `826b38d` | `ruff check .` exit 0 |
| DOC-001 | Low | fixed | `eaf1f31`, `6929b59`, `8d05a71`, `67095e7` | `scripts/verify_docs_examples.py` exit 0; 7 CLI tests |
| EXP-001 | Medium | fixed | `76ef8d6` | `tests/nexus/test_experimental_labels.py` (5 passed) |
| PROV-001 | Medium | fixed | `b1654c5` | `tests/nexus/test_provenance.py` (9 passed) |
| AI-001 | High | fixed | `f960d7e` | `tests/nexus/test_ai_reliability.py` (21 passed) |
| SCI-005 | High | fixed | `5417359` | `tests/differential` 15 passed with fresh seed 20261223 |
| VAL-001 | Medium | fixed | `b634987` | `tests/unit/test_blast.py` (9 passed) |
| EVAL-001 | High | fixed | `c6592e5` | `python -m evals.run_eval --no-write`: 30/30, thresholds PASS |
| PKG-001 | Medium | fixed | `9e8053c` | `python -m build` sdist + wheel exit 0; Docker NOT_VERIFIED |
| CI-001 | Medium | fixed | `b9eceaa` | CI YAML matrix 3×4 validated; CI run NOT_VERIFIED |
| SCI-006 | Medium | fixed | `b47975e` | benign NCBI DOCTYPEs parse; entities rejected |
| CLAIM-001 | Low | fixed | `86751ab` | badges/URLs/paper match measured 502 / 78.44% |
| CLAIM-002 | Medium | needs_human | — | operational evidence absent; HR-002 |
| CLAIM-003 | Medium | fixed | `dee2292` | counts 23/19/23/17/4 verified; EVALUATION.md classification |

## Final local gates at HEAD (clean venv `D:\bnx-final-venv312`)

| Check | Result | Evidence |
| --- | --- | --- |
| Full suite | 502 passed, 1 warning, 0 skipped, 78.44% coverage, 107.04 s, exit 0 | `audit/baseline/final-fresh-suite.txt` |
| Ruff | All checks passed, exit 0 | `audit/baseline/final-fresh-ruff.txt` |
| Strict mypy | Success: no issues found in 249 source files, exit 0 | `audit/baseline/final-fresh-mypy.txt` |
| Offline eval | 30/30 (100%), Thresholds: PASS, exit 0 | `audit/baseline/final-fresh-eval.txt` |
| Docs examples | all documented offline examples pass, exit 0 | `audit/baseline/final-fresh-docs-examples.txt` |
| Differential (fresh seed 20261223) | 15 passed, exit 0 | `audit/baseline/final-fresh-differential.txt` |
| Benchmarks | 4 passed; mean RC 77.40 µs, N50 1.278 ms, NW 4.837 ms, DeBruijn 62.99 ms | `audit/baseline/final-fresh-benchmarks.txt` |
| Build | sdist + wheel built, exit 0 | `audit/baseline/final-fresh-build.txt` |
| pip-audit unfiltered | exit 1: pillow 13.0.0 CVE-2026-137940 (no fix) | `audit/baseline/final-fresh-pip-audit.json` |
| pip-audit filtered | exit 0: no known vulnerabilities, 1 ignored | `audit/baseline/final-fresh-pip-audit-filtered.txt` |
| Secrets scan | no matches (git grep exit 1); no tracked `.env` | `audit/baseline/final-fresh-secrets-scan.txt` |

## Phase 4 — Independent verification

Run: 2026-12-23 (round 1 of maximum 3). The documented auditor infrastructure
(`final-auditor.md`, `acceptance.json`) does not exist in the tree; verification
was executed directly from the acceptance checks in `audit/PLAN.md` using the
existing faithful venv `D:\bnx-final-venv312`.

**Key deviations documented in `audit/verification/RESULT.md`:**
- No mutation checks (no harness available, not installed)
- No exploit retries (no harness available)
- Full-suite count: 524 passed (502 baseline + 22 new Step-4 rate-limit tests)
- `requirements-lock.txt` is stale vs venv; pip-audit lock-file run shows
  134 advisories in 6 packages (dev tooling pins). venv audit shows only
  pillow CVE-2026-137940 (HR-004).
- Self-certification is not accepted per the Phase-4 rule; human auditor
  pass still REQUIRED for full Phase-4 completion.

**Remaining NOT_VERIFIED items (per PLAN.md):**
- Docker build (unavailable locally)
- CI execution (workflow not run locally)
- mkdocs build --strict (mkdocs not installed)
- Live LLM/provider quality (offline CPU-only audit)
- bandit / semgrep (not installed; Ruff S rules used)
- External BLAST+ and live knowledge clients (HR-008)
- Scientific expert review (HR-001)
- CLAIM-002: Production/Stable classifier lacks deployment evidence (HR-002)

## Blockers / NOT_VERIFIED

- `CLAIM-002` is `NEEDS_HUMAN` (Production/Stable classifier; HR-002).
- Docker build `NOT_VERIFIED` (`docker` unavailable).
- Cross-platform CI/matrix execution `NOT_VERIFIED` (workflow not executed).
- `mkdocs build --strict` `NOT_VERIFIED` (`mkdocs` not installed).
- Live LLM/provider quality `NOT_VERIFIED` (offline CPU-only audit; HR-003).
- `bandit` / `semgrep` `NOT_VERIFIED` (not installed; Ruff S rules used).
- External BLAST+ and live knowledge clients `NOT_VERIFIED` (HR-008).
- Scientific expert review pending (HR-001).

### CLAIM-002 assessment (pending human decision, HR-002)

The package declares ``Development Status :: 5 - Production/Stable``
(pyproject.toml:classifiers). Measured state supports strong *engineering*
maturity (523 tests, strict mypy, ruff, full security audit, reproducibility
benchmarks, offline eval harness 30/30) but **not** operational maturity:
there is no deployment topology, load test, monitoring/alerting,
backup/restore, incident-response runbook, or supported-version policy in the
tree (SECURITY.md describes active development only).

Per the ledger remediation, the owner must either:
(a) supply operational evidence (deployment, load, monitoring, backup/restore,
    incident response, supported versions), or
(b) downgrade the classifier to ``4 - Beta``.

This decision is left to the human reviewer; no classifier change was made
unilaterally (see ledger note HR-002). Once decided, update pyproject.toml
and re-run the acceptance command in ledger.json CLAIM-002.
