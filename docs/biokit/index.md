# BioKit 2.0

**BioKit 2.0** is a deterministic Python toolkit for biological sequence
analysis, genomics, structural bioinformatics, population genetics, primer and
CRISPR design helpers, phylogenetics, and machine-learning utilities for
biology. It is the deterministic substrate of the BioNexus platform.

## Highlights

- **23 subpackages** implementing sequence analysis, I/O, alignment, assembly,
  annotation, ORF finding, translation, codon usage, k-mers, motifs, BLAST
  parsing, primer design, RNA helpers, structural analysis, population
  genetics, CRISPR helpers, machine learning, phylogeny, restriction analysis,
  visualization, statistics, data models, and utilities
- **Python 3.10+** with type hints and `@dataclass(slots=True, frozen=True)`
  value types where applicable
- **NumPy-style docstrings** on much of the public API
- **Property-based tests** via Hypothesis alongside unit and integration tests
- **Biopython interop** — `BioSequence.to_seqrecord()` bridges to Biopython
- **CLI** via Typer (`biokit gc`, `biokit orfs`, `biokit translate`,
  `biokit version`)
- **MkDocs Material** documentation sources

Some modules and bridge programs are explicitly marked **EXPERIMENTAL**; see
[EXPERIMENTAL Features](experimental.md). They are deterministic but have not
been validated against independent references or published benchmarks.

## Quick install

```bash
git clone https://github.com/227182038-rgb/BioNexus-Flagship.git
cd BioNexus-Flagship
pip install -e ".[dev,ml,viz,docs]"
```

## Quick example

```python
from biokit.sequence import DNA
from biokit.orf import ORFFinder
from biokit.primer import design_primer

dna = DNA("ATGGCAGGTGACCCGTGA")
print(f"GC: {dna.gc_content:.2%}")
print(f"Protein: {dna.translate().sequence}")

orfs = ORFFinder(minimum_length=6).find(dna.sequence)
print(f"ORFs: {len(orfs)}")

# EXPERIMENTAL: primer scoring is heuristic and awaiting expert review.
primers = design_primer("ATGGCAGGTGACCCGTTGACCGTACGTAACGCATGCAGT")
print(f"Best primer: {primers[0].sequence} (Tm={primers[0].tm:.1f}°C)")
```

## CLI

```bash
biokit gc --sequence ATGGCAGGTGACCCGTGA
biokit orfs --sequence ATGGCAGGTGACCCGTGA --min-length 6
biokit translate --sequence ATGGCAGGTGACCCGTGA --frame 1
biokit version
```
