# REST API reference

Nexus exposes a FastAPI-based REST API.

## Starting the server

From the repository root:

```bash
uvicorn nexus.api.app:app --host 127.0.0.1 --port 8000
```

Interactive docs (Swagger UI) are available at `http://127.0.0.1:8000/docs`.

The default app uses an offline `DummyProvider` and has no BioKit programs
registered. `/api/biokit` therefore returns `404` for BioKit programs until an
instance with programs is installed with `set_nexus(quickstart())` from
`bridge`:

```python
# launcher.py
from bridge import quickstart
from nexus.api.app import app, set_nexus

set_nexus(quickstart())
```

Then run `uvicorn launcher:app --host 127.0.0.1 --port 8000`.

## Security and deployment

- Set `BIO_NEXUS_API_KEY` to require `Authorization: Bearer <key>` or
  `X-API-Key: <key>` on `/api/*` requests. If unset, the API is unauthenticated
  and must not be exposed to untrusted networks directly.
- Request bodies are limited by `BIO_NEXUS_API_MAX_REQUEST_BYTES` (default
  2 MiB). File-reading BioKit programs are confined to
  `BIO_NEXUS_API_INPUT_ROOT` with per-program extension allowlists.
- Optional in-process rate limiting is disabled by default; enable it with
  `BIO_NEXUS_RATE_LIMIT_ENABLED=true`. It is not a distributed limiter.
- Put the service behind a reverse proxy with TLS and its own request limits
  for production use. Set `BIO_NEXUS_API_TRUSTED_PROXIES` only for known proxy
  addresses.

## Endpoints

### `GET /`

Returns the minimal web UI (single-page HTML).

### `GET /api/health`

Health check.

**Response:**

```json
{
  "status": "ok",
  "version": "0.1.0",
  "agents": ["experiment", "literature", "report", "validation", "workflow"],
  "provider": "dummy"
}
```

### `GET /api/agents`

List registered agents.

**Response:** `["experiment", "literature", "report", "validation", "workflow"]`

### `POST /api/interpret`

Ask Nexus a question. The default `DummyProvider` echoes the prompt; a
configured real provider returns model-generated text.

**Request:**

```json
{
  "question": "What is BRCA1?",
  "agent": "literature",
  "context": {}
}
```

**Response (shape with the offline `DummyProvider`):**

```json
{
  "answer": "[DummyProvider echo ...] Question: What is BRCA1? ...",
  "confidence": 0.6,
  "provider_model": "dummy/dummy-1",
  "citations": [],
  "contradictions": [],
  "recommended_next_step": "Run a complementary analysis to validate the unknown output.",
  "evidence_ids": []
}
```

### `POST /api/validate`

Validate a claim against retrieved evidence. Uses the `validation` agent.

**Request:**

```json
{
  "claim": "BRCA1 is unrelated to DNA repair.",
  "context": {}
}
```

**Response:** same JSON shape as `/api/interpret`. When matching documents
have been indexed, their `source_uri` values appear in `citations` (for
example `["pubmed:12345"]`).

### `POST /api/index`

Index a document into the RAG retriever.

**Request:**

```json
{
  "source_uri": "pubmed:12345",
  "title": "BRCA1 paper",
  "content": "BRCA1 is involved in DNA repair.",
  "metadata": {"pmid": "12345"}
}
```

**Response:**

```json
{
  "status": "indexed",
  "title": "BRCA1 paper",
  "uri": "pubmed:12345"
}
```

### `GET /api/search`

Search the RAG index.

**Query parameters:**

- `q` — search query
- `limit` — max results (default 5, range 1–100)

**Response:**

```json
{
  "query": "BRCA1",
  "results": [
    {
      "document_id": "doc_9a21ce66cbe8",
      "title": "BRCA1 paper",
      "source_uri": "pubmed:12345",
      "score": 1.6931471805599454,
      "snippet": "BRCA1 is involved in DNA repair.",
      "citation": "Unknown authors (n.d.). BRCA1 paper. unknown journal. PMID:12345."
    }
  ]
}
```

### `POST /api/biokit`

Run a registered BioKit program. Requires the `quickstart()` bridge setup
described above.

**Request:**

```json
{
  "program": "gc_content",
  "inputs": {"sequence": "ATGGCAGGTGACCCGTGA"}
}
```

**Response:**

```json
{
  "program": "gc_content",
  "outputs": {
    "gc_fraction": 0.6111111111111112,
    "gc_percentage": 61.111111111111114,
    "length": 18
  },
  "fingerprint": "edbce2b7d9138b2ba1558788ca44d843b7bf11a5ca996c6146233e4c4bcb19e8",
  "experimental": false
}
```

`experimental` is `true` for programs listed in the EXPERIMENTAL registry
(`biokit/experimental.py`, documented in `docs/experimental.md`), such as
`design_primer`.

### `POST /api/report`

Generate a Markdown report from a list of questions.

**Request:**

```json
{
  "title": "BRCA1 study",
  "questions": ["What is BRCA1?", "How does it repair DNA?"]
}
```

**Response:**

```json
{
  "title": "BRCA1 study",
  "markdown": "# BRCA1 study\n\n## Summary\n...",
  "n_sections": 4
}
```

`n_sections` counts the Summary, one Finding section per question, and
Methods (for example 3 sections for one question, 4 for two).

### Scientific pipeline endpoints

- `GET /api/bionexus/health` — pipeline health and version.
- `POST /api/bionexus/analyze` — run the end-to-end scientific analysis
  pipeline for a query.
- `GET /api/bionexus/graph/{analysis_id}` — knowledge graph for an analysis.
- `GET /api/bionexus/evidence/{analysis_id}` — evidence list for an analysis.
- `GET /api/bionexus/literature/{analysis_id}` — literature results.
- `GET /api/bionexus/structures/{analysis_id}` — structure results.

These endpoints may call external knowledge sources depending on the query.

## Embedding the API in another FastAPI app

```python
from fastapi import FastAPI
from nexus.api.app import app as nexus_app, set_nexus
from nexus.sdk import quickstart
from nexus.providers.dummy import DummyProvider

main_app = FastAPI()
set_nexus(quickstart(provider=DummyProvider()))
main_app.mount("/nexus", nexus_app)
```
