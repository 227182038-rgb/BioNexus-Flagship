# Quickstart

## Install

BioNexus is developed as a single repository. Clone it and install in editable
mode:

```bash
git clone https://github.com/227182038-rgb/BioNexus-Flagship.git
cd BioNexus-Flagship
pip install -e ".[dev]"
```

Provider SDKs are optional extras, for example
`pip install -e ".[openai]"` or `pip install -e ".[anthropic]"`.

## Hello Nexus

```python
from nexus.sdk import quickstart
from nexus.providers.dummy import DummyProvider

nx = quickstart(provider=DummyProvider())
result = nx.interpret("What is known about BRCA1?")
print(result.answer)
print(f"Confidence: {result.confidence.value:.2f}")
```

`DummyProvider` is an offline echo provider for tests and demos. It does not
call an LLM and does not produce scientific interpretations.

## Use a real LLM provider

Install the provider extra and set its API key environment variable (for
example `OPENAI_API_KEY`):

```python
from nexus.sdk import Nexus
from nexus.providers.openai_provider import OpenAIProvider

nx = Nexus(provider=OpenAIProvider(model="gpt-4o-mini"))
result = nx.interpret("What does a BLAST hit to BRCA1 suggest about my query?")
```

## Index literature and retrieve cited passages

```python
from nexus.sdk import Nexus
from nexus.providers.dummy import DummyProvider

nx = Nexus(provider=DummyProvider())

# Index some text (in production, use the knowledge clients)
nx.index_text(
    source_uri="pubmed:12345",
    title="BRCA1 and homologous recombination repair",
    content="BRCA1 is essential for homologous recombination repair of DNA double-strand breaks.",
    metadata={"pmid": "12345", "year": "2024"},
)

hits = nx.retriever.retrieve("BRCA1 DNA repair", limit=3)
for hit in hits:
    print(hit.citation.text)
```

## Use the CLI

```bash
# BioKit and NEXUS commands through the unified CLI
bionexus biokit gc ATGGCAGGT
bionexus nexus agents
bionexus nexus interpret "What does BRCA1 do?"

# Run a registered BioKit program through the bridge
bionexus run gc_content --inputs '{"sequence": "ATGGCAGGT"}'

# Standalone BioKit CLI
biokit gc --sequence ATGGCAGGT
```

The `bionexus` CLI uses the offline `DummyProvider` unless a real provider is
configured in Python. The standalone `nexus "QUERY"` command runs the live
knowledge workflow (network access required). See the [CLI reference](cli.md)
for details.

## Use the REST API

Start the server from the repository root:

```bash
uvicorn nexus.api.app:app --host 127.0.0.1 --port 8000
```

Then, in another terminal:

```bash
curl -X POST http://127.0.0.1:8000/api/interpret \
  -H "Content-Type: application/json" \
  -d '{"question": "What is BRCA1?"}'
```

The default server starts with a `DummyProvider` and no BioKit programs
registered. To enable `/api/biokit` with the built-in bridge programs, serve an
app after calling `set_nexus(quickstart())` from `bridge`:

```python
from bridge import quickstart
from nexus.api.app import app, set_nexus

set_nexus(quickstart())

# Serve with: uvicorn your_launcher:app --host 127.0.0.1 --port 8000
```

## Use the FastAPI app directly

```python
from nexus.api.app import app, set_nexus
from nexus.sdk import quickstart
from nexus.providers.dummy import DummyProvider

set_nexus(quickstart(provider=DummyProvider()))

# Now `app` is a standard FastAPI app — mount it in any ASGI server.
import uvicorn
uvicorn.run(app, host="127.0.0.1", port=8000)
```

## Integrate with BioKit

```python
from nexus.core.biokit import InProcessBioKit
from nexus.sdk import Nexus
from nexus.providers.dummy import DummyProvider

# Define a deterministic BioKit program
class EchoProgram:
    name = "echo"
    def run(self, inputs):
        return {"echo": inputs.get("message", "")}

biokit = InProcessBioKit()
biokit.register_program(EchoProgram())

nx = Nexus(provider=DummyProvider(), biokit=biokit)

# Invoke BioKit through Nexus — output is auto-registered as evidence
output = nx.run_biokit("echo", {"message": "hello"})
print(output.outputs)  # {'echo': 'hello'}
```

## Next steps

- [Architecture overview](architecture.md)
- [CLI reference](cli.md)
- [REST API reference](rest_api.md)
- [Providers guide](guides/providers.md)
- [Agents guide](guides/agents.md)
