# Audit Plan — BioNexus 10/10

Baseline: `de36b89` on branch `audit/bionexus-10`, annotated tag `audit-baseline`.
Project root: `D:\BioNexus-Flagship\bionexus` (the parent directory is not a Git
repository with commits; this nested-repository layout is itself recorded as
baseline friction).

Priority order is severity, then exploitability, then scientific impact. Each
finding is fixed on its own commit with the finding ID. A failing test is added
first and its pre-fix output is preserved under `audit/baseline/` or
`audit/verification/`.

## Findings and acceptance checks

| ID | Severity | Finding | Acceptance check |
| --- | --- | --- | --- |
| SEC-001 | Critical | `/api/biokit` passes user-supplied paths directly to FASTA/GFF3/BED/BLAST parsers, allowing arbitrary host file reads. | `tests/nexus/test_api_biokit_path_safety.py` proves external, traversal, and wrong-extension paths return 400 while in-root files and inline text succeed. |
| SEC-002 | Medium | BLAST/PubMed XML use `xml.etree.ElementTree` without DTD/entity restrictions. | `tests/unit/test_xml_hardening.py` proves DOCTYPE/external/internal entities are rejected with `InvalidFormatError`/`PubMedError` and normal XML still parses. |
| SEC-003 | Medium | Rate-limiter eviction can delete the identity currently being checked, resetting its window and bypassing the limit. | `tests/nexus/test_rate_limiter_eviction.py::test_checked_identity_is_never_evicted_by_its_own_check` proves 10 checks under limit 2 yield exactly 2 allows. |
| SEC-004 | Medium | API request fields (`question`, `claim`, `content`, `q`, `limit`, report questions) and bodies are unbounded. | `tests/nexus/test_api_request_limits.py` proves oversized fields return 422 and oversized bodies return 413. |
| SEC-005 | Medium | `glm` extra resolves PyJWT 2.8.0, which `pip-audit` flags with 19 advisories (including auth bypass classes). | `pip-audit` reports no PyJWT vulnerability after a clean install with `.[glm]`; pyproject pins a patched range. |
| API-001 | Medium | `/api/report` swallows every per-question exception and returns HTTP 200 with missing sections. | `tests/nexus/test_report_errors.py` proves provider failure returns 502 and unknown failure returns 500, not 200. |
| SCI-001 | High | Reverse-strand ORF `start`/`end` are reverse-complement coordinates, not forward-genome coordinates. | `tests/unit/test_orf.py` proves a minus ORF maps to the original sequence interval and its nucleotide sequence is still the gene-oriented ORF. |
| SCI-002 | High | `rmsd`/`kabsch_rmsd` pair atoms by iteration order instead of model/chain/residue/insertion/atom identity. | `tests/unit/test_structural.py` proves reversed atom order gives RMSD 0 and mismatched identities raise `StructuralError`. |
| SCI-003 | High | `tm_nearest_neighbor` mixes initiation tables and applies a Tm-level salt term, producing 9–12 °C bias against SantaLucia 1998. | `tests/unit/test_primer.py` differential test against Biopython `Tm_NN(DNA_NN3, saltcorr=5)` is ≤0.02 °C for multiple sequences. |
| SCI-004 | High | `weir_cockerham_fst` computes only the first sorted allele; multiallelic F_ST changes when labels are renamed. | `tests/unit/test_popgen.py` proves allele-label invariance and agreement with an independent multi-allele formula; biallelic regression unchanged. |
| TYPE-001 | Medium | `mypy` reports 54 errors; Python 3.10 support is claimed but `enum.StrEnum` requires 3.11. | `mypy nexus bridge biokit` exits 0 under the project config. |
| LINT-001 | Low | `ruff check .` reports 155 errors, mostly from vendored `.agents` and audit scripts; 71 are in project code. | `ruff check .` exits 0 with explicit excludes for vendored tooling/evidence. |
| CLAIM-001 | Low | README badges (358 tests/75%), CHANGELOG (275 tests/72%), and project URLs (`BioNexus.git`) disagree with measured state and remote (`BioNexus-Flagship.git`). | Counts regenerated from the final suite; URLs match `git remote -v`; no unsupported quantities. |
| DOC-001 | Low | Quickstart/REST docs advertise `nexus serve`, `nexus index/search/report`, and an SDK example that leaves `/api/biokit` empty. | Commands in docs are executed/verified against the installed CLI or replaced with working `uvicorn`/`bionexus` commands. |
| CLAIM-002 | Medium | `Development Status :: 5 - Production/Stable` is not supported by deployment, load, monitoring, or incident-response evidence. | `NEEDS_HUMAN`: owner must either supply operational evidence or downgrade the classifier. |
| CLAIM-003 | Medium | README describes 23 BioKit programs and 23 subpackages; verified program count is 23, but module-level completeness is mixed. | `EVALUATION.md` lists per-module classification; claims softened to measured statements. |

## Scientific validation approach

- **ORF coordinates:** independent reference is the forward genome interval
  computed from the reverse-complement mapping; nucleotide sequence is checked
  against the gene-oriented ORF.
- **RMSD/Kabsch:** independent reference is the identity-matched atom set;
  reordered identical structures must yield 0; Kabsch calculated only after
  matching.
- **Tm:** independent reference is Biopython 1.88 `MeltingTemp.Tm_NN` using
  `DNA_NN3` (Allawi & SantaLucia 1997 / SantaLucia 1998 parameters) and
  `saltcorr=5` (SantaLucia 1998 entropy salt correction).
- **F_ST:** independent reference is the multi-allele Weir & Cockerham (1984)
  variance-component sum; biallelic results must match the prior implementation.

## Security validation approach

- Static: Ruff `S` rules, manual review of API and parser boundaries.
- Dynamic: FastAPI `TestClient` reproductions for file read, XML entities,
  rate-limit eviction, report swallowing, and request bounds.
- Supply chain: `pip-audit` on the clean Python 3.12 environment.
- Secrets: patterns for API keys/tokens in tracked files; environment files are
  git-ignored. No secrets are printed in evidence; any discovered value would
  be redacted and flagged for rotation.

## Commit sequence

1. `docs(audit): add threat model, plan, ledger, progress`
2. `fix(SEC-001): confine API file inputs to configured root`
3. `fix(SEC-002): reject DTD and entities in XML parsers`
4. `fix(SEC-003): never evict the identity being checked`
5. `fix(SEC-004): bound API fields and request bodies`
6. `fix(API-001): surface report generation failures`
7. `fix(SCI-001): report forward-strand ORF coordinates`
8. `fix(SCI-002): match structural atoms by identity`
9. `fix(SCI-003): align nearest-neighbour Tm with SantaLucia 1998`
10. `fix(SCI-004): sum Weir-Cockerham components over all alleles`
11. `fix(SEC-005): require patched PyJWT for GLM extra`
12. `fix(COMPAT-001): restore Python 3.10 enum compatibility`
13. `fix(LINT-001): make ruff gate clean`
14. `fix(TYPE-001): make strict mypy gate clean`
15. `docs(CLAIM-001/DOC-001): correct measured claims and commands`
16. `docs(audit): generate reports and record independent verification`

## Stop conditions

- Three failed attempts on one finding → mark `BLOCKED` with the failing output.
- Any test that would need weakening → stop and mark `NEEDS_HUMAN`.
- Any fix that changes public scientific semantics beyond the cited defect →
  isolate, document, and require human review.
