"""Seed helpers for differential validation tests.

By default the tests use a fixed reproducible seed. Set ``BIONEXUS_AUDIT_SEED``
to any integer or string to replay the same property checks on a fresh random
corpus (for example during independent verification).
"""

from __future__ import annotations

import hashlib
import os
import random

DEFAULT_AUDIT_SEED = 20261221


def audit_seed(offset: int = 0) -> int:
    """Return an integer seed derived from ``BIONEXUS_AUDIT_SEED``."""
    raw = os.environ.get("BIONEXUS_AUDIT_SEED", "").strip()
    if not raw:
        base = DEFAULT_AUDIT_SEED
    else:
        try:
            base = int(raw, 0)
        except ValueError:
            digest = hashlib.sha256(raw.encode("utf-8")).digest()
            base = int.from_bytes(digest[:8], "big")
    return (base + offset) & 0xFFFFFFFF


def random_dna(rng: random.Random, length: int) -> str:
    """Generate a random DNA string using ``rng``."""
    return "".join(rng.choice("ACGT") for _ in range(length))


__all__ = ["DEFAULT_AUDIT_SEED", "audit_seed", "random_dna"]
