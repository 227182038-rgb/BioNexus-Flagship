# Manuscript writing guidelines (BioNexus-Flagship, PaperOrchestra format)

## Scope
Produce a short technical note of approximately 1,200-1,800 words using the
supplied article template. All scientific claims, numerical results, and
citations must come strictly from the BioNexus-Flagship repository
(`bionexus/` and the top-level `memory/`, `benchmarks/`, `evals/`, `docs/`
directories). Do not import benchmarks, timings, citations, or claims from
outside the repository.

## Claims discipline
- Do not call any heuristic a validated algorithm. Modules labeled
  `EXPERIMENTAL` (`biokit/experimental.py`) are implemented and deterministic
  but not validated against independent references or published benchmarks.
- Do not claim live LLM quality, cross-platform CI execution, Docker build,
  or `mkdocs build --strict` results; these are `NOT_VERIFIED` in the audit
  (`audit/PROGRESS.md`).
- Do not claim the "Development Status :: 5 - Production/Stable" classifier is
  supported by operational evidence; CLAIM-002 is `NEEDS_HUMAN` (`HR-002`).
- Keep claims within the measured scope: offline CPU-only audit on Windows 11,
  Python 3.12.10; no live/paid LLM API calls by default.

## Formatting
- The template uses a single column, 11-point type and one-inch margins.
- Keep the title anonymous (`\author{Anonymous}`, `\date{}`).
- Use the existing section headings: Introduction, Architecture, The Prime
  Directive, Implementation, Results, Discussion, Limitations, Availability.
- Figures and tables must fit inside margins.
- Include the measured error/benchmark table and the reproducibility result
  table, with readable captions, drawn from `experimental_log.md`.
- No appendix is required.

## Citations
- Citations must use only keys verifiable from the repository content. The
  bibliography (`references.bib`) is not supplied by the repository; cite
  repository documents by name where needed (e.g. `audit/PROGRESS.md`,
  `docs/architecture/prime_directive.md`, `RESEARCH_ROADMAP.md`).
- Do not fabricate bibliographic records, abstracts, or DOI links.

## Source discipline
- Writers, revisers, and format editors receive the materials in
  `manuscript/materials/` and `manuscript/template/` only.
- Do not substitute hand-written replacement recipes for measured results.
- Preserve the accepted LaTeX and its citations during formatting edits.
