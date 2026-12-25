"""Tests for biokit.popgen."""

from __future__ import annotations

import pytest
from biokit.exceptions import PopGenError
from biokit.popgen import (
    allele_frequencies,
    allele_stats,
    expected_heterozygosity,
    hardy_weinberg_test,
    linkage_disequilibrium,
    observed_heterozygosity,
    weir_cockerham_fst,
)


def test_allele_frequencies_basic():
    assert allele_frequencies([("A", "A"), ("A", "a"), ("a", "a")]) == {"A": 0.5, "a": 0.5}


def test_allele_frequencies_empty():
    assert allele_frequencies([]) == {}


def test_allele_frequencies_invalid_tuple():
    with pytest.raises(PopGenError):
        allele_frequencies([("A", "B", "C")])


def test_observed_heterozygosity():
    assert observed_heterozygosity([("A", "A"), ("A", "a"), ("a", "a")]) == pytest.approx(1 / 3)


def test_expected_heterozygosity():
    assert expected_heterozygosity([("A", "A"), ("A", "a"), ("a", "a")]) == pytest.approx(0.5)


def test_allele_stats():
    stats = allele_stats([("A", "A"), ("A", "a"), ("a", "a")])
    assert stats.num_genotypes == 3
    assert stats.num_alleles == 2


def test_hardy_weinberg_returns_p_in_range():
    genotypes = [("A", "A")] * 25 + [("A", "a")] * 50 + [("a", "a")] * 25
    chi2, p = hardy_weinberg_test(genotypes)
    assert 0.0 <= p <= 1.0


def test_hardy_weinberg_df_biallelic_regression():
    """Regression for lead L-09: df must be k(k-1)/2 = 1 for a biallelic locus.

    Derivation: k alleles give k(k+1)/2 genotype classes; allele frequencies
    estimated from the same sample consume (k-1) free parameters, so
    df = k(k+1)/2 - 1 - (k-1) = k(k-1)/2.
    """
    from scipy import stats as scipy_stats

    genotypes = [
        ("A", "A"), ("A", "T"), ("A", "T"), ("T", "T"), ("A", "A"),
        ("A", "T"), ("A", "A"), ("A", "A"), ("T", "T"), ("A", "T"),
    ]
    chi2, p = hardy_weinberg_test(genotypes)
    expected_p = float(scipy_stats.chi2.sf(chi2, 1))
    assert p == pytest.approx(expected_p, abs=1e-9)


def test_hardy_weinberg_df_multiallelic_regression():
    """Regression for lead L-09: df must be k(k-1)/2 = 3 for k = 3 alleles."""
    from scipy import stats as scipy_stats

    genotypes = [
        ("A", "A"), ("A", "C"), ("C", "G"), ("G", "G"), ("A", "G"),
        ("C", "C"), ("A", "C"), ("C", "G"), ("G", "A"), ("A", "A"),
        ("C", "C"), ("A", "G"),
    ]
    chi2, p = hardy_weinberg_test(genotypes)
    expected_p = float(scipy_stats.chi2.sf(chi2, 3))
    assert p == pytest.approx(expected_p, abs=1e-9)


def test_fst_two_pops():
    pop1 = [("A", "A"), ("A", "a"), ("a", "a")]
    pop2 = [("A", "A"), ("A", "A"), ("A", "a")]
    assert -1.0 < weir_cockerham_fst([pop1, pop2]) < 1.0


def test_fst_biallelic_regression():
    pop1 = [("A", "A"), ("A", "a"), ("a", "a")]
    pop2 = [("A", "A"), ("A", "A"), ("A", "A")]
    assert weir_cockerham_fst([pop1, pop2]) == pytest.approx(0.18181818181818182)


def test_fst_multiallelic_is_label_invariant():
    populations = [
        [("A", "A"), ("A", "A"), ("A", "B"), ("B", "B"), ("A", "A")],
        [("B", "B"), ("B", "C"), ("C", "C"), ("B", "B"), ("A", "B")],
        [("A", "A"), ("A", "C"), ("C", "C"), ("C", "C"), ("A", "C")],
    ]
    expected = 0.11333333333333333

    assert weir_cockerham_fst(populations) == pytest.approx(expected)

    relabeled = {"A": "C", "B": "B", "C": "A"}
    renamed = [
        [(relabeled[first], relabeled[second]) for first, second in pop]
        for pop in populations
    ]
    assert weir_cockerham_fst(renamed) == pytest.approx(expected)


def test_fst_multiallelic_matches_summed_components():
    """Locus-wide components are the sum over every allele, not alleles[0]."""
    from collections import Counter

    populations = [
        [("A", "A"), ("A", "B"), ("B", "C"), ("C", "C"), ("A", "C")],
        [("A", "B"), ("B", "B"), ("C", "C"), ("B", "C"), ("A", "A")],
        [("A", "A"), ("A", "C"), ("C", "C"), ("B", "B"), ("A", "B")],
    ]
    pop_lists = [list(pop) for pop in populations]
    r = len(pop_lists)
    sizes = [len(pop) for pop in pop_lists]
    n_total = sum(sizes)
    n_bar = n_total / r
    n_c = (n_total - sum(n * n for n in sizes) / n_total) / (r - 1)
    alleles = sorted({allele for pop in pop_lists for gt in pop for allele in gt})

    a_total = b_total = c_total = 0.0
    for allele in alleles:
        frequencies = []
        heterozygosities = []
        for pop, n_i in zip(pop_lists, sizes, strict=True):
            counts = Counter(gt for genotype in pop for gt in genotype)
            frequencies.append(counts[allele] / (2 * n_i))
            heterozygosities.append(sum(gt[0] != gt[1] for gt in pop) / n_i)
        p_bar = sum(p * n for p, n in zip(frequencies, sizes, strict=True)) / n_total
        s2 = sum(
            n * (p - p_bar) ** 2 for p, n in zip(frequencies, sizes, strict=True)
        ) / ((r - 1) * n_bar)
        h_bar = sum(
            h * n for h, n in zip(heterozygosities, sizes, strict=True)
        ) / n_total
        a_total += (n_bar / n_c) * (
            s2 - (1 / (n_bar - 1)) * (p_bar * (1 - p_bar) - (r - 1) / r * s2 - h_bar / 4)
        )
        b_total += (n_bar / (n_bar - 1)) * (
            p_bar * (1 - p_bar)
            - (r - 1) / r * s2
            - (1 - 2 * n_bar) / (4 * n_bar) * h_bar
        )
        c_total += h_bar / 2

    expected = a_total / (a_total + b_total + c_total)
    assert weir_cockerham_fst(populations) == pytest.approx(expected)


def test_fst_single_pop_raises():
    with pytest.raises(PopGenError):
        weir_cockerham_fst([("A", "A")])


def test_linkage_disequilibrium_range():
    ga = [("A", "A"), ("A", "a"), ("a", "a"), ("A", "a")]
    gb = [("B", "B"), ("B", "b"), ("b", "b"), ("B", "b")]
    dp, r2 = linkage_disequilibrium(ga, gb)
    assert -1.0 <= dp <= 1.0
    assert 0.0 <= r2 <= 1.0


def test_linkage_disequilibrium_mismatch():
    with pytest.raises(PopGenError):
        linkage_disequilibrium([("A", "A")], [("B", "B"), ("B", "b")])
