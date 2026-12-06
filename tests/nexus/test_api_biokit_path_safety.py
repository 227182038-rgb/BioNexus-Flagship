"""Regression tests for SEC-001: API file inputs must stay inside a root."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from bridge import quickstart
from nexus.api.app import app, set_nexus
from nexus.core.config import config
from nexus.providers.dummy import DummyProvider


@pytest.fixture()
def api_input_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = tmp_path / "inputs"
    root.mkdir()
    monkeypatch.setattr(config.api, "input_root", root)
    set_nexus(quickstart(provider=DummyProvider()))
    return root


@pytest.fixture()
def client(api_input_root: Path) -> TestClient:
    return TestClient(app, raise_server_exceptions=False)


def _biokit(client: TestClient, program: str, inputs: dict[str, object]):
    return client.post("/api/biokit", json={"program": program, "inputs": inputs})


def test_external_path_is_rejected(client: TestClient, tmp_path: Path) -> None:
    secret = tmp_path / "outside-secret.bed"
    secret.write_text("SECRET_CHROM\t0\t99\tdo-not-read\n", encoding="utf-8")

    response = _biokit(client, "parse_bed", {"source": str(secret)})

    assert response.status_code == 400
    assert "SECRET_CHROM" not in response.text


def test_traversal_is_rejected(client: TestClient, api_input_root: Path) -> None:
    (api_input_root.parent / "outside-secret.bed").write_text(
        "SECRET_CHROM\t0\t99\tdo-not-read\n", encoding="utf-8"
    )

    response = _biokit(client, "parse_bed", {"source": "../outside-secret.bed"})

    assert response.status_code == 400
    assert "SECRET_CHROM" not in response.text


def test_in_root_absolute_and_relative_paths_succeed(
    client: TestClient, api_input_root: Path
) -> None:
    (api_input_root / "ok.bed").write_text("chr1\t0\t10\n", encoding="utf-8")

    relative = _biokit(client, "parse_bed", {"source": "ok.bed"})
    absolute = _biokit(client, "parse_bed", {"source": str(api_input_root / "ok.bed")})

    assert relative.status_code == 200
    assert absolute.status_code == 200
    assert relative.json()["outputs"]["count"] == 1


def test_wrong_extension_is_rejected(client: TestClient, api_input_root: Path) -> None:
    (api_input_root / "notes.txt").write_text("chr1\t0\t10\n", encoding="utf-8")

    response = _biokit(client, "parse_bed", {"source": "notes.txt"})

    assert response.status_code == 400


def test_inline_text_is_still_allowed(client: TestClient) -> None:
    bed = _biokit(client, "parse_bed", {"source": "chr1\t0\t10\n"})
    fasta = _biokit(client, "parse_fasta", {"source": ">seq1\nATGC\n"})

    assert bed.status_code == 200
    assert bed.json()["outputs"]["count"] == 1
    assert fasta.status_code == 200
    assert fasta.json()["outputs"]["count"] == 1


def test_blast_xml_external_path_is_rejected(client: TestClient, tmp_path: Path) -> None:
    secret = tmp_path / "outside.xml"
    secret.write_text("<BlastOutput></BlastOutput>", encoding="utf-8")

    response = _biokit(client, "parse_blast_xml", {"path": str(secret)})

    assert response.status_code == 400
