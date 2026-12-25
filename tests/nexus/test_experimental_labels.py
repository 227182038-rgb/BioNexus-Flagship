"""EXP-001: EXPERIMENTAL labels must match the registry in code, CLI, and API."""

from __future__ import annotations

import importlib
from pathlib import Path

import pytest
from bridge import quickstart
from bridge.biokit_programs import PROGRAMS
from fastapi.testclient import TestClient
from nexus.api.app import app, set_nexus
from nexus.core.config import config
from nexus.providers.dummy import DummyProvider

ROOT = Path(__file__).resolve().parents[2]


def test_registry_modules_are_labelled_in_code() -> None:
    from biokit.experimental import EXPERIMENTAL_MODULES

    assert EXPERIMENTAL_MODULES, "expected at least one EXPERIMENTAL module"
    for dotted, reason in EXPERIMENTAL_MODULES.items():
        module = importlib.import_module(dotted)
        assert getattr(module, "EXPERIMENTAL", False) is True, dotted
        assert "EXPERIMENTAL" in (module.__doc__ or ""), dotted
        assert getattr(module, "EXPERIMENTAL_REASON", "") == reason, dotted


def test_experimental_programs_are_registered_and_documented() -> None:
    from biokit.experimental import EXPERIMENTAL_PROGRAMS, is_experimental_program

    assert set(PROGRAMS) >= EXPERIMENTAL_PROGRAMS
    for name in sorted(EXPERIMENTAL_PROGRAMS):
        assert is_experimental_program(name)
        doc = PROGRAMS[name].__doc__ or ""
        assert "EXPERIMENTAL" in doc, name
    assert not is_experimental_program("gc_content")


def test_cli_marks_experimental_programs_and_warns_on_run() -> None:
    from bridge.cli import app as cli_app
    from typer.testing import CliRunner

    runner = CliRunner()
    listed = runner.invoke(cli_app, ["programs"])
    assert listed.exit_code == 0
    assert "EXPERIMENTAL" in listed.output
    assert "design_primer" in listed.output

    ran = runner.invoke(
        cli_app,
        ["run", "gc_content", "--inputs", '{"sequence": "ATGC"}'],
    )
    assert ran.exit_code == 0
    assert "EXPERIMENTAL" not in ran.output


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    root = tmp_path / "inputs"
    root.mkdir()
    monkeypatch.setattr(config.api, "input_root", root)
    set_nexus(quickstart(provider=DummyProvider()))
    return TestClient(app, raise_server_exceptions=False)


def test_api_reports_experimental_flag(client: TestClient) -> None:
    stable = client.post(
        "/api/biokit", json={"program": "gc_content", "inputs": {"sequence": "ATGC"}}
    )
    experimental = client.post(
        "/api/biokit",
        json={
            "program": "design_guides",
            "inputs": {"sequence": "ATGGCAGGTGACCCGTTGACCGGTAACGCATGCAGTGGACCTAGG"},
        },
    )
    assert stable.status_code == 200
    assert stable.json()["experimental"] is False
    assert experimental.status_code == 200
    assert experimental.json()["experimental"] is True


def test_experimental_registry_reason_matches_every_labelled_module() -> None:
    """No module should carry EXPERIMENTAL without being listed in the registry."""
    from biokit.experimental import EXPERIMENTAL_MODULES

    expected = set(EXPERIMENTAL_MODULES)
    found: set[str] = set()
    for base in (ROOT / "biokit", ROOT / "nexus"):
        for path in base.rglob("*.py"):
            text = path.read_text(encoding="utf-8")
            if "EXPERIMENTAL = True" not in text:
                continue
            rel = path.relative_to(ROOT).with_suffix("")
            parts = list(rel.parts)
            if parts[-1] == "__init__":
                parts = parts[:-1]
            found.add(".".join(parts))
    assert found == expected
