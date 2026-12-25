"""BioNexus quick-utils — single-function convenience wrappers for all 23 BioKit programs.

Instead of writing::

    from bridge import quickstart
    nx = quickstart()
    output = nx.run_biokit("gc_content", {"sequence": seq})
    result = output.outputs["gc_percentage"]

you can now write::

    from quickutils import gc_content
    pct = gc_content(seq)

Each function returns the raw ``outputs`` dict (or a specific scalar when the
program has a single natural output).  The Nexus instance is created lazily on
first call and reused thereafter.

Example
-------
>>> from quickutils import gc_content, find_orfs, translate, parse_fasta
>>> gc = gc_content("ATGGCAGGTGACCCGTGA")
>>> gc["gc_percentage"]
55.56
>>> orfs = find_orfs("ATGGCAGGTGACCCGTGAATGAAACGTACGTTGA", minimum_length=6)
>>> orfs["count"] >= 1
True
>>> protein = translate("ATGGCAGGTGACCCGTGA")
>>> protein["protein"]
'MAGDP'

All BioKit programs are available as functions with the same name as the
registered program.  EXPERIMENTAL programs are marked in their docstrings.
"""

from __future__ import annotations

from typing import Any, cast

from bridge import quickstart

__all__ = [
    # Sequence
    "gc_content",
    "transcribe",
    "reverse_transcribe",
    "translate",
    # ORF
    "find_orfs",
    # Alignment
    "needleman_wunsch",
    "smith_waterman",
    "gotoh",
    # Assembly (EXPERIMENTAL)
    "debruijn_assemble",
    # Primer
    "design_primer",
    "tm",
    # CRISPR (EXPERIMENTAL)
    "design_guides",
    "find_off_targets",
    # BLAST
    "parse_blast_xml",
    # I/O
    "parse_fasta",
    "parse_gff3",
    "parse_bed",
    # PopGen
    "allele_stats",
    "hardy_weinberg_test",
    "fst",
    # Restriction
    "restriction_cut",
    # Statistics
    "sequence_complexity",
    # K-mers
    "kmer_count",
    # Helpers
    "nx",
    "list_programs",
]

# ---------------------------------------------------------------------------
# Lazy Nexus instance
# ---------------------------------------------------------------------------

_nx: Any = None


def _get_nx() -> Any:
    """Return a lazily-created, cached Nexus instance with all programs registered."""
    global _nx
    if _nx is None:
        _nx = quickstart()
    return _nx


def nx() -> Any:
    """Return the shared Nexus instance (creates it on first call)."""
    return _get_nx()


def list_programs() -> list[str]:
    """Return the sorted list of all registered BioKit program names."""
    from bridge.biokit_programs import BioKitProgramRegistry

    return BioKitProgramRegistry.list_programs()


# ---------------------------------------------------------------------------
# Sequence programs
# ---------------------------------------------------------------------------


def gc_content(sequence: str) -> dict[str, Any]:
    """Compute GC fraction and percentage of a DNA/RNA sequence.

    Returns: ``{"gc_fraction": float, "gc_percentage": float, "length": int}``
    """
    return cast(dict[str, Any], _get_nx().run_biokit("gc_content", {"sequence": sequence})["outputs"])


def transcribe(sequence: str) -> dict[str, Any]:
    """Transcribe DNA to mRNA (T -> U).

    Returns: ``{"rna": str}``
    """
    return cast(dict[str, Any], _get_nx().run_biokit("transcribe", {"sequence": sequence})["outputs"])


def reverse_transcribe(sequence: str) -> dict[str, Any]:
    """Reverse-transcribe RNA to DNA (U -> T).

    Returns: ``{"dna": str}``
    """
    return cast(dict[str, Any], _get_nx().run_biokit("reverse_transcribe", {"sequence": sequence})["outputs"])


def translate(sequence: str, frame: int = 1, stop_at_stop: bool = True) -> dict[str, Any]:
    """Translate a nucleotide sequence to a protein.

    Parameters
    ----------
    sequence : str
        DNA or RNA sequence.
    frame : int
        Reading frame (1, 2, or 3). Default 1.
    stop_at_stop : bool
        Stop at first stop codon. Default True.

    Returns: ``{"protein": str}``
    """
    return cast(dict[str, Any], _get_nx().run_biokit(
        "translate",
        {"sequence": sequence, "frame": frame, "stop_at_stop": stop_at_stop},
    )["outputs"])


# ---------------------------------------------------------------------------
# ORF programs
# ---------------------------------------------------------------------------


def find_orfs(sequence: str, minimum_length: int = 30) -> dict[str, Any]:
    """Find open reading frames in six frames.

    Parameters
    ----------
    sequence : str
        DNA sequence.
    minimum_length : int
        Minimum ORF length in nucleotides. Default 30.

    Returns: ``{"orfs": list[dict], "count": int}``
    """
    return cast(dict[str, Any], _get_nx().run_biokit(
        "find_orfs", {"sequence": sequence, "minimum_length": minimum_length}
    )["outputs"])


# ---------------------------------------------------------------------------
# Alignment programs
# ---------------------------------------------------------------------------


def needleman_wunsch(
    seq1: str, seq2: str, match: int = 1, mismatch: int = -1, gap: int = -2
) -> dict[str, Any]:
    """Global sequence alignment (Needleman-Wunsch).

    Returns alignment score, aligned sequences, matches, mismatches, gaps,
    identity, and length.
    """
    return cast(dict[str, Any], _get_nx().run_biokit(
        "needleman_wunsch",
        {"seq1": seq1, "seq2": seq2, "match": match, "mismatch": mismatch, "gap": gap},
    )["outputs"])


def smith_waterman(
    seq1: str, seq2: str, match: int = 2, mismatch: int = -1, gap: int = -2
) -> dict[str, Any]:
    """Local sequence alignment (Smith-Waterman).

    Same inputs/outputs as needleman_wunsch.
    """
    return cast(dict[str, Any], _get_nx().run_biokit(
        "smith_waterman",
        {"seq1": seq1, "seq2": seq2, "match": match, "mismatch": mismatch, "gap": gap},
    )["outputs"])


def gotoh(
    seq1: str,
    seq2: str,
    match: int = 1,
    mismatch: int = -1,
    gap_open: int = -5,
    gap_extend: int = -1,
) -> dict[str, Any]:
    """Global alignment with affine gap penalties (Gotoh).

    Same outputs as needleman_wunsch.
    """
    return cast(dict[str, Any], _get_nx().run_biokit(
        "gotoh",
        {
            "seq1": seq1,
            "seq2": seq2,
            "match": match,
            "mismatch": mismatch,
            "gap_open": gap_open,
            "gap_extend": gap_extend,
        },
    )["outputs"])


# ---------------------------------------------------------------------------
# Assembly (EXPERIMENTAL)
# ---------------------------------------------------------------------------


def debruijn_assemble(reads: list[str], k: int = 21) -> dict[str, Any]:
    """EXPERIMENTAL: Assemble reads using a De Bruijn graph (greedy heuristic).

    Not validated against a reference genome. Use for exploration only.
    """
    return cast(dict[str, Any], _get_nx().run_biokit(
        "debruijn_assemble", {"reads": reads, "k": k}
    )["outputs"])


# ---------------------------------------------------------------------------
# Primer design programs
# ---------------------------------------------------------------------------


def design_primer(
    template: str,
    length: int = 20,
    tm_target: float = 60.0,
    gc_min: float = 0.4,
    gc_max: float = 0.6,
    max_self_comp: int = 4,
    min_score: float = 0.0,
    scan_reverse: bool = True,
) -> dict[str, Any]:
    """EXPERIMENTAL: Design PCR primers for a template (heuristic scoring).

    Not independently validated. Use for exploration only.
    """
    return cast(dict[str, Any], _get_nx().run_biokit(
        "design_primer",
        {
            "template": template,
            "length": length,
            "tm_target": tm_target,
            "gc_min": gc_min,
            "gc_max": gc_max,
            "max_self_comp": max_self_comp,
            "min_score": min_score,
            "scan_reverse": scan_reverse,
        },
    )["outputs"])


def tm(
    sequence: str,
    method: str = "nearest_neighbor",
    na_conc: float = 50.0,
    primer_conc: float = 250.0,
) -> dict[str, Any]:
    """Compute melting temperature using one of three methods.

    Parameters
    ----------
    sequence : str
        Primer sequence.
    method : str
        "wallace", "gc", or "nearest_neighbor". Default "nearest_neighbor".
    na_conc : float
        Sodium concentration in mM. Default 50.0.
    primer_conc : float
        Primer concentration in nM. Default 250.0.

    Returns: ``{"tm": float, "method": str}``
    """
    return cast(dict[str, Any], _get_nx().run_biokit(
        "tm",
        {
            "sequence": sequence,
            "method": method,
            "na_conc": na_conc,
            "primer_conc": primer_conc,
        },
    )["outputs"])


# ---------------------------------------------------------------------------
# CRISPR programs (EXPERIMENTAL)
# ---------------------------------------------------------------------------


def design_guides(
    sequence: str,
    guide_length: int = 20,
    pam_pattern: str = "NGG",
    min_score: float = 0.0,
) -> dict[str, Any]:
    """EXPERIMENTAL: Design CRISPR sgRNAs for a target sequence (ad hoc score).

    Guide score is an ad hoc GC/TTTT heuristic. Not independently validated.
    """
    return cast(dict[str, Any], _get_nx().run_biokit(
        "design_guides",
        {
            "sequence": sequence,
            "guide_length": guide_length,
            "pam_pattern": pam_pattern,
            "min_score": min_score,
        },
    )["outputs"])


def find_off_targets(
    guide: dict[str, Any],
    reference: str,
    max_mismatches: int = 3,
) -> dict[str, Any]:
    """EXPERIMENTAL: Find off-target sites for a guide RNA (Hamming-only).

    Off-target search uses Hamming distance only. Not independently validated.
    """
    return cast(dict[str, Any], _get_nx().run_biokit(
        "find_off_targets",
        {"guide": guide, "reference": reference, "max_mismatches": max_mismatches},
    )["outputs"])


# ---------------------------------------------------------------------------
# BLAST programs
# ---------------------------------------------------------------------------


def parse_blast_xml(
    path: str,
    max_evalue: float | None = None,
    min_identity: float | None = None,
) -> dict[str, Any]:
    """Parse a BLAST XML result file with optional filtering.

    Parameters
    ----------
    path : str
        Path to BLAST XML file.
    max_evalue : float, optional
        Maximum E-value filter.
    min_identity : float, optional
        Minimum percent identity filter.

    Returns: ``{"records": list[dict], "total_hits": int}``
    """
    inputs: dict[str, Any] = {"path": path}
    if max_evalue is not None:
        inputs["max_evalue"] = max_evalue
    if min_identity is not None:
        inputs["min_identity"] = min_identity
    return cast(dict[str, Any], _get_nx().run_biokit("parse_blast_xml", inputs)["outputs"])


# ---------------------------------------------------------------------------
# I/O programs
# ---------------------------------------------------------------------------


def parse_fasta(source: str) -> dict[str, Any]:
    """Parse a FASTA file or text.

    Parameters
    ----------
    source : str
        File path or raw FASTA text (starting with '>').

    Returns: ``{"records": list[dict], "count": int}``
    """
    return cast(dict[str, Any], _get_nx().run_biokit("parse_fasta", {"source": source})["outputs"])


def parse_gff3(source: str) -> dict[str, Any]:
    """Parse a GFF3 file or text.

    Parameters
    ----------
    source : str
        File path or raw GFF3 text.

    Returns: ``{"features": list[dict], "count": int}``
    """
    return cast(dict[str, Any], _get_nx().run_biokit("parse_gff3", {"source": source})["outputs"])


def parse_bed(source: str) -> dict[str, Any]:
    """Parse a BED file or text.

    Parameters
    ----------
    source : str
        File path or raw BED text.

    Returns: ``{"features": list[dict], "count": int}``
    """
    return cast(dict[str, Any], _get_nx().run_biokit("parse_bed", {"source": source})["outputs"])


# ---------------------------------------------------------------------------
# Population genetics programs
# ---------------------------------------------------------------------------


def allele_stats(genotypes: list[list[str]]) -> dict[str, Any]:
    """Compute allele frequencies and heterozygosity for a single locus.

    Parameters
    ----------
    genotypes : list of [allele1, allele2] pairs

    Returns: ``{"allele_freqs": dict, "observed_heterozygosity": float,
    "expected_heterozygosity": float, "num_genotypes": int, "num_alleles": int}``
    """
    return cast(dict[str, Any], _get_nx().run_biokit("allele_stats", {"genotypes": genotypes})["outputs"])


def hardy_weinberg_test(genotypes: list[list[str]]) -> dict[str, Any]:
    """Chi-square test for Hardy-Weinberg equilibrium.

    Parameters
    ----------
    genotypes : list of [allele1, allele2] pairs

    Returns: ``{"chi2": float, "p_value": float}``
    """
    return cast(dict[str, Any], _get_nx().run_biokit("hardy_weinberg_test", {"genotypes": genotypes})[
        "outputs"
    ])


def fst(populations: list[list[list[str]]]) -> dict[str, Any]:
    """Compute F_ST via Weir & Cockerham (1984).

    Parameters
    ----------
    populations : list of populations, each a list of [a1, a2] genotypes

    Returns: ``{"fst": float}``
    """
    return cast(dict[str, Any], _get_nx().run_biokit("fst", {"populations": populations})["outputs"])


# ---------------------------------------------------------------------------
# Restriction enzyme programs
# ---------------------------------------------------------------------------


def restriction_cut(enzyme_name: str, sequence: str) -> dict[str, Any]:
    """Find restriction enzyme cut sites in a sequence.

    Parameters
    ----------
    enzyme_name : str
        Enzyme name (e.g. "EcoRI").
    sequence : str
        DNA sequence.

    Returns: ``{"cut_positions": list[int], "count": int}``
    """
    return cast(dict[str, Any], _get_nx().run_biokit(
        "restriction_cut", {"enzyme_name": enzyme_name, "sequence": sequence}
    )["outputs"])


# ---------------------------------------------------------------------------
# Statistics programs
# ---------------------------------------------------------------------------


def sequence_complexity(sequence: str) -> dict[str, Any]:
    """Compute Shannon entropy of a sequence (in bits).

    Returns: ``{"complexity": float}``
    """
    return cast(dict[str, Any], _get_nx().run_biokit("sequence_complexity", {"sequence": sequence})[
        "outputs"
    ])


# ---------------------------------------------------------------------------
# K-mer programs
# ---------------------------------------------------------------------------


def kmer_count(sequence: str, k: int) -> dict[str, Any]:
    """Count k-mers in a sequence.

    Parameters
    ----------
    sequence : str
        Input sequence.
    k : int
        K-mer length.

    Returns: ``{"kmers": list[dict], "unique_count": int, "total_count": int}``
    """
    return cast(dict[str, Any], _get_nx().run_biokit("kmer_count", {"sequence": sequence, "k": k})[
        "outputs"
    ])


# ---------------------------------------------------------------------------
# High-level convenience pipelines
# ---------------------------------------------------------------------------


def gc_and_orfs(sequence: str, min_orf_length: int = 6) -> dict[str, Any]:
    """Run GC content + ORF detection in one call.

    Returns a combined dict with both results.
    """
    gc = gc_content(sequence)
    orfs = find_orfs(sequence, minimum_length=min_orf_length)
    return {
        "sequence_length": gc["length"],
        "gc_percentage": gc["gc_percentage"],
        "gc_fraction": gc["gc_fraction"],
        "orf_count": orfs["count"],
        "orfs": orfs["orfs"],
    }


def translate_all_orfs(sequence: str, min_orf_length: int = 6) -> list[dict[str, Any]]:
    """Find ORFs and translate each one to protein.

    Returns a list of dicts with ORF coordinates and translated protein.
    """
    orfs_result = find_orfs(sequence, minimum_length=min_orf_length)
    translated = []
    for orf in orfs_result["orfs"]:
        prot = translate(orf["nucleotide_sequence"])
        translated.append(
            {
                "start": orf["start"],
                "end": orf["end"],
                "frame": orf["frame"],
                "strand": orf["strand"],
                "nucleotide_sequence": orf["nucleotide_sequence"],
                "protein_sequence": prot["protein"],
                "protein_length": len(prot["protein"]),
            }
        )
    return translated


def fasta_gc_report(source: str) -> list[dict[str, Any]]:
    """Parse a FASTA file and compute GC content for every record.

    Returns a list of dicts with record id, description, length, and GC%.
    """
    parsed = parse_fasta(source)
    report = []
    for record in parsed["records"]:
        gc = gc_content(record["sequence"])
        report.append(
            {
                "id": record["id"],
                "description": record.get("description", ""),
                "length": gc["length"],
                "gc_percentage": gc["gc_percentage"],
                "gc_fraction": gc["gc_fraction"],
            }
        )
    return report

