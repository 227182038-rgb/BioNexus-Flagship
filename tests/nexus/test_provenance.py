"""PROV-001: provenance manifests, deterministic replay, and fingerprint checks."""

from __future__ import annotations

import hashlib

import pytest
from nexus.core.biokit import (
    BioKitOutput,
    InProcessBioKit,
    ProvenanceMismatchError,
    build_provenance_manifest,
    canonical_sha256,
    replay_program,
)
from nexus.core.types import Evidence, EvidenceClass


class EchoProgram:
    name = "echo"

    def run(self, inputs: dict[str, object]) -> dict[str, object]:
        return {"echo": inputs.get("message", ""), "seed_echo": inputs.get("seed")}


class RandomishProgram:
    """Deterministic only when the input seed is honoured."""

    name = "seeded"

    def run(self, inputs: dict[str, object]) -> dict[str, object]:
        seed = int(inputs.get("seed", 0))
        return {"value": (seed * 2654435761) % 2**32}


@pytest.fixture()
def biokit() -> InProcessBioKit:
    bk = InProcessBioKit()
    bk.register_program(EchoProgram())
    bk.register_program(RandomishProgram())
    return bk


def test_manifest_has_all_provenance_fields(biokit: InProcessBioKit) -> None:
    inputs = {"message": "hello", "seed": 12345}
    out = biokit.run("echo", inputs)
    manifest = out.manifest
    assert manifest is not None
    assert manifest.program == "echo"
    assert manifest.inputs_sha256 == canonical_sha256(inputs)
    assert manifest.outputs_sha256 == canonical_sha256(out.outputs)
    assert manifest.seed == 12345
    assert manifest.parameters == inputs
    assert manifest.python_version
    assert manifest.platform
    assert manifest.packages.get("bionexus-platform")
    assert manifest.reference_data["genetic_code"] == "NCBI standard table 1"
    assert manifest.git_commit
    assert len(manifest.fingerprint) == 64


def test_manifest_hash_is_deterministic_across_runs(biokit: InProcessBioKit) -> None:
    inputs = {"message": "repeat"}
    first = biokit.run("echo", inputs)
    second = biokit.run("echo", inputs)
    assert first.manifest is not None and second.manifest is not None
    assert first.manifest.fingerprint == second.manifest.fingerprint
    assert first.fingerprint == second.fingerprint


def test_replay_reproduces_identical_hashes(biokit: InProcessBioKit) -> None:
    inputs = {"seed": 987654}
    original = biokit.run("seeded", inputs)
    replayed = replay_program(biokit, "seeded", inputs, original)
    assert replayed.outputs == original.outputs
    assert replayed.manifest is not None and original.manifest is not None
    assert replayed.manifest.fingerprint == original.manifest.fingerprint


def test_replay_detects_tampered_output_manifest(biokit: InProcessBioKit) -> None:
    inputs = {"message": "hello"}
    original = biokit.run("echo", inputs)
    assert original.manifest is not None
    tampered_manifest = original.manifest.model_copy(
        update={"outputs_sha256": canonical_sha256({"echo": "forged"})}
    )
    with pytest.raises(ProvenanceMismatchError, match="outputs_sha256 mismatch"):
        replay_program(biokit, "echo", inputs, tampered_manifest)


def test_replay_detects_input_mismatch(biokit: InProcessBioKit) -> None:
    original = biokit.run("echo", {"message": "hello"})
    with pytest.raises(ProvenanceMismatchError, match="inputs_sha256 mismatch"):
        replay_program(biokit, "echo", {"message": "different"}, original)


def test_replay_rejects_missing_manifest(biokit: InProcessBioKit) -> None:
    out = biokit.run("echo", {"message": "hello"})
    bare = BioKitOutput(
        program=out.program,
        inputs_fingerprint=out.inputs_fingerprint,
        outputs=out.outputs,
        fingerprint=out.fingerprint,
    )
    with pytest.raises(ProvenanceMismatchError, match="no provenance manifest"):
        replay_program(biokit, "echo", {"message": "hello"}, bare)


def test_build_manifest_records_seed_and_reference_data() -> None:
    manifest = build_provenance_manifest(
        "custom",
        {"seed": 7, "x": [1, 2]},
        {"y": 3},
        reference_data={"genetic_code": "test-table"},
        git_commit="abc123",
    )
    assert manifest.seed == 7
    assert manifest.reference_data == {"genetic_code": "test-table"}
    assert manifest.git_commit == "abc123"
    assert manifest.fingerprint == manifest.model_copy().fingerprint


def test_as_evidence_includes_manifest_fingerprint(biokit: InProcessBioKit) -> None:
    out = biokit.run("echo", {"message": "hello"})
    evidence = out.as_evidence()
    assert evidence.source_class == EvidenceClass.DETERMINISTIC
    assert out.manifest is not None
    assert evidence.metadata["manifest_fingerprint"] == out.manifest.fingerprint
    expected = hashlib.sha256(
        f"{evidence.source_uri}\x00{evidence.content}".encode()
    ).hexdigest()
    assert evidence.fingerprint == expected


def test_evidence_rejects_forged_fingerprint() -> None:
    with pytest.raises(ValueError, match="fingerprint does not match"):
        Evidence(
            source_class=EvidenceClass.PUBLICATION,
            source_uri="doi:10.1/test",
            content="hello",
            fingerprint="0" * 64,
        )
