"""DOC-001: CLI commands must be registered under their documented names."""

from __future__ import annotations

from bridge.biokit_programs import PROGRAMS


def test_biokit_cli_help_lists_documented_commands() -> None:
    from biokit.cli import app
    from typer.testing import CliRunner

    result = CliRunner().invoke(app, ["--help"])

    assert result.exit_code == 0
    for name in ("gc", "orfs", "translate", "version"):
        assert name in result.output
    assert "-gc" not in result.output
    assert "-orfs" not in result.output


def test_biokit_cli_gc_command() -> None:
    from biokit.cli import app
    from typer.testing import CliRunner

    result = CliRunner().invoke(app, ["gc", "--sequence", "ATGGCAGGT"])

    assert result.exit_code == 0
    assert "55.56%" in result.output


def test_biokit_cli_orfs_command() -> None:
    from biokit.cli import app
    from typer.testing import CliRunner

    result = CliRunner().invoke(
        app,
        ["orfs", "--sequence", "ATGGCAGGTGACCCGTGA", "--min-length", "6"],
    )

    assert result.exit_code == 0
    assert "MAGDP" in result.output


def test_biokit_cli_translate_and_version_commands() -> None:
    from biokit.cli import app
    from typer.testing import CliRunner

    runner = CliRunner()
    translated = runner.invoke(
        app,
        ["translate", "--sequence", "ATGGCAGGTGACCCGTGA"],
    )
    version = runner.invoke(app, ["version"])

    assert translated.exit_code == 0
    assert "MAGDP" in translated.output
    assert version.exit_code == 0
    assert "BioKit" in version.output


def test_bionexus_biokit_commands_use_positional_arguments() -> None:
    from bridge.cli import app
    from typer.testing import CliRunner

    runner = CliRunner()
    gc_result = runner.invoke(app, ["biokit", "gc", "ATGGCAGGT"])
    orfs_result = runner.invoke(
        app,
        ["biokit", "orfs", "ATGGCAGGTGACCCGTGA", "--min-length", "6"],
    )
    translate_result = runner.invoke(
        app,
        ["biokit", "translate", "ATGGCAGGTGACCCGTGA"],
    )
    version_result = runner.invoke(app, ["biokit", "version"])

    assert gc_result.exit_code == 0
    assert "55.56%" in gc_result.output
    assert orfs_result.exit_code == 0
    assert "MAGDP" in orfs_result.output
    assert translate_result.exit_code == 0
    assert "MAGDP" in translate_result.output
    assert version_result.exit_code == 0
    assert "BioKit" in version_result.output


def test_bionexus_nexus_commands_use_positional_arguments() -> None:
    from bridge.cli import app
    from typer.testing import CliRunner

    runner = CliRunner()
    interpret_result = runner.invoke(
        app,
        ["nexus", "interpret", "What does BRCA1 do?"],
    )
    agents_result = runner.invoke(app, ["nexus", "agents"])

    assert interpret_result.exit_code == 0
    assert "Answer:" in interpret_result.output
    assert agents_result.exit_code == 0
    assert "literature" in agents_result.output


def test_program_listings_are_ascii_safe_for_cp1252_consoles() -> None:
    """Windows cp1252 consoles must be able to render every program summary."""
    for name, cls in sorted(PROGRAMS.items()):
        summary = (cls.__doc__ or "").strip().split("\n")[0]
        assert summary, f"missing docstring summary for {name}"
        summary.encode("cp1252")
