"""Tests for the provenance mutation benchmark.

Validates the Days 31-60 deliverable: single-nucleotide perturbation cascade
analysis (determinism + content-addressed sensitivity).
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

# benchmarks/ is a sibling of bionexus/ at the repo root; add it to the path so
# we can import provenance_mutation without installing it as a package.
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "benchmarks"))

from provenance_mutation import run_mutation_analysis


def test_mutation_is_deterministic() -> None:
    result = run_mutation_analysis(
        program_name="gc_content",
        sequence="ATGGCAGGTGACCCGTGA",
        position=2,
        mutant_base="C",
        n_runs=3,
    )
    assert result["deterministic"] is True


def test_single_nucleotide_change_changes_fingerprint() -> None:
    result = run_mutation_analysis(
        program_name="gc_content",
        sequence="ATGGCAGGTGACCCGTGA",
        position=2,
        mutant_base="C",
    )
    assert result["cascade_changed"] is True
    assert result["original_fingerprint"] != result["mutant_fingerprint"]
    assert len(result["original_fingerprint"]) == 64
    assert len(result["mutant_fingerprint"]) == 64


def test_same_base_mutation_yields_same_fingerprint() -> None:
    # Substituting a base with itself should not change the fingerprint.
    result = run_mutation_analysis(
        program_name="gc_content",
        sequence="ATGGCAGGTGACCCGTGA",
        position=2,
        mutant_base="G",  # already G at position 2
    )
    assert result["cascade_changed"] is False
    assert result["original_fingerprint"] == result["mutant_fingerprint"]


def test_unknown_program_raises() -> None:
    with pytest.raises(ValueError, match="unknown program"):
        run_mutation_analysis(
            program_name="not_a_real_program",
            sequence="ATGC",
            position=0,
            mutant_base="A",
        )


def test_out_of_range_position_raises() -> None:
    with pytest.raises(ValueError, match="out of range"):
        run_mutation_analysis(
            program_name="gc_content",
            sequence="ATGC",
            position=10,
            mutant_base="A",
        )


def test_result_contains_required_fields() -> None:
    result = run_mutation_analysis(
        program_name="find_orfs",
        sequence="ATGGCCATTGCA",
        position=3,
        mutant_base="T",
    )
    for key in (
        "program",
        "sequence_length",
        "position",
        "mutant_base",
        "deterministic",
        "cascade_changed",
        "original_fingerprint",
        "mutant_fingerprint",
        "original_outputs",
        "mutant_outputs",
    ):
        assert key in result, f"missing key {key!r}"


@pytest.mark.parametrize(
    "program_name",
    ["gc_content", "translate", "find_orfs", "needleman_wunsch", "sequence_complexity"],
)
def test_all_programs_deterministic_and_sensitive(program_name: str) -> None:
    result = run_mutation_analysis(
        program_name=program_name,
        sequence="ATGGCAGGTGACCCGTGA",
        position=4,
        mutant_base="C",
    )
    assert result["deterministic"] is True
    # Changing a base that's already the target base gives no cascade;
    # pick a position where it differs. position 4 is 'C', mutant 'C' -> no change.
    # So use a differing base.
    result2 = run_mutation_analysis(
        program_name=program_name,
        sequence="ATGGCAGGTGACCCGTGA",
        position=4,
        mutant_base="A",
    )
    assert result2["cascade_changed"] is True
