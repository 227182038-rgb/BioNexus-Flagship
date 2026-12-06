# Audit Progress

Updated: 2026-12-06 (session time)
Branch: `audit/bionexus-10`
Baseline commit: `de36b8919fd859471a6dac6c42f7743e3a42f1a0`
Baseline tag: `audit-baseline`

## Phase 0 — Baseline (complete)

| Item | Result | Raw evidence |
| --- | --- | --- |
| Repository layout | Project is nested at `D:\BioNexus-Flagship\bionexus`; parent has no commits. | `git -C bionexus status`; `git -C .. log` (fatal: no commits) |
| OS | Windows 11 Home Single Language 10.0.26300, 64-bit | `Get-CimInstance Win32_OperatingSystem` |
| Default interpreter | Python 3.13.14 (scipy wheel install stalled) | install log |
| Audit interpreter | Python 3.12.10, clean venv `D:\bnx-audit-venv312` | `python --version` |
| Install command | `pip install -e ".[dev,openai,anthropic,glm,ollama]"` | `audit/baseline/install-clean-venv312.log` |
| Install result | exit 0 | same |
| Baseline tests (existing venv) | `360 passed, 1 warning, 75.80% coverage`, 107.71 s | `audit/baseline/pytest-existing-venv.txt` |
| Baseline tests (clean venv) | `360 passed, 1 warning, 75.80% coverage`, 107.93 s | `audit/baseline/pytest-clean-venv312.txt` |
| Baseline Ruff | 155 errors, exit 1 (74 `.agents`, 57 `nexus`, 14 `tests`, 10 `audit`) | `audit/baseline/ruff-clean-venv312.txt` |
| Baseline Mypy | 54 errors in 17 files, exit 1 (clean venv) | `audit/baseline/mypy-clean-venv312.txt` |
| Baseline pip-audit | 2 packages with advisories: PyJWT 2.8.0 (19 IDs), pytest 8.4.2 (1 ID) | `audit/baseline/pip-audit.json` |

Friction recorded: Python 3.13 scipy wheel stalled with `incomplete-download`;
one install attempt hit `MemoryError`; resolved with Python 3.12 and staged
installs on the D: drive. `C:` had ~120 MB free, `D:` ~98 GB free.

## Phase 1 — Read-only evaluation (in progress)

- [x] Read API, BioKit bridge, ORF, structural, primer, popgen, rate limiter,
  BLAST/PubMed parsers, config, docs, README, CHANGELOG, SECURITY.
- [x] Reproduce SEC-001 path traversal, SEC-002 XML entity behaviour, SEC-003
  rate-limit eviction, API-001 report swallowing, SEC-004 unbounded fields.
- [x] Reproduce SCI-001 ORF coordinates, SCI-002 RMSD/Kabsch order dependence,
  SCI-003 Tm bias, SCI-004 F_ST label dependence.
- [x] Add reproducible scripts under `audit/repro/`.
- [ ] Finalize 23-subpackage module classification.
- [ ] Complete claims audit (README/CHANGELOG/pyproject/docs) against measured
  state.
- [ ] Record security scan summaries (pip-audit, Ruff S rules, manual review).

## Phase 2 — Plan (complete)

`audit/PLAN.md` lists 17 findings with severity, acceptance check, and commit
sequence.

## Phase 3 — Fixes

Legend: `open` → not fixed; `fixed` → code/test committed, local suite green;
`verified` → independent auditor reproduced the acceptance check.

| Finding | Status | Commit | Test |
| --- | --- | --- | --- |
| SEC-001 | open | — | pending |
| SEC-002 | open | — | pending |
| SEC-003 | open | — | pending |
| SEC-004 | open | — | pending |
| SEC-005 | open | — | pending |
| API-001 | open | — | pending |
| SCI-001 | open | — | pending |
| SCI-002 | open | — | pending |
| SCI-003 | open | — | pending |
| SCI-004 | open | — | pending |
| COMPAT-001 | open | — | pending |
| LINT-001 | open | — | pending |
| TYPE-001 | open | — | pending |
| CLAIM-001 | open | — | pending |
| DOC-001 | open | — | pending |
| CLAIM-002 | needs human | — | operational evidence absent |
| CLAIM-003 | open | — | pending |

## Phase 4 — Independent verification

Not started. The auditor is defined in `.claude/agents/final-auditor.md` and is
read/run-only. Results go to `audit/verification/RESULT.md`; maximum three
re-verification rounds; self-certification is not accepted.

## Blockers

None.
