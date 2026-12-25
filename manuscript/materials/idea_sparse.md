# The Prime Directive: a verified architecture for AI-augmented bioinformatics

This is a research note describing BioNexus-Flagship, a unified Apache-2.0
platform that pairs BioKit 2.0 (deterministic bioinformatics) with NEXUS Ω
(AI-native biological interpretation) through a Bridge integration layer.

The central claim is architectural: AI-integrated scientific software should
enforce a hard, code-enforced boundary between deterministic biological
computation and probabilistic AI interpretation, rather than treating the two
as interchangeable or keeping them entirely separate. BioNexus implements this
as the "Prime Directive" (P1-P10 invariants):

- P1: BioKit computations are deterministic (identical inputs -> identical outputs).
- P2: BioKit outputs are content-addressed (SHA-256 fingerprint before any NEXUS claim can reference them).
- P3: NEXUS agents may not modify BioKit state (read-only Bridge adapters).
- P4: Claims require provenance chains tracing to source artifacts.
- P5: Deterministic claims carry no uncertainty envelope (confidence = 1.0).
- P6: AI-assisted claims must carry an uncertainty envelope.
- P7: Provenance chains are acyclic (CyclicProvenanceError).
- P8: Evidence is append-only and immutable.
- P9: Dual-use biosafety pre-screen runs before any agent dispatch.
- P10: EXPERIMENTAL features are quarantined and labeled in code, CLI, API, and docs.

BioKit 2.0 provides 23 deterministic subpackages (sequence, io, alignment,
assembly, BLAST, primer, CRISPR, popgen, structural, phylogeny, machine
learning, and more). NEXUS Ω provides 19 subpackages (engine, intelligence,
providers, agents, RAG, knowledge, memory, reports, and more). The Bridge
layer exposes 23 read-only BioKitProgram adapters and is the only place NEXUS
learns BioKit's concrete API.

Use only the supplied repository content as evidence: README.md,
docs/architecture/prime_directive.md, memory/prime-directive.md,
memory/claim-graph.md, memory/content-addressed-evidence.md,
biokit/experimental.py, bridge/biokit_programs.py, nexus/core/engine.py,
audit/PROGRESS.md, audit/PLAN.md, audit/ledger.json, benchmarks/reproducibility.py,
evals/hallucination_benchmark.json, memory/competitive-landscape.md,
memory/publication-roadmap.md, memory/local-repos.md, and RESEARCH_ROADMAP.md.
Do not import numerical claims, benchmarks, or citations from outside this set.
