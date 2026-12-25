# Contributing to Nexus

Thank you for your interest in contributing to Nexus. This document describes
how to set up a development environment and the standards we expect from
contributions.

## Development setup

```bash
git clone https://github.com/227182038-rgb/BioNexus-Flagship.git
cd BioNexus-Flagship
pip install -e ".[dev,ml,viz,web,openai,anthropic,gemini,glm,ollama]"
```

`dev` installs ruff, mypy, pytest, build, pip-audit, and related tooling.
Documentation tooling is available through the `docs` extra.

## Quality gates

The CI matrix runs these gates across the configured OS/Python combinations:

```bash
ruff check .                                  # lint
python -m mypy nexus bridge biokit evals      # typing
python -m pytest                              # tests
python -m evals.run_eval --no-write           # offline evaluation harness
pip-audit                                     # dependency audit (see CI for the documented pillow exception)
python -m build                               # package build
```

`ruff format --check .` is not currently enforced because the existing
codebase is not uniformly formatted. Do not reformat unrelated files in a
functional pull request.

Optional documentation build:

```bash
pip install -e ".[docs]"
mkdocs build --strict
```

If a gate fails, fix the issue before opening a pull request. If a gate cannot
be run locally (for example the CI matrix or Docker build), say so explicitly
rather than claiming it passed.

## Architectural principles

1. **The Prime Directive is non-negotiable.** Never replace deterministic biological computation. All biological calculations live in BioKit; Nexus interprets, validates, explains, reasons, retrieves evidence, generates reports, quantifies uncertainty, orchestrates workflows, and assists researchers.

2. **The Engine is the kernel.** Modules communicate through the Engine. Avoid introducing direct module-to-module coupling where an Engine boundary exists.

3. **Strict typing.** Public APIs should be fully type-hinted; the project runs mypy on `nexus`, `bridge`, `biokit`, and `evals`.

4. **Composition over inheritance.** Prefer small, focused classes composed at runtime.

5. **Documentation-first.** New public APIs should have a docstring and usage example where practical.

6. **No placeholder implementations in production code paths.** Avoid `pass`, `TODO`, or `NotImplementedError` stubs in user-facing code.

## Pull request process

1. Fork the repository and create a feature branch.
2. Write tests for your changes. Tests must pass `pytest`.
3. Ensure the quality gates you can run locally pass.
4. Update the changelog if your change is user-facing.
5. Open a pull request with a clear description of the change and the motivation.

## Reporting bugs

Open a [GitHub issue](https://github.com/227182038-rgb/BioNexus-Flagship/issues) with:

- A minimal reproducible example
- The exact BioNexus version
- The Python version and operating system
- The expected behavior and the actual behavior

## Code of conduct

Be respectful. Be scientific. Be honest about uncertainty.
