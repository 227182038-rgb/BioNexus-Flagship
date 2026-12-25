# Changelog

This file records the historical standalone BioKit 2.0 snapshot. It is not a
claim about the current test count, coverage, or lint status of the unified
BioNexus repository; see the generated audit reports for measured values.

## 2.0.0 (2025)

Historical standalone rewrite snapshot:

- 23 subpackages (see the module list below)
- Modern Python 3.10+ with type hints and `@dataclass(slots=True, frozen=True)`
- NumPy-style docstrings with usage examples on much of the public API
- Property-based tests via Hypothesis alongside unit tests
- Biopython interop via `BioSequence.to_seqrecord()`
- CLI via Typer with rich terminal output
- MkDocs Material documentation

### Modules added

- `biokit.sequence` — `BioSequence` value type, `DNA`/`RNA`/`Protein` subclasses
- `biokit.io` — FASTA, FASTQ, GFF3, BED, GenBank parsers/writers
- `biokit.alignment` — Needleman-Wunsch, Smith-Waterman, Gotoh (affine gaps)
- `biokit.assembly` — De Bruijn graph, OLC assemblers, N50/L50/N90 (EXPERIMENTAL)
- `biokit.annotation` — Feature orchestration across formats
- `biokit.orf` — Six-frame ORF finding
- `biokit.translation` — Codon-based translation
- `biokit.codon` — Codon usage analysis (RSCU, CAI; EXPERIMENTAL)
- `biokit.kmers` — K-mer counting and indexing
- `biokit.motifs` — Motif finding
- `biokit.blast` — BLAST XML/tabular parsing, local BLAST+ runner
- `biokit.primer` — Primer design with Wallace/GC/NN Tm estimators (EXPERIMENTAL)
- `biokit.rna` — Transcription, reverse transcription
- `biokit.structural` — PDB parsing, RMSD, Kabsch superposition (secondary-structure fractions EXPERIMENTAL)
- `biokit.popgen` — HWE, F_ST (Weir-Cockerham), linkage disequilibrium (LD EXPERIMENTAL)
- `biokit.crispr` — sgRNA design, off-target search (EXPERIMENTAL)
- `biokit.machine_learning` — Classifiers, clustering, PCA, encoders, metrics (EXPERIMENTAL)
- `biokit.phylogeny` — Tree, UPGMA, Robinson-Foulds, Newick (EXPERIMENTAL)
- `biokit.restriction` — Restriction enzyme analysis
- `biokit.visualization` — Matplotlib plots, dotplots
- `biokit.statistics` — GC content, composition, sequence complexity
- `biokit.models` — Shared data models
- `biokit.utils` — I/O and sequence utilities
