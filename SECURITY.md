# Security Policy

## Supported versions

BioNexus is currently in active development. Security fixes are applied to the
latest `main` branch only.

## Reporting a vulnerability

Please report security vulnerabilities **privately** through the repository's
GitHub Security Advisories ("Report a vulnerability") at
<https://github.com/227182038-rgb/BioNexus-Flagship/security/advisories/new>.
Do **not** open a public GitHub issue for security problems.

## What to include

- A description of the vulnerability and its impact
- Steps to reproduce (PoC if possible)
- Affected versions
- Suggested fix (optional)

We will acknowledge receipt within 48 hours and aim to publish a fix within
14 days for high-severity issues.

## Security controls and scope

BioKit and NEXUS process untrusted biological data (FASTA/FASTQ/GFF3/BED/PDB/
BLAST XML/PubMed XML/etc.) and NEXUS exposes an optional network API.

- **XML parsing:** `biokit.blast.parser` and `nexus.knowledge.pubmed` use
  `defusedxml` with `forbid_entities=True` and `forbid_external=True`.
  Benign NCBI DOCTYPE declarations are allowed (`forbid_dtd=False`) because
  real BLAST and PubMed responses include them; entity declarations and
  external entity references are rejected. Regression tests live in
  `tests/unit/test_xml_hardening.py`.
- **REST API:** set `BIO_NEXUS_API_KEY` to require `Authorization: Bearer` or
  `X-API-Key` authentication on `/api/*` requests. If unset, the API is
  unauthenticated and must not be exposed to untrusted networks directly.
  Request body size is capped (`BIO_NEXUS_API_MAX_REQUEST_BYTES`, default
  2 MiB), file-reading BioKit programs are confined to
  `BIO_NEXUS_API_INPUT_ROOT` with extension allowlists, and optional
  in-process rate limiting can be enabled with
  `BIO_NEXUS_RATE_LIMIT_ENABLED=true`. The rate limiter is not distributed.
- **Resource limits:** BioKit dispatch enforces configurable limits on
  sequence length, dynamic-programming cells, and payload size. These bound
  new invocations but do not preempt in-flight synchronous work.
- **Out of scope:** denial-of-service via inputs that stay within configured
  resource caps but still consume substantial CPU/memory; deployments that
  leave the API unauthenticated on an untrusted network.

## Known dependency risk acceptance

`pillow 13.0.0` is subject to `CVE-2026-137940` (ImageMath TIFF
denial-of-service) with no fixed release available at audit time. BioNexus
does not expose ImageMath/TIFF parsing through its public APIs. CI's
`pip-audit` step ignores this specific advisory with the risk documented in
`audit/SECURITY.md`; re-evaluate when a fixed pillow release is available.

## Secret handling

Never commit API keys, tokens, or credentials. Provider credentials are read
from environment variables (for example `OPENAI_API_KEY`,
`ANTHROPIC_API_KEY`, `GOOGLE_API_KEY`, `ZHIPUAI_API_KEY`,
`OPENROUTER_API_KEY`). If a secret is accidentally exposed, rotate it
immediately and report it privately.
