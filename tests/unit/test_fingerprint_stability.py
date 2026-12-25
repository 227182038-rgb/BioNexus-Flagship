"""Fingerprint-stability tests for all 23 registered BioKit programs.

Implements the Prime Directive invariants:

- P1 (determinism): the same program run with the same inputs produces a
  bit-identical content fingerprint across N runs, in the same environment.
- P2 (content-addressed evidence): changing any component of (program,
  inputs, outputs) yields a different fingerprint, so evidence is
  content-addressed and tamper-evident.

These tests concretise the roadmap's Days 0-30 deliverable:
"Fingerprint stability tests for all 23 programs."
"""

from __future__ import annotations

import hashlib
import json
from typing import Any

import pytest
from bridge.biokit_programs import PROGRAMS, BioKitProgramRegistry

BIOKIT_VERSION = "2.0.0"
N_RUNS = 5


def _canonical(obj: Any) -> str:
    """Deterministic JSON serialisation for fingerprinting."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def _program_fingerprint(
    program_name: str,
    inputs: dict[str, Any],
    outputs: dict[str, Any],
) -> str:
    """Prime Directive P2 fingerprint: SHA-256(program ∥ inputs ∥ outputs ∥ version)."""
    payload = {
        "program": program_name,
        "inputs": inputs,
        "outputs": outputs,
        "biokit_version": BIOKIT_VERSION,
    }
    return hashlib.sha256(_canonical(payload).encode("utf-8")).hexdigest()


# ── Per-program test inputs (mirrors benchmarks/reproducibility.py) ───────
# Each entry: (inputs, mutated_inputs) where mutated_inputs differs in exactly
# one component so that P2 sensitivity can be asserted.

PROGRAM_TEST_INPUTS: dict[str, tuple[dict[str, Any], dict[str, Any]]] = {
    # Sequence
    "gc_content": (
        {"sequence": "ATGGCAGGTGACCCGTGA"},
        {"sequence": "ATGGCAGGTGACCCGTCG"},
    ),
    "transcribe": (
        {"sequence": "ATGGCAGGTGACCCGTGA"},
        {"sequence": "ATGGCAGGTGACCCGTCG"},
    ),
    "reverse_transcribe": (
        {"sequence": "AUGGCAGGUGACCCGUGA"},
        {"sequence": "AUGGCAGGUGACCCGUCG"},
    ),
    "translate": (
        {"sequence": "ATGGCAGGTGACCCGTGA", "frame": 1, "stop_at_stop": True},
        {"sequence": "ATGGCAGGTGACCCGTGA", "frame": 2, "stop_at_stop": True},
    ),
    # ORF
    "find_orfs": (
        {"sequence": "ATGGCAGGTGACCCGTGAATGAAACGTACGTTGA", "minimum_length": 6},
        {"sequence": "ATGGCAGGTGACCCGTGAATGAAACGTACGTTGA", "minimum_length": 9},
    ),
    # Alignment
    "needleman_wunsch": (
        {"seq1": "ATGGCAGGT", "seq2": "ATGGCAGGT", "match": 1, "mismatch": -1, "gap": -2},
        {"seq1": "ATGGCAGGT", "seq2": "ATGGCAGGA", "match": 1, "mismatch": -1, "gap": -2},
    ),
    "smith_waterman": (
        {"seq1": "ATGGCAGGT", "seq2": "ATGGCAGGT", "match": 2, "mismatch": -1, "gap": -2},
        {"seq1": "ATGGCAGGT", "seq2": "ATGGCAGGA", "match": 2, "mismatch": -1, "gap": -2},
    ),
    "gotoh": (
        {"seq1": "ATGGCAGGT", "seq2": "ATGGCAGGT", "match": 1, "mismatch": -1, "gap_open": -5, "gap_extend": -1},
        {"seq1": "ATGGCAGGT", "seq2": "ATGGCAGGA", "match": 1, "mismatch": -1, "gap_open": -5, "gap_extend": -1},
    ),
    # Assembly (EXPERIMENTAL)
    "debruijn_assemble": (
        {"reads": ["ATGGCAGGTGAC", "GCAGGTGACCCG", "GGTGACCCGTTGA"], "k": 5},
        {"reads": ["ATGGCAGGTGAC", "GCAGGTGACCCG", "GGTGACCCGTTG"], "k": 5},
    ),
    # Primer (EXPERIMENTAL)
    "design_primer": (
        {"template": "ATGGCAGGTGACCCGTGAATGAAACGTACGTTGA", "length": 20, "tm_target": 60.0},
        {"template": "ATGGCAGGTGACCCGTGAATGAAACGTACGTTGC", "length": 20, "tm_target": 60.0},
    ),
    "tm": (
        {"sequence": "ATGGCAGGTGACCCGTGA", "method": "wallace"},
        {"sequence": "ATGGCAGGTGACCCGTCG", "method": "wallace"},
    ),
    # CRISPR (EXPERIMENTAL)
    "design_guides": (
        {
            "sequence": "ATGGCAGGTGACCCGTTGACCGGTAACGCATGCAGTGGACCTAGGACGTACGTTAAGGATGCAAATGGCAGGTGACCCGTGATAAGG",
            "guide_length": 20,
            "pam_pattern": "NGG",
        },
        {
            "sequence": "ATGGCAGGTGACCCGTTGACCGGTAACGCATGCAGTGGACCTAGGACGTACGTTAAGGATGCAAATGGCAGGTGACCCGTGATAAGC",
            "guide_length": 20,
            "pam_pattern": "NGG",
        },
    ),
    "find_off_targets": (
        {
            "guide": {"spacer": "ATGGCAGGTGACCCGTGA", "pam": "NGG", "strand": "+", "position": 1},
            "reference": "ATGGCAGGTGACCCGTTGACCGGTAACGCATGCAGTGGACCTAGGACGTACGTTAAGGATGCAAATGGCAGGTGACCCGTGATAAGG",
            "max_mismatches": 3,
        },
        {
            "guide": {"spacer": "ATGGCAGGTGACCCGTGA", "pam": "NGG", "strand": "+", "position": 1},
            "reference": "ATGGCAGGTGACCCGTTGACCGGTAACGCATGCAGTGGACCTAGGACGTACGTTAAGGATGCAAATGGCAGGTGACCCGTGATAAGC",
            "max_mismatches": 3,
        },
    ),
    # BLAST / I/O (file-backed)
    "parse_blast_xml": (
        {"path": "tests/data/blast_sample.xml"},
        {"path": "tests/data/sample.fasta"},
    ),
    "parse_fasta": (
        {"source": "tests/data/sample.fasta"},
        {"source": "tests/data/sample.bed"},
    ),
    "parse_gff3": (
        {"source": "tests/data/sample.gff3"},
        {"source": "tests/data/sample.fasta"},
    ),
    "parse_bed": (
        {"source": "tests/data/sample.bed"},
        {"source": "tests/data/sample.fasta"},
    ),
    # PopGen
    "allele_stats": (
        {"genotypes": [["A", "A"], ["A", "a"], ["a", "a"]]},
        {"genotypes": [["A", "A"], ["A", "A"], ["a", "a"]]},
    ),
    "hardy_weinberg_test": (
        {"genotypes": [["A", "A"], ["A", "a"], ["a", "a"]]},
        {"genotypes": [["A", "A"], ["A", "A"], ["a", "a"]]},
    ),
    "fst": (
        {"populations": [[["A", "A"], ["A", "a"]], [["a", "a"], ["a", "A"]]]},
        {"populations": [[["A", "A"], ["A", "A"]], [["a", "a"], ["a", "A"]]]},
    ),
    # Restriction
    "restriction_cut": (
        {"enzyme_name": "EcoRI", "sequence": "GAATTC"},
        {"enzyme_name": "EcoRI", "sequence": "GAATTG"},
    ),
    # Statistics
    "sequence_complexity": (
        {"sequence": "ATGGCAGGTGACCCGTGA"},
        {"sequence": "ATGGCAGGTGACCCGTCG"},
    ),
    # K-mers
    "kmer_count": (
        {"sequence": "ATGGCAGGTGACCCGTGA", "k": 4},
        {"sequence": "ATGGCAGGTGACCCGTGA", "k": 5},
    ),
}


def _run_program(program_name: str, inputs: dict[str, Any]) -> dict[str, Any]:
    """Run a registered BioKit program and return its outputs."""
    cls = BioKitProgramRegistry.get(program_name)
    instance = cls()
    return instance.run(inputs)


# ── P1: determinism ───────────────────────────────────────────────────────


@pytest.mark.parametrize("program_name", sorted(PROGRAMS.keys()))
def test_program_fingerprint_is_stable_across_runs(program_name: str) -> None:
    """P1: identical program + inputs -> identical fingerprint across N runs."""
    inputs = PROGRAM_TEST_INPUTS[program_name][0]
    fingerprints = [
        _program_fingerprint(program_name, inputs, _run_program(program_name, inputs))
        for _ in range(N_RUNS)
    ]
    assert len(set(fingerprints)) == 1, (
        f"P1 violation: {program_name} produced {len(set(fingerprints))} "
        f"distinct fingerprints across {N_RUNS} runs"
    )


@pytest.mark.parametrize("program_name", sorted(PROGRAMS.keys()))
def test_program_output_is_stable_across_runs(program_name: str) -> None:
    """P1: identical program + inputs -> identical raw outputs across N runs."""
    inputs = PROGRAM_TEST_INPUTS[program_name][0]
    outputs_list = [_run_program(program_name, inputs) for _ in range(N_RUNS)]
    first = _canonical(outputs_list[0])
    for out in outputs_list[1:]:
        assert _canonical(out) == first, (
            f"P1 violation: {program_name} produced non-identical outputs across runs"
        )


# ── P2: content-addressed evidence ────────────────────────────────────────

_FILE_BACKED = {"parse_blast_xml", "parse_fasta", "parse_gff3", "parse_bed"}


@pytest.mark.parametrize(
    "program_name",
    sorted(p for p in PROGRAMS if p not in _FILE_BACKED),
)
def test_fingerprint_changes_when_inputs_change(program_name: str) -> None:
    """P2: changing an input component changes the content fingerprint."""
    inputs, mutated = PROGRAM_TEST_INPUTS[program_name]
    fp_original = _program_fingerprint(
        program_name, inputs, _run_program(program_name, inputs)
    )
    fp_mutated = _program_fingerprint(
        program_name, mutated, _run_program(program_name, mutated)
    )
    assert fp_original != fp_mutated, (
        f"P2 violation: {program_name} fingerprint did not change when inputs changed"
    )


@pytest.mark.parametrize("program_name", sorted(_FILE_BACKED))
def test_file_backed_program_fingerprint_depends_on_path(
    program_name: str, tmp_path
) -> None:
    """P2 for file-backed programs: different file content -> different fingerprint.

    Uses ``tmp_path`` to write a second valid fixture so the mutation stays
    format-correct while still changing the content fingerprint.
    """
    # Committed fixture input key differs per program.
    path_key = "path" if program_name == "parse_blast_xml" else "source"
    committed = PROGRAM_TEST_INPUTS[program_name][0]
    fp_committed = _program_fingerprint(
        program_name,
        committed,
        _run_program(program_name, committed),
    )

    # Write a second, format-valid file with different content (proper extension).
    ext = {
        "parse_blast_xml": ".xml",
        "parse_fasta": ".fasta",
        "parse_gff3": ".gff3",
        "parse_bed": ".bed",
    }[program_name]
    alt = tmp_path / ("alt" + ext)
    if program_name == "parse_blast_xml":
        alt.write_text(
            "<BlastOutput><BlastOutput_iterations>"
            "<Iteration><Iteration_hits><Hit><Hit_def>other</Hit_def></Hit>"
            "</Iteration_hits></Iteration></BlastOutput_iterations></BlastOutput>"
        )
    elif program_name == "parse_fasta":
        alt.write_text(">alt\nGGGCCC\n")
    elif program_name == "parse_gff3":
        alt.write_text("##gff-version 3\nchr1\tsource\tgene\t1\t10\t.\t+\t.\tgene_id alt\n")
    else:  # parse_bed
        alt.write_text("chr1\t0\t10\talt\t0\t+\n")

    mutated = {**committed, path_key: str(alt)}
    fp_alt = _program_fingerprint(
        program_name, mutated, _run_program(program_name, mutated)
    )
    assert fp_committed != fp_alt, (
        f"P2 violation: {program_name} fingerprint did not change when file content changed"
    )


@pytest.mark.parametrize("program_name", sorted(PROGRAMS.keys()))
def test_different_programs_yield_different_fingerprints(program_name: str) -> None:
    """P2: distinct programs produce distinct fingerprints for comparable inputs."""
    inputs = PROGRAM_TEST_INPUTS[program_name][0]
    fp = _program_fingerprint(program_name, inputs, _run_program(program_name, inputs))
    other = next(p for p in sorted(PROGRAMS.keys()) if p != program_name)
    # Use the other program's own inputs for a fair comparison.
    other_inputs = PROGRAM_TEST_INPUTS[other][0]
    fp_other = _program_fingerprint(
        other, other_inputs, _run_program(other, other_inputs)
    )
    assert fp != fp_other, (
        f"P2 violation: {program_name} and {other} collided on fingerprint"
    )


__all__ = ["PROGRAM_TEST_INPUTS", "_program_fingerprint", "_canonical"]
