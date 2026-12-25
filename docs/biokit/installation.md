# Installation

BioKit 2.0 is part of the BioNexus repository and requires Python 3.10 or newer.

## From source (recommended for development)

```bash
git clone https://github.com/227182038-rgb/BioNexus-Flagship.git
cd BioNexus-Flagship
pip install -e ".[dev,ml,viz,docs]"
```

## Optional extras

| Extra | Installs |
| --- | --- |
| `dev` | pytest, pytest-cov, pytest-xdist, pytest-benchmark, pytest-asyncio, hypothesis, ruff, mypy, types-defusedxml, pre-commit, build, pip-audit |
| `ml` | scikit-learn, pandas |
| `viz` | reportlab, seaborn |
| `docs` | mkdocs, mkdocs-material, mkdocstrings, mike |
| `openai` | openai SDK (also used by OpenRouter) |
| `anthropic` | anthropic SDK |
| `gemini` | google-generativeai SDK |
| `glm` | no extra packages (uses core httpx) |
| `ollama` | ollama SDK |
| `local-embeddings` | sentence-transformers |
| `web` | jinja2, python-multipart |

Install all extras with:

```bash
pip install -e ".[all]"
```

## Verify the installation

```bash
python -c "import biokit; print(biokit.__version__)"
pytest
```
