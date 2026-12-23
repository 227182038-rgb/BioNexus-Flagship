# Nexus Ω — Biological Interpretation Intelligence

> **BioKit computes. Nexus understands.**

Nexus is an AI-native interpretation layer for biology. It orchestrates
deterministic bioinformatics (BioKit), scientific knowledge sources, and large
language models into a single workflow that augments — never replaces —
scientifically validated computation.

## Prime Directive

> Never replace deterministic biological computation. All biological calculations remain inside BioKit or other validated scientific software. Nexus exists to interpret, validate, explain, reason, retrieve evidence, generate reports, quantify uncertainty, orchestrate workflows, and assist researchers. Never fabricate biological knowledge. Never present speculation as fact.

This boundary is enforced architecturally by the [`BioKit`](api/core.md#nexus.core.biokit.BioKit) interface between deterministic computation and AI-assisted reasoning in Nexus.

## What Nexus is

- An AI-native interpretation layer over BioKit
- A literature-grounded retrieval and reasoning framework
- A multi-agent orchestration platform
- A reproducibility-oriented research tool

## What Nexus is not

- A chatbot
- A general-purpose LLM wrapper
- A bioinformatics toolkit (BioKit is)
- A molecular prediction system
- A replacement for scientific judgment

## Quick links

- [Architecture overview](architecture.md)
- [Quickstart guide](quickstart.md)
- [CLI reference](cli.md)
- [REST API reference](rest_api.md)
- [Contributing](contributing.md)

## Installation

```bash
git clone https://github.com/227182038-rgb/BioNexus-Flagship.git
cd BioNexus-Flagship
pip install -e ".[dev]"

# Or with specific LLM providers:
pip install -e ".[openai,anthropic]"
```

BioNexus is not currently published as a separate `nexus` package on PyPI; use
the repository or a built wheel.

## Quickstart

```python
from nexus.sdk import quickstart
from nexus.providers.dummy import DummyProvider

nx = quickstart(provider=DummyProvider())
result = nx.interpret("What is known about BRCA1?")
print(result.answer)
print(f"Confidence: {result.confidence.value:.2f}")
for citation in result.citations:
    print(f"  - {citation}")
```

`DummyProvider` echoes prompts for offline tests and demos. Configure a real
provider (for example `OpenAIProvider`) for model-generated interpretations.

## License

Apache License 2.0. See [the repository](https://github.com/227182038-rgb/BioNexus-Flagship) for the full text.
