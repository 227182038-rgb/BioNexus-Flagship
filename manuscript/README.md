# BioNexus-Flagship manuscript materials (PaperOrchestra format)

This directory holds the manuscript inputs prepared for the
[PaperOrchestra](https://github.com/DavidZenz/PaperOrchestra) multi-agent
paper-writing workflow, following the structure used in its
[examples/tiny](https://github.com/DavidZenz/PaperOrchestra/tree/main/examples/tiny)
demonstration.

All content is drawn strictly from the BioNexus-Flagship repository; nothing
is imported from outside (no external benchmarks, citations, or numerical
claims).

## Layout (PaperOrchestra material/template convention)

```
manuscript/
  materials/
    idea_sparse.md      # sparse research idea (repository content only)
    experimental_log.md # measured results (repository content only)
    figures/
      info.json         # figure captions + data sources (repository content only)
  template/
    template.tex        # LaTeX template with section placeholders
    guidelines.md       # writing guidelines (scope, claims discipline, formatting)
  README.md             # this file
```

## PaperOrchestra invocation

Per the [PaperOrchestra SKILL.md](https://github.com/DavidZenz/PaperOrchestra/blob/main/paper-orchestra/SKILL.md):

```bash
python "$SKILL/scripts/run.py" \
  --materials /absolute/path/to/bionexus/manuscript/materials \
  --template  /absolute/path/to/bionexus/manuscript/template \
  --output    /absolute/path/to/fresh-output \
  --cutoff    2026-12
```

Requires Python 3.11+, an authenticated native agent CLI (Codex / Claude Code /
Antigravity / Mistral Vibe), pdflatex, and bibtex. The driver executes the
authors' outline → literature → section-writing → content and formatting
controller with a reviewer ensemble and score-driven revisions.

## Source discipline

Every claim in `idea_sparse.md` and `experimental_log.md` cites its source
file within the BioNexus-Flagship repository (README.md, audit/PROGRESS.md,
docs/architecture/prime_directive.md, memory/*.md, benchmarks/*, evals/*, etc.).
Do not supplement with external web content, per the task constraint
"prepare the manuscript strictly from the bionexus repo only."

## Generated artifacts

A successful run delivers `final_paper.pdf`, the refined TeX source, trace
summary, worklogs, limitations, plus `figure_code/` and
`figure_provenance.json`. Keep the full output directory because the TeX needs
its bibliography, styles, and figure assets.
