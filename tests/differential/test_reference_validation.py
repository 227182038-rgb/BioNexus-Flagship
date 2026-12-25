"""SCI-005: seeded independent differential validation of scientific routines.

Each reference implementation below is written from the definition of the
quantity or from an independent library (Biopython, SciPy) rather than from the
BioKit implementation. Tests are deterministic by default and accept a fresh
seed through ``BIONEXUS_AUDIT_SEED``.
"""

from __future__ import annotations

import random
import warnings
from collections import Counter
from collections.abc import Sequence
from typing import Any

import pytest
from Bio import Align
from Bio.Seq import Seq
from Bio.SeqUtils import MeltingTemp as mt
from biokit.alignment import GotohAligner, NeedlemanWunsch, SmithWaterman
from biokit.crispr import find_off_targets
from biokit.crispr.models import GuideRNA
from biokit.orf import ORFFinder
from biokit.phylogeny import UPGMA, TreeNode
from biokit.popgen import hardy_weinberg_test, weir_cockerham_fst
from biokit.primer import tm_nearest_neighbor
from biokit.sequence.dna import DNA
from biokit.translation import Translator
from scipy import stats as scipy_stats
from scipy.cluster.hierarchy import linkage
from scipy.spatial.distance import squareform

from tests.differential._seed import audit_seed, random_dna

# ---------------------------------------------------------------------------
# Translation
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("frame", [1, 2, 3])
def test_translation_matches_biopython_for_random_sequences(frame: int) -> None:
    rng = random.Random(audit_seed(101 + frame))
    translator = Translator()
    for _ in range(20):
        seq = random_dna(rng, rng.randint(15, 120))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            expected_stop = str(Seq(seq[frame - 1 :]).translate(to_stop=True))
            expected_all = str(Seq(seq[frame - 1 :]).translate(to_stop=False))
        assert translator.translate(seq, frame=frame, stop_at_stop=True) == expected_stop
        assert translator.translate(seq, frame=frame, stop_at_stop=False) == expected_all


# ---------------------------------------------------------------------------
# ORF finding: brute-force six-frame reference
# ---------------------------------------------------------------------------

_START = "ATG"
_STOPS = frozenset({"TAA", "TAG", "TGA"})


def _codon_table() -> dict[str, str]:
    from Bio.Data import CodonTable

    return dict(CodonTable.unambiguous_dna_by_name["Standard"].forward_table)


def _reference_scan(seq: str, strand: str, minimum_length: int) -> list[dict[str, Any]]:
    table = _codon_table()
    seq = seq.upper()
    found: list[dict[str, Any]] = []
    for frame0 in range(3):
        pos = frame0
        while pos + 3 <= len(seq):
            if seq[pos : pos + 3] != _START:
                pos += 3
                continue
            cursor = pos
            while cursor + 3 <= len(seq):
                codon = seq[cursor : cursor + 3]
                if codon in _STOPS:
                    end = cursor + 3
                    if end - pos >= minimum_length:
                        protein = "".join(table[seq[j : j + 3]] for j in range(pos, cursor, 3))
                        found.append(
                            {
                                "start": pos,
                                "end": end,
                                "frame": frame0 + 1,
                                "strand": strand,
                                "nucleotide_sequence": seq[pos:end],
                                "protein_sequence": protein,
                            }
                        )
                    pos = end
                    break
                cursor += 3
            else:
                pos += 3
    return found


def _reference_orfs(sequence: str, minimum_length: int) -> list[tuple[Any, ...]]:
    forward = _reference_scan(sequence, "+", minimum_length)
    rc = str(Seq(sequence).reverse_complement())
    reverse: list[dict[str, Any]] = []
    for item in _reference_scan(rc, "-", minimum_length):
        mapped = dict(item)
        mapped["start"] = len(sequence) - item["end"]
        mapped["end"] = len(sequence) - item["start"]
        reverse.append(mapped)
    combined = forward + reverse
    combined.sort(key=lambda item: (item["start"], item["strand"]))
    return [
        (
            item["start"],
            item["end"],
            item["frame"],
            item["strand"],
            item["nucleotide_sequence"],
            item["protein_sequence"],
        )
        for item in combined
    ]


def _orf_tuple(orf: Any) -> tuple[Any, ...]:
    return (
        orf.start,
        orf.end,
        orf.frame,
        orf.strand,
        orf.nucleotide_sequence,
        orf.protein_sequence,
    )


@pytest.mark.parametrize("minimum_length", [6, 15, 30])
def test_orf_finder_matches_bruteforce_reference(minimum_length: int) -> None:
    rng = random.Random(audit_seed(201 + minimum_length))
    codon_pool = ["ATG", "TAA", "TAG", "TGA", "GCT", "CGA", "TTT", "CCC", "GGG"]
    for _ in range(12):
        # Mix random bases and explicit start/stop codons so both strands and
        # all three frames are exercised.
        chunks = [
            "".join(rng.choice(["ATG", "TAA", "TAG", "TGA", "GCT", "CGA", "TTT", "CC", "A"])
                    for _ in range(rng.randint(15, 30)))
            for _ in range(2)
        ]
        seq = "".join(chunks)
        finder = ORFFinder(minimum_length=minimum_length)
        actual = [_orf_tuple(orf) for orf in finder.find(seq)]
        expected = _reference_orfs(seq, minimum_length)
        assert actual == expected, seq


# ---------------------------------------------------------------------------
# Pairwise alignment against Bio.PairwiseAligner
# ---------------------------------------------------------------------------


def _rescore_linear(a: str, b: str, match: int, mismatch: int, gap: int) -> int:
    total = 0
    for ca, cb in zip(a, b, strict=True):
        if ca == "-" or cb == "-":
            total += gap
        else:
            total += match if ca == cb else mismatch
    return total


def _rescore_affine(a: str, b: str, match: int, mismatch: int, open_: int, extend: int) -> int:
    total = 0
    in_gap_a = in_gap_b = False
    for ca, cb in zip(a, b, strict=True):
        if ca == "-":
            total += extend if in_gap_a else open_
            in_gap_a, in_gap_b = True, False
        elif cb == "-":
            total += extend if in_gap_b else open_
            in_gap_a, in_gap_b = False, True
        else:
            in_gap_a = in_gap_b = False
            total += match if ca == cb else mismatch
    return total


def test_needleman_wunsch_matches_biopython_and_rescores() -> None:
    rng = random.Random(audit_seed(301))
    aligner = Align.PairwiseAligner(
        mode="global",
        match_score=1,
        mismatch_score=-1,
        open_gap_score=-2,
        extend_gap_score=-2,
    )
    nw = NeedlemanWunsch(match=1, mismatch=-1, gap=-2)
    for _ in range(25):
        s1 = random_dna(rng, rng.randint(1, 12))
        s2 = random_dna(rng, rng.randint(1, 12))
        result = nw.align(s1, s2)
        assert result.score == aligner.score(s1, s2), (s1, s2)
        assert result.aligned_seq1.replace("-", "") == s1
        assert result.aligned_seq2.replace("-", "") == s2
        assert _rescore_linear(
            result.aligned_seq1, result.aligned_seq2, 1, -1, -2
        ) == result.score


def test_smith_waterman_matches_biopython_and_rescores() -> None:
    rng = random.Random(audit_seed(302))
    aligner = Align.PairwiseAligner(
        mode="local",
        match_score=2,
        mismatch_score=-1,
        open_gap_score=-2,
        extend_gap_score=-2,
    )
    sw = SmithWaterman(match=2, mismatch=-1, gap=-2)
    for _ in range(25):
        s1 = random_dna(rng, rng.randint(1, 12))
        s2 = random_dna(rng, rng.randint(1, 12))
        result = sw.align(s1, s2)
        assert result.score == aligner.score(s1, s2), (s1, s2)
        assert result.aligned_seq1.replace("-", "") in s1
        assert result.aligned_seq2.replace("-", "") in s2
        assert _rescore_linear(
            result.aligned_seq1, result.aligned_seq2, 2, -1, -2
        ) == result.score


def test_gotoh_matches_biopython_and_rescores() -> None:
    rng = random.Random(audit_seed(303))
    aligner = Align.PairwiseAligner(
        mode="global",
        match_score=1,
        mismatch_score=-1,
        open_gap_score=-5,
        extend_gap_score=-1,
    )
    gotoh = GotohAligner(match=1, mismatch=-1, gap_open=-5, gap_extend=-1)
    for _ in range(25):
        s1 = random_dna(rng, rng.randint(1, 12))
        s2 = random_dna(rng, rng.randint(1, 12))
        result = gotoh.align(s1, s2)
        assert result.score == aligner.score(s1, s2), (s1, s2)
        assert result.aligned_seq1.replace("-", "") == s1
        assert result.aligned_seq2.replace("-", "") == s2
        assert _rescore_affine(
            result.aligned_seq1, result.aligned_seq2, 1, -1, -5, -1
        ) == result.score


# ---------------------------------------------------------------------------
# Population genetics
# ---------------------------------------------------------------------------


def _reference_hwe(genotypes: Sequence[tuple[str, str]]) -> tuple[float, float]:
    n = len(genotypes)
    counts = Counter(a for gt in genotypes for a in gt)
    total = 2 * n
    freqs = {a: c / total for a, c in counts.items()}
    observed = Counter(tuple(sorted(gt)) for gt in genotypes)
    alleles = sorted(freqs)
    chi2 = 0.0
    for i, a in enumerate(alleles):
        for b in alleles[i:]:
            expected = (
                n * freqs[a] * freqs[a]
                if a == b
                else 2 * n * freqs[a] * freqs[b]
            )
            if expected > 0:
                obs = observed.get((a, b), 0)
                chi2 += (obs - expected) ** 2 / expected
    k = len(alleles)
    df = max(k * (k - 1) // 2, 1)
    return chi2, float(scipy_stats.chi2.sf(chi2, df))


def test_hardy_weinberg_matches_independent_scipy_reference() -> None:
    rng = random.Random(audit_seed(401))
    for case in range(15):
        alleles = [chr(ord("A") + i) for i in range(rng.randint(2, 4))]
        n = rng.randint(20, 80)
        genotypes = []
        for _ in range(n):
            a, b = rng.choice(alleles), rng.choice(alleles)
            genotypes.append((a, b))
        chi2, p = hardy_weinberg_test(genotypes)
        expected_chi2, expected_p = _reference_hwe(genotypes)
        assert chi2 == pytest.approx(expected_chi2, abs=1e-12), case
        assert p == pytest.approx(expected_p, abs=1e-12), case

        mapping = {a: f"L{(i + 1) % len(alleles)}" for i, a in enumerate(alleles)}
        relabeled = [(mapping[a], mapping[b]) for a, b in genotypes]
        chi2_r, p_r = hardy_weinberg_test(relabeled)
        assert chi2_r == pytest.approx(chi2, abs=1e-12)
        assert p_r == pytest.approx(p, abs=1e-12)


def _reference_fst(populations: Sequence[Sequence[tuple[str, str]]]) -> float:
    pops = [list(p) for p in populations]
    r = len(pops)
    sizes = [len(p) for p in pops]
    n_total = sum(sizes)
    n_bar = n_total / r
    n_c = (n_total - sum(n * n for n in sizes) / n_total) / (r - 1)
    alleles = sorted({a for pop in pops for gt in pop for a in gt})
    a_sum = b_sum = c_sum = 0.0
    for allele in alleles:
        freqs = [
            sum(gt.count(allele) for gt in pop) / (2 * n)
            for pop, n in zip(pops, sizes, strict=True)
        ]
        hets = [
            sum(gt[0] != gt[1] for gt in pop) / n
            for pop, n in zip(pops, sizes, strict=True)
        ]
        p_bar = sum(p * n for p, n in zip(freqs, sizes, strict=True)) / n_total
        s2 = (
            sum(n * (p - p_bar) ** 2 for p, n in zip(freqs, sizes, strict=True))
            / ((r - 1) * n_bar)
        )
        h_bar = sum(h * n for h, n in zip(hets, sizes, strict=True)) / n_total
        a_sum += (n_bar / n_c) * (
            s2 - (1 / (n_bar - 1)) * (p_bar * (1 - p_bar) - (r - 1) / r * s2 - h_bar / 4)
        )
        b_sum += (n_bar / (n_bar - 1)) * (
            p_bar * (1 - p_bar) - (r - 1) / r * s2 - (1 - 2 * n_bar) / (4 * n_bar) * h_bar
        )
        c_sum += h_bar / 2
    denom = a_sum + b_sum + c_sum
    return 0.0 if denom == 0 else a_sum / denom


def test_fst_matches_independent_reference_and_relabeling() -> None:
    rng = random.Random(audit_seed(402))
    for _ in range(10):
        alleles = [chr(ord("A") + i) for i in range(rng.randint(3, 4))]
        populations = [
            [
                (rng.choice(alleles), rng.choice(alleles))
                for _ in range(rng.randint(8, 20))
            ]
            for _ in range(3)
        ]
        actual = weir_cockerham_fst(populations)
        assert actual == pytest.approx(_reference_fst(populations), abs=1e-12)
        shuffled = list(alleles)
        rng.shuffle(shuffled)
        mapping = dict(zip(alleles, shuffled, strict=True))
        relabeled = [
            [(mapping[a], mapping[b]) for a, b in pop] for pop in populations
        ]
        assert weir_cockerham_fst(relabeled) == pytest.approx(actual, abs=1e-12)


# ---------------------------------------------------------------------------
# Melting temperature against Biopython SantaLucia 1998
# ---------------------------------------------------------------------------


def test_tm_nearest_neighbor_matches_biopython_random_sequences() -> None:
    rng = random.Random(audit_seed(501))
    for _ in range(20):
        seq = random_dna(rng, rng.randint(12, 32))
        # Keep both AT and GC so the nearest-neighbour stack terms are exercised.
        if "G" not in seq and "C" not in seq:
            seq = seq[:-4] + "GCGC"
        if "A" not in seq and "T" not in seq:
            seq = seq[:-4] + "ATAT"
        for na in (20.0, 50.0, 100.0):
            expected = mt.Tm_NN(
                seq,
                Na=na,
                dnac1=62.5,
                dnac2=0,
                saltcorr=5,
                nn_table=mt.DNA_NN3,
            )
            actual = tm_nearest_neighbor(seq, na_conc=na)
            assert actual == pytest.approx(expected, abs=1e-6), (seq, na)


# ---------------------------------------------------------------------------
# UPGMA against SciPy average linkage
# ---------------------------------------------------------------------------


def _node_height(node: TreeNode) -> float:
    if node.is_leaf:
        return 0.0
    return max(
        _node_height(child) + child.branch_length for child in node.children
    )


def _internal_heights(node: TreeNode) -> list[float]:
    if node.is_leaf:
        return []
    heights = [_node_height(node)]
    for child in node.children:
        heights.extend(_internal_heights(child))
    return heights


def _leaf_depths(tree_root: TreeNode) -> dict[str, float]:
    depths: dict[str, float] = {}
    for leaf in tree_root.leaves():
        node, depth = leaf, 0.0
        while node.parent is not None:
            depth += node.branch_length
            node = node.parent
        depths[leaf.name] = depth
    return depths


def test_upgma_matches_scipy_average_linkage_heights() -> None:
    rng = random.Random(audit_seed(601))
    for _ in range(12):
        k = rng.randint(4, 9)
        matrix = [[0.0] * k for _ in range(k)]
        for i in range(k):
            for j in range(i + 1, k):
                d = rng.uniform(0.2, 20.0)
                matrix[i][j] = matrix[j][i] = d
        taxa = [f"T{i}" for i in range(k)]
        tree = UPGMA().build(taxa, matrix)
        depths = _leaf_depths(tree.root)
        # Ultrametric: every root-to-leaf path is identical.
        assert max(depths.values()) - min(depths.values()) == pytest.approx(0, abs=1e-9)
        referred = linkage(squareform(matrix, checks=False), method="average")
        expected_heights = sorted(float(row[2]) / 2.0 for row in referred)
        actual_heights = sorted(_internal_heights(tree.root))
        assert actual_heights == pytest.approx(expected_heights, abs=1e-9)
        assert max(depths.values()) == pytest.approx(max(expected_heights), abs=1e-9)


# ---------------------------------------------------------------------------
# CRISPR off-target brute force
# ---------------------------------------------------------------------------


def _hamming(a: str, b: str) -> int:
    return sum(x != y for x, y in zip(a, b, strict=True))


def _reference_off_targets(
    guide: GuideRNA, reference: str, max_mismatches: int
) -> set[tuple[str, int, str, int]]:
    ref = reference.upper()
    length = len(guide.spacer)
    pam_len = 3

    def is_ngg(pam: str) -> bool:
        return len(pam) == 3 and pam[1:] == "GG"

    hits: set[tuple[str, int, str, int]] = set()
    # Plus strand.
    for pos0 in range(0, len(ref) - length - pam_len + 1):
        spacer = ref[pos0 : pos0 + length]
        pam = ref[pos0 + length : pos0 + length + pam_len]
        if not is_ngg(pam):
            continue
        mm = _hamming(spacer, guide.spacer)
        if mm > max_mismatches:
            continue
        if guide.strand == "+" and pos0 + 1 == guide.position and mm == 0:
            continue
        hits.add((spacer + pam, pos0 + 1, "+", mm))
    # Minus strand: scan the reverse complement and map the start to forward.
    rc = str(Seq(ref).reverse_complement())
    for i in range(0, len(rc) - length - pam_len + 1):
        spacer = rc[i : i + length]
        pam = rc[i + length : i + length + pam_len]
        if not is_ngg(pam):
            continue
        mm = _hamming(spacer, guide.spacer)
        if mm > max_mismatches:
            continue
        forward_pos = len(ref) - (i + length + pam_len) + 1
        if guide.strand == "-" and forward_pos == guide.position and mm == 0:
            continue
        hits.add((spacer + pam, forward_pos, "-", mm))
    return hits


def _mutate(rng: random.Random, seq: str, n: int) -> str:
    chars = list(seq)
    for index in rng.sample(range(len(chars)), n):
        chars[index] = rng.choice([b for b in "ACGT" if b != chars[index]])
    return "".join(chars)


def test_off_target_search_matches_bruteforce_reference() -> None:
    rng = random.Random(audit_seed(701))
    for _ in range(10):
        spacer = random_dna(rng, 20)
        forward_site = spacer + "AGG"
        near_forward = _mutate(rng, spacer, 2) + "CGG"
        minus_site = str(Seq(_mutate(rng, spacer, 3) + "TGG").reverse_complement())
        prefix = random_dna(rng, 25)
        between_forward = random_dna(rng, 17)
        between_near = random_dna(rng, 13)
        suffix = random_dna(rng, 21)
        reference = (
            prefix
            + forward_site
            + between_forward
            + near_forward
            + between_near
            + minus_site
            + suffix
        )
        near_forward_position = len(prefix + forward_site + between_forward) + 1
        guide = GuideRNA(
            spacer=spacer,
            pam="AGG",
            strand="+",
            position=len(prefix) + 1,
            gc=0.5,
            score=0.0,
        )
        actual = {
            (hit.sequence, hit.position, hit.strand, hit.mismatches)
            for hit in find_off_targets(guide, reference, max_mismatches=3)
        }
        expected = _reference_off_targets(guide, reference, max_mismatches=3)
        assert actual == expected
        # The engineered 2-mismatch forward site and 3-mismatch minus site exist.
        assert (near_forward, near_forward_position, "+", 2) in actual
        assert any(strand == "-" for _seq, _pos, strand, _mm in actual)


def test_dna_reverse_complement_helper_matches_biopython() -> None:
    rng = random.Random(audit_seed(702))
    for _ in range(30):
        seq = random_dna(rng, rng.randint(1, 80))
        assert str(DNA(seq).reverse_complement().sequence) == str(
            Seq(seq).reverse_complement()
        )
