# CLI reference

BioNexus installs three console entry points:

- `bionexus` — unified CLI for BioKit, NEXUS, and the bridge
- `biokit` — standalone BioKit 2.0 CLI
- `nexus` — live knowledge-workflow CLI (`nexus [OPTIONS] QUERY`)

## Installation

```bash
git clone https://github.com/227182038-rgb/BioNexus-Flagship.git
cd BioNexus-Flagship
pip install -e ".[dev]"
```

## `bionexus`

### `bionexus version`

Print the BioNexus platform version.

### `bionexus programs`

List all registered BioKit programs with their experimental status and summary.
Summaries are ASCII-safe for Windows `cp1252` consoles.

### `bionexus run <program> --inputs <json>`

Run a registered BioKit program through the bridge and print pretty JSON. Use
`@path/to/inputs.json` to read the JSON object from a file.

```bash
bionexus run gc_content --inputs '{"sequence": "ATGGCAGGT"}'
bionexus run find_orfs \
  --inputs '{"sequence": "ATGGCAGGTGACCCGTGA", "minimum_length": 6}'
```

### `bionexus biokit`

Run the BioKit 2.0 commands with positional sequence arguments:

```bash
bionexus biokit gc ATGGCAGGT
bionexus biokit orfs ATGGCAGGTGACCCGTGA --min-length 6
bionexus biokit translate ATGGCAGGTGACCCGTGA
bionexus biokit version
```

### `bionexus nexus`

Run NEXUS commands offline using the `DummyProvider`:

```bash
bionexus nexus agents
bionexus nexus interpret "What does BRCA1 do?"
bionexus nexus interpret "What does BRCA1 do?" --agent literature
```

`bionexus nexus interpret` takes the question as a positional argument. It also
accepts `--agent` and `--biokit-output` (path to a JSON file containing a
BioKit output object). The `DummyProvider` echoes the prompt and does not call
an LLM.

## `biokit`

Standalone BioKit 2.0 commands use `--sequence`:

```bash
biokit --help
biokit gc --sequence ATGGCAGGT
biokit orfs --sequence ATGGCAGGTGACCCGTGA --min-length 6
biokit translate --sequence ATGGCAGGTGACCCGTGA --frame 1
biokit version
```

## `nexus`

The `nexus` console command is a single-command CLI that runs the live
BioNexus knowledge workflow for a query. It performs network calls to public
knowledge sources (Ensembl, UniProt, PDB, PubMed) and is not the offline
`DummyProvider` interface:

```bash
nexus --help
nexus "TP53"
```

The workflow CLI has no `serve`, `interpret`, `index`, `search`, `report`, or
`validate` subcommands. Use the Python SDK, the `bionexus` CLI, or the REST API
for those operations.

## Environment variables

Provider API keys are read from environment variables by the provider
registry:

| Provider | Environment variable | Install extra |
|---|---|---|
| OpenAI | `OPENAI_API_KEY` (optional `OPENAI_BASE_URL`) | `openai` |
| Anthropic | `ANTHROPIC_API_KEY` | `anthropic` |
| Gemini | `GOOGLE_API_KEY` | `gemini` |
| GLM (Zhipu) | `ZHIPUAI_API_KEY` | `glm` (uses core `httpx`) |
| Ollama | `OLLAMA_API_KEY` (usually unused; `OLLAMA_BASE_URL` optional) | `ollama` |
| OpenRouter | `OPENROUTER_API_KEY` | `openai` (OpenAI-compatible client) |

The `bionexus` CLI defaults to the offline `DummyProvider`; it does not
auto-detect provider keys. Configure a real provider in Python through
`Nexus(provider=...)` or `quickstart(provider=...)`.
