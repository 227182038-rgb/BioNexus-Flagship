"""Tests for biokit.orf."""

from __future__ import annotations

from biokit.orf import ORFFinder


def test_find_orfs_basic():
    finder = ORFFinder(minimum_length=6)
    orfs = finder.find("ATGGCAGGTGACCCGTGA")
    assert len(orfs) >= 1
    assert orfs[0].protein_sequence == "MAGDP"
    assert orfs[0].frame == 1
    assert orfs[0].strand == "+"


def test_no_orfs():
    finder = ORFFinder(minimum_length=6)
    orfs = finder.find("GCGCGCGCGCGC")
    assert orfs == []


def test_minimum_length_filter():
    finder = ORFFinder(minimum_length=100)
    orfs = finder.find("ATGGCAGGTGACCCGTGA")
    assert orfs == []


def test_minus_strand_coordinates_map_to_forward_sequence():
    # Forward sequence whose reverse complement is GG + ATGAAATAG + TTTTT.
    sequence = "AAAAA" + "CTATTTCAT" + "CC"
    orfs = ORFFinder(minimum_length=6).find(sequence)
    minus = [orf for orf in orfs if orf.strand == "-"]

    assert len(minus) == 1
    orf = minus[0]
    assert (orf.start, orf.end) == (5, 14)
    assert sequence[orf.start : orf.end] == "CTATTTCAT"
    assert orf.nucleotide_sequence == "ATGAAATAG"
    assert orf.protein_sequence == "MK"
