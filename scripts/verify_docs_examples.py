"""DOC-001: execute the offline Python and REST examples documented in docs/.

Run from anywhere (with the project installed):

    python scripts/verify_docs_examples.py

Every example uses deterministic local data (DummyProvider, bundled test
fixtures). No network or live-LLM calls are made. A non-zero exit or an
assertion failure means a documented example no longer works.
"""

from __future__ import annotations

import json
from pathlib import Path

from biokit.assembly import DeBruijnAssembler, l50, n50
from biokit.blast import filter_hits, parse_blast_xml
from biokit.crispr import design_guides, find_off_targets
from biokit.machine_learning.classifiers import KNNClassifier
from biokit.machine_learning.datasets import make_classification
from biokit.machine_learning.metrics import accuracy
from biokit.machine_learning.splitters import train_test_split
from biokit.orf import ORFFinder
from biokit.popgen import allele_stats, weir_cockerham_fst
from biokit.primer import design_primer
from biokit.sequence import DNA
from bridge import quickstart as bridge_quickstart
from fastapi import FastAPI
from fastapi.testclient import TestClient
from nexus.api.app import app, set_nexus
from nexus.core.biokit import InProcessBioKit
from nexus.providers.dummy import DummyProvider
from nexus.sdk import Nexus, quickstart

root = Path(__file__).resolve().parent.parent
out: list[str] = []


def section(name: str) -> None:
    out.append(f"=== {name} ===")


# docs/nexus/quickstart.md: Hello Nexus
section("nexus quickstart: hello")
nx = quickstart(provider=DummyProvider())
result = nx.interpret("What is known about BRCA1?")
out.append(result.answer.splitlines()[0])
out.append(f"Confidence: {result.confidence.value:.2f}")

# docs/nexus/quickstart.md: index and retrieve
section("nexus quickstart: index and retrieve")
nx = Nexus(provider=DummyProvider())
nx.index_text(
    source_uri="pubmed:12345",
    title="BRCA1 and homologous recombination repair",
    content="BRCA1 is essential for homologous recombination repair of DNA double-strand breaks.",
    metadata={"pmid": "12345", "year": "2024"},
)
hits = nx.retriever.retrieve("BRCA1 DNA repair", limit=3)
for hit in hits:
    out.append(hit.citation.text)

# docs/nexus/quickstart.md: integrate with BioKit
section("nexus quickstart: integrate with BioKit")


class EchoProgram:
    name = "echo"

    def run(self, inputs):
        return {"echo": inputs.get("message", "")}


biokit = InProcessBioKit()
biokit.register_program(EchoProgram())
nx = Nexus(provider=DummyProvider(), biokit=biokit)
output = nx.run_biokit("echo", {"message": "hello"})
assert output.outputs == {"echo": "hello"}
out.append(str(output.outputs))

# docs/nexus/rest_api.md: REST examples
section("nexus REST API examples")
set_nexus(bridge_quickstart())
client = TestClient(app)

health = client.get("/api/health")
assert health.status_code == 200, health.text
health_data = health.json()
assert health_data["status"] == "ok"
assert health_data["agents"] == ["experiment", "literature", "report", "validation", "workflow"]
out.append("health " + json.dumps(health_data))

agents = client.get("/api/agents")
assert agents.status_code == 200
out.append("agents " + json.dumps(agents.json()))

index = client.post(
    "/api/index",
    json={
        "source_uri": "pubmed:12345",
        "title": "BRCA1 paper",
        "content": "BRCA1 is involved in DNA repair.",
        "metadata": {"pmid": "12345"},
    },
)
assert index.status_code == 200, index.text
assert index.json() == {"status": "indexed", "title": "BRCA1 paper", "uri": "pubmed:12345"}
out.append("index " + json.dumps(index.json()))

search = client.get("/api/search", params={"q": "BRCA1", "limit": 5})
assert search.status_code == 200, search.text
search_data = search.json()
assert search_data["query"] == "BRCA1"
first = search_data["results"][0]
for key in ("document_id", "title", "source_uri", "score", "snippet", "citation"):
    assert key in first, key
out.append("search keys " + json.dumps(sorted(first)))

interpret = client.post("/api/interpret", json={"question": "What is BRCA1?"})
assert interpret.status_code == 200, interpret.text
interp = interpret.json()
assert interp["provider_model"] == "dummy/dummy-1"
assert set(interp) == {
    "answer",
    "confidence",
    "provider_model",
    "citations",
    "contradictions",
    "recommended_next_step",
    "evidence_ids",
}
out.append("interpret provider " + str(interp["provider_model"]))

validate = client.post("/api/validate", json={"claim": "BRCA1 is unrelated to DNA repair."})
assert validate.status_code == 200, validate.text
assert validate.json()["citations"] == ["pubmed:12345"]
out.append("validate citations " + json.dumps(validate.json()["citations"]))

biokit_resp = client.post(
    "/api/biokit",
    json={"program": "gc_content", "inputs": {"sequence": "ATGGCAGGTGACCCGTGA"}},
)
assert biokit_resp.status_code == 200, biokit_resp.text
bio = biokit_resp.json()
assert bio["experimental"] is False
assert set(bio["outputs"]) == {"gc_fraction", "gc_percentage", "length"}
assert len(bio["fingerprint"]) == 64
out.append("biokit gc " + json.dumps(bio["outputs"]))
out.append("biokit fingerprint length " + str(len(bio["fingerprint"])))

primer_resp = client.post(
    "/api/biokit",
    json={
        "program": "design_primer",
        "inputs": {
            "template": "ATGGCAGGTGACCCGTTGACCGTACGTAACGCATGCAGT",
            "length": 20,
        },
    },
)
assert primer_resp.status_code == 200, primer_resp.text
assert primer_resp.json()["experimental"] is True
out.append("biokit design_primer experimental true")

report2 = client.post(
    "/api/report",
    json={"title": "BRCA1 study", "questions": ["What is BRCA1?", "How does it repair DNA?"]},
)
assert report2.status_code == 200, report2.text
assert report2.json()["n_sections"] == 4
out.append("report 2 questions n_sections 4")

report1 = client.post(
    "/api/report",
    json={"title": "BRCA1 study", "questions": ["What is BRCA1?"]},
)
assert report1.status_code == 200, report1.text
assert report1.json()["n_sections"] == 3
out.append("report 1 question n_sections 3")

# docs/nexus/rest_api.md: embedding
section("nexus REST API embedding")
main_app = FastAPI()
set_nexus(quickstart(provider=DummyProvider()))
main_app.mount("/nexus", app)
assert any(getattr(route, "path", "").startswith("/nexus") for route in main_app.routes)
out.append("mount ok")

# docs/index.md quick example
section("docs index quick example")
dna = DNA("ATGGCAGGTGACCCGTGA")
out.append(f"GC: {dna.gc_content:.2%}")
out.append(f"Protein: {dna.translate().sequence}")
orfs = ORFFinder(minimum_length=6).find(dna.sequence)
out.append(f"ORFs: {len(orfs)}")
primers = design_primer("ATGGCAGGTGACCCGTTGACCGTACGTAACGCATGCAGT")
out.append(f"Best primer: {primers[0].sequence} (Tm={primers[0].tm:.1f}C)")

# docs/quickstart.md all examples
section("docs quickstart examples")
dna = DNA("ATGGCAGGTGACCCGTGA")
assert dna.length == 18
assert round(dna.gc_content, 4) == 0.6111
assert dna.transcribe().sequence == "AUGGCAGGUGACCCGUGA"
assert dna.translate().sequence == "MAGDP"
assert dna.reverse_complement().sequence == "TCACGGGTCACCTGCCAT"
out.append("sequences ok")

orfs = ORFFinder(minimum_length=6).find("ATGGCAGGTGACCCGTGA")
out.append(f"orf: {orfs[0].strand} frame {orfs[0].frame}: {orfs[0].protein_sequence}")

records = parse_blast_xml(root / "tests" / "data" / "blast_sample.xml")
filtered = filter_hits(records, max_evalue=1e-10, min_identity=95)
assert len(filtered) == 1 and len(filtered[0].hits) == 1
for record in filtered:
    for hit in record.hits:
        out.append(f"{hit.subject_id} {hit.best_evalue}")

reads = ["ATGGCAGGTGAC", "GCAGGTGACCCG", "GGTGACCCGTTGA"]
result = DeBruijnAssembler(k=5).assemble(reads)
out.append(f"contigs: {[str(c.seq) for c in result.contigs]}")
out.append(f"N50: {n50(result.contigs)}, L50: {l50(result.contigs)}")

template = "ATGGCAGGTGACCCGTTGACCGTACGTAACGCATGCAGT"
primers = design_primer(template, length=20, tm_target=60.0)
for p in primers[:2]:
    out.append(f"{p.sequence} Tm={p.tm:.1f}C GC={p.gc:.1%} score={p.score:.1f}")

target = "ATGGCAGGTGACCCGTTGACCGGTAACGCATGCAGTGGACCTAGG"
guides = design_guides(target)
out.append(f"top guide: {guides[0].spacer} PAM={guides[0].pam}")
offs = find_off_targets(guides[0], target, max_mismatches=3)
out.append(f"off-targets: {len(offs)}")

pop1 = [("A", "A"), ("A", "a"), ("a", "a")]
pop2 = [("A", "A"), ("A", "A"), ("A", "a")]
out.append(str(allele_stats(pop1)))
out.append(f"F_ST = {weir_cockerham_fst([pop1, pop2]):.4f}")

X, y = make_classification(n_samples=60, n_classes=3, random_state=0)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=0)
clf = KNNClassifier(k=3).fit(X_train, y_train)
pred = clf.predict(X_test)
out.append(f"Accuracy: {accuracy(y_test.tolist(), pred.tolist()):.2%}")

# README quick start
section("README quick start")
nx = bridge_quickstart()
output = nx.run_biokit("gc_content", {"sequence": "ATGGCAGGTGACCCGTGA"})
assert round(output.outputs["gc_percentage"], 2) == 61.11
orfs = nx.run_biokit(
    "find_orfs",
    {"sequence": "ATGGCAGGTGACCCGTGAATGAAACGTACGTTGA", "minimum_length": 6},
)
assert orfs.outputs["count"] >= 1
result = nx.interpret(
    "What does this GC content suggest about the sequence?",
    agent="literature",
    context={"biokit_output": output.outputs},
)
assert result.answer
out.append("README quickstart ok")

print("\n".join(out))
