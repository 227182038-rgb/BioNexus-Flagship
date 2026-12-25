# Contributing to BioNexus

Thank you for your interest in contributing! This document describes the
development workflow and quality standards.

## Development setup

```bash
git clone https://github.com/227182038-rgb/BioNexus-Flagship.git
cd BioNexus-Flagship
pip install -e ".[dev,ml,viz,web,docs,openai,anthropic,gemini,glm,ollama]"
pre-commit install
```

## Quality gates

Before opening a PR, run the gates that apply to your change:

```bash
ruff check .
python -m mypy nexus bridge biokit evals
python -m pytest
python -m evals.run_eval --no-write
python -m build
pip-audit  # see .github/workflows/ci.yml for the documented pillow exception
```

The project coverage gate is configured at **65%** (`--cov-fail-under=65` in
`pyproject.toml`). New code should include tests for new behaviour; the
historical 80% figure is not the enforced gate. `ruff format --check .` is not
currently enforced because the existing codebase is not uniformly formatted;
do not reformat unrelated files.

The CI workflow runs lint, typing, tests, the offline evaluation harness,
`pip-audit`, a benchmark smoke test, and a wheel build/install check across
the configured OS/Python matrix. Do not claim a matrix job passed unless it
actually ran and produced logs.

## Style

- Python 3.10+ with type hints
- `@dataclass(slots=True, frozen=True)` for value types where appropriate
- NumPy-style docstrings with `Examples` sections on much of the public API
- Modules are organised in subpackages
- Avoid circular imports — use runtime imports inside functions when needed

## Pull request checklist

- [ ] Tests pass locally
- [ ] Coverage stays at or above the configured 65% gate
- [ ] Ruff is clean
- [ ] Mypy is clean on `nexus bridge biokit evals`
- [ ] Docstrings added/updated for new public API
- [ ] CHANGELOG.md updated for user-facing changes
