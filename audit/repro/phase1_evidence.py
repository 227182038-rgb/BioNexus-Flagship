"""Read-only reproductions for Phase 1 findings.

Run from the repository root with the project venv:
    .venv\\Scripts\\python.exe audit\\repro\\phase1_evidence.py

This script mutates only process-local state and writes one temporary file
under D:\\bnx-temp (outside the repository) to demonstrate path traversal.
"""

from __future__ import annotations

import importlib
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient

# ``nexus.api.__init__`` exports the FastAPI object as ``app``, which masks
# the submodule attribute; import through importlib to get the module itself.
app_module = importlib.import_module("nexus.api.app")
from biokit.orf import ORFFinder
from biokit.sequence.dna import DNA
from biokit.structural import kabsch_rmsd, load_structure, rmsd
from bridge import quickstart
from nexus.api.rate_limiter import RateLimiter
from nexus.providers.dummy import DummyProvider
from nexus.sdk import Nexus


def section(title: str) -> None:
    print(f"\n=== {title} ===")


def orf_evidence() -> None:
    section("SCI-ORF: reverse-strand coordinates")
    minus_orf = "ATGAAATAG"  # ATG ... TAG
    forward_flank = "AAAAA"
    reverse_flank = "CC"
    seq = forward_flank + DNA(minus_orf).reverse_complement().sequence + reverse_flank
    print(f"forward sequence: {seq} (len={len(seq)})")
    print(f"reverse-complement: {DNA(seq).reverse_complement().sequence}")
    orfs = ORFFinder(minimum_length=6).find(seq)
    for o in orfs:
        print(
            f"strand={o.strand} start={o.start} end={o.end} frame={o.frame} "
            f"nt={o.nucleotide_sequence} aa={o.protein_sequence}"
        )
    expected_start = len(seq) - (len(seq) - len(forward_flank) - len(minus_orf)) - len(minus_orf)
    print(
        "expected forward-genome coordinates for the minus ORF: "
        f"start={expected_start} end={expected_start + len(minus_orf)} "
        f"(current start/end differ by {expected_start - orfs[0].start:+d}/"
        f"{expected_start + len(minus_orf) - orfs[0].end:+d})"
    )


def _pdb_text(coords: list[tuple[int, tuple[float, float, float]]]) -> str:
    lines = []
    for serial, (resid, (x, y, z)) in enumerate(coords, start=1):
        lines.append(
            f"ATOM  {serial:5d}  CA  ALA A{resid:4d}    "
            f"{x:8.3f}{y:8.3f}{z:8.3f}  1.00 20.00           C"
        )
    lines.append("END")
    return "\n".join(lines) + "\n"


def rmsd_evidence() -> None:
    section("SCI-RMSD: atom-order dependence")
    tmp = Path(tempfile.mkdtemp(prefix="bnx-rmsd-", dir=r"D:\bnx-temp"))
    a = (0.0, 0.0, 0.0)
    b = (3.8, 0.0, 0.0)
    c = (7.6, 2.0, 0.0)
    d = (10.0, 1.0, 3.0)
    p1 = tmp / "order1.pdb"
    p2 = tmp / "order2.pdb"
    p1.write_text(_pdb_text([(1, a), (2, b), (3, c), (4, d)]))
    p2.write_text(_pdb_text([(4, d), (3, c), (2, b), (1, a)]))
    s1 = load_structure(p1)
    s2 = load_structure(p2)
    print(f"same atom set, file order reversed: {p1.name} vs {p2.name}")
    print(f"rmsd (current) = {rmsd(s1, s2):.6f}")
    print(f"kabsch_rmsd (current) = {kabsch_rmsd(s1, s2):.6f}")
    print("expected after identity-based matching = 0.0")


def tm_evidence() -> None:
    section("SCI-TM: nearest-neighbour vs Biopython SantaLucia 1998")
    from Bio.SeqUtils import MeltingTemp as mt

    from biokit.primer import tm_nearest_neighbor

    for seq in ("GTAAAACGACGGCCAGT", "ATGCGTACGTACGTAT", "GCGCGCGCGCGC"):
        got = tm_nearest_neighbor(seq, na_conc=50.0, primer_conc=250.0)
        # BioKit's primer_conc is divided by 4 internally; mirror that with
        # Biopython's dnac1 so only the thermodynamic parameters differ.
        ref = mt.Tm_NN(seq, Na=50, dnac1=62.5, dnac2=0, saltcorr=5)
        print(f"{seq}: biokit={got:8.3f}  biopython={ref:8.3f}  delta={got - ref:8.3f}")


def rate_limiter_evidence() -> None:
    section("SEC-RATE: eviction resets the checking identity")
    rl = RateLimiter(max_requests=2, window_seconds=60, clock=lambda: 0.0, max_identities=2)
    print(f"A first:  {rl.check('A')}")
    print(f"B first:  {rl.check('B')}")
    print(f"B second: {rl.check('B')}")
    results = [rl.check("A")[0] for _ in range(10)]
    print(f"ten further A checks (limit is 2): {results}")
    print(f"bucket count for A after 10 checks: {rl._buckets.get('A')}")


def path_traversal_evidence() -> None:
    section("SEC-PATH: arbitrary file read through /api/biokit")
    secret = Path(r"D:\bnx-temp\outside-secret.bed")
    secret.write_text("SECRET_CHROM\t0\t99\tdo-not-read\n", encoding="utf-8")
    nx = quickstart(provider=DummyProvider())
    app_module.set_nexus(nx)
    client = TestClient(app_module.app, raise_server_exceptions=False)
    response = client.post(
        "/api/biokit",
        json={"program": "parse_bed", "inputs": {"source": str(secret)}},
    )
    print(f"secret path: {secret}")
    print(f"HTTP {response.status_code}")
    print(response.text)


def xxe_evidence() -> None:
    section("SEC-XXE: ElementTree entity handling")
    from biokit.blast import parse_blast_xml

    tmp = Path(tempfile.mkdtemp(prefix="bnx-xxe-", dir=r"D:\bnx-temp"))
    secret = tmp / "secret.txt"
    secret.write_text("XXE_SECRET_VALUE", encoding="utf-8")
    payloads = {
        "external-entity": (
            '<?xml version="1.0"?>\n'
            f'<!DOCTYPE BlastOutput [<!ENTITY xxe SYSTEM "file:///{secret.as_posix()}">]>\n'
            "<BlastOutput><Iteration><Iteration_query-def>&xxe;</Iteration_query-def>"
            "</Iteration></BlastOutput>"
        ),
        "internal-entity": (
            '<?xml version="1.0"?>\n'
            '<!DOCTYPE BlastOutput [<!ENTITY a "AAAA"><!ENTITY b "&a;&a;&a;&a;">]>\n'
            "<BlastOutput><Iteration><Iteration_query-def>&b;</Iteration_query-def>"
            "</Iteration></BlastOutput>"
        ),
    }
    for name, payload in payloads.items():
        path = tmp / f"{name}.xml"
        path.write_text(payload, encoding="utf-8")
        try:
            records = parse_blast_xml(path)
            print(f"{name}: parsed query_id={records[0].query_id!r}")
        except Exception as exc:  # noqa: BLE001 - evidence script
            print(f"{name}: {type(exc).__name__}: {exc}")


def report_swallow_evidence() -> None:
    section("API-REPORT: all per-question exceptions are swallowed")
    nx = Nexus(provider=DummyProvider())

    def boom(*args: object, **kwargs: object) -> None:
        raise RuntimeError("provider exploded")

    nx.interpret = boom  # type: ignore[method-assign]
    app_module.set_nexus(nx)
    client = TestClient(app_module.app, raise_server_exceptions=False)
    response = client.post("/api/report", json={"title": "t", "questions": ["q1", "q2"]})
    print(f"HTTP {response.status_code}")
    print(response.text)


def request_limits_evidence() -> None:
    section("API-LIMITS: unbounded request fields")
    nx = Nexus(provider=DummyProvider())
    app_module.set_nexus(nx)
    client = TestClient(app_module.app, raise_server_exceptions=False)
    huge = "A" * 200_000
    response = client.post("/api/interpret", json={"question": huge})
    print(f"200k-character question -> HTTP {response.status_code}")
    response = client.get("/api/search", params={"q": "x", "limit": "100000000"})
    print(f"limit=100000000 -> HTTP {response.status_code}")
    response = client.get("/api/search", params={"q": "x", "limit": "-5"})
    print(f"limit=-5 -> HTTP {response.status_code}")


def main() -> None:
    orf_evidence()
    rmsd_evidence()
    tm_evidence()
    rate_limiter_evidence()
    path_traversal_evidence()
    xxe_evidence()
    report_swallow_evidence()
    request_limits_evidence()


if __name__ == "__main__":
    main()
