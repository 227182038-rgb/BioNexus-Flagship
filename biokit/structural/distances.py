"""Distance matrix and RMSD calculations."""

from __future__ import annotations

import numpy as np
from Bio.PDB.Structure import Structure
from numpy.typing import NDArray

from biokit.exceptions import StructuralError
from biokit.structural.loader import iter_atoms
from biokit.structural.models import AtomInfo

_AtomIdentity = tuple[int, str, str, str, str, str]


def _identity(atom: AtomInfo) -> _AtomIdentity:
    return (
        atom.model_id,
        atom.chain_id,
        atom.residue_id,
        atom.insertion_code,
        atom.atom_name,
        atom.altloc,
    )


def _matched_coordinates(
    structure_a: Structure,
    structure_b: Structure,
    atom_filter: str,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Return coordinates paired by atom identity, not by iteration order."""
    a = [atom for atom in iter_atoms(structure_a) if atom.atom_name == atom_filter]
    b = [atom for atom in iter_atoms(structure_b) if atom.atom_name == atom_filter]
    if len(a) != len(b):
        raise StructuralError(f"atom count mismatch: {len(a)} vs {len(b)} for {atom_filter!r}")

    b_by_identity: dict[_AtomIdentity, AtomInfo] = {}
    for atom in b:
        key = _identity(atom)
        if key in b_by_identity:
            raise StructuralError(f"duplicate atom identity in structure B: {key!r}")
        b_by_identity[key] = atom

    paired_a: list[NDArray[np.float64]] = []
    paired_b: list[NDArray[np.float64]] = []
    for atom in a:
        key = _identity(atom)
        partner = b_by_identity.pop(key, None)
        if partner is None:
            raise StructuralError(
                f"atom identity mismatch for {atom_filter!r}: {key!r} is absent from structure B"
            )
        paired_a.append(atom.coord)
        paired_b.append(partner.coord)

    if b_by_identity:
        raise StructuralError(
            f"atom identity mismatch for {atom_filter!r}: structure B has unmatched atoms"
        )
    return (
        np.array(paired_a, dtype=np.float64),
        np.array(paired_b, dtype=np.float64),
    )


def distance_matrix(structure: Structure, atom_filter: str | None = "CA") -> NDArray[np.float64]:
    """Pairwise distance matrix for atoms in ``structure``."""
    atoms = list(iter_atoms(structure))
    if atom_filter is not None:
        atoms = [a for a in atoms if a.atom_name == atom_filter]
    if not atoms:
        return np.zeros((0, 0), dtype=np.float64)
    coords: NDArray[np.float64] = np.array([a.coord for a in atoms], dtype=np.float64)
    diff = coords[:, None, :] - coords[None, :, :]
    result: NDArray[np.float64] = np.sqrt((diff * diff).sum(axis=-1))
    return result


def rmsd(structure_a: Structure, structure_b: Structure, atom_filter: str = "CA") -> float:
    """RMSD between identity-matched atoms in two structures."""
    ac, bc = _matched_coordinates(structure_a, structure_b, atom_filter)
    if ac.size == 0:
        return 0.0
    diff = ac - bc
    return float(np.sqrt((diff * diff).sum() / len(ac)))


def kabsch_rmsd(
    structure_a: Structure,
    structure_b: Structure,
    atom_filter: str = "CA",
) -> float:
    """RMSD after optimal Kabsch superposition of identity-matched atoms."""
    ac, bc = _matched_coordinates(structure_a, structure_b, atom_filter)
    if ac.size == 0:
        return 0.0
    a_centroid = ac.mean(axis=0)
    b_centroid = bc.mean(axis=0)
    a2 = ac - a_centroid
    b2 = bc - b_centroid
    h = a2.T @ b2
    u, _, vh = np.linalg.svd(h)
    d = np.linalg.det(vh.T @ u.T)
    sign = np.diag([1.0, 1.0, np.sign(d)])
    rotation = vh.T @ sign @ u.T
    a_aligned = a2 @ rotation.T
    diff = a_aligned - b2
    return float(np.sqrt((diff * diff).sum() / len(ac)))


__all__ = ["distance_matrix", "kabsch_rmsd", "rmsd"]
