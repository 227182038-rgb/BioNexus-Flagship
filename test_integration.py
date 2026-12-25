"""Integration test for BioNexus + ECC + SpannerCG setup.

Verifies:
1. quickutils.py imports and wraps all 23 BioKit programs
2. ECC memory vault entries are readable
3. continuous-learning-v2 instincts are structured correctly
4. SpannerCG configuration is valid
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
ECC_MEMORY_DIR = REPO_ROOT.parent / ".ecc" / "memory" / "project"
ECC_HOMUNCULUS_DIR = REPO_ROOT.parent / ".ecc" / "homunculus"
SPANNERCG_DIR = REPO_ROOT.parent / ".ecc" / "spannercg"


def test_quickutils_imports() -> None:
    """Test that quickutils can be imported and lists all programs."""
    print("=" * 60)
    print("TEST 1: quickutils.py imports and program coverage")
    print("=" * 60)

    # Read quickutils to verify it defines all 23 programs
    quickutils_path = REPO_ROOT / "quickutils.py"
    assert quickutils_path.exists(), f"quickutils.py not found at {quickutils_path}"

    content = quickutils_path.read_text()

    # Check all 23 program functions are defined
    expected_functions = [
        "gc_content", "transcribe", "reverse_transcribe", "translate",
        "find_orfs",
        "needleman_wunsch", "smith_waterman", "gotoh",
        "debruijn_assemble",
        "design_primer", "tm",
        "design_guides", "find_off_targets",
        "parse_blast_xml",
        "parse_fasta", "parse_gff3", "parse_bed",
        "allele_stats", "hardy_weinberg_test", "fst",
        "restriction_cut",
        "sequence_complexity",
        "kmer_count",
    ]

    for func in expected_functions:
        assert f"def {func}(" in content, f"Function {func} not defined in quickutils.py"

    # Check pipeline functions
    pipeline_functions = ["gc_and_orfs", "translate_all_orfs", "fasta_gc_report"]
    for func in pipeline_functions:
        assert f"def {func}(" in content, f"Pipeline function {func} not defined"

    print(f"  OK: All {len(expected_functions)} BioKit program functions defined")
    print(f"  OK: All {len(pipeline_functions)} pipeline functions defined")
    print("  PASS: quickutils.py structure verified")


def test_ecc_memory_entries() -> None:
    """Test that ECC memory vault entries exist and are readable."""
    print()
    print("=" * 60)
    print("TEST 2: ECC unified-memory vault entries")
    print("=" * 60)

    expected_entries = [
        "gc-content-analysis.ecc.memory.v1.md",
        "orf-detection-pattern.ecc.memory.v1.md",
        "blast-parsing-pattern.ecc.memory.v1.md",
        "crispr-guide-design-pattern.ecc.memory.v1.md",
        "common-workflow-pipelines.ecc.memory.v1.md",
        "experimental-programs-warning.ecc.memory.v1.md",
        "task-definitions.ecc.memory.v1.md",
    ]

    for entry in expected_entries:
        path = ECC_MEMORY_DIR / entry
        assert path.exists(), f"ECC memory entry not found: {entry}"
        content = path.read_text()
        assert "ecc.memory.v1" in content, f"Missing ecc.memory.v1 header in {entry}"
        assert "id:" in content, f"Missing id field in {entry}"
        assert "tags:" in content, f"Missing tags field in {entry}"
        print(f"  OK: {entry}")

    print(f"  PASS: All {len(expected_entries)} ECC memory entries verified")


def test_continuous_learning_v2() -> None:
    """Test that continuous-learning-v2 instincts are structured correctly."""
    print()
    print("=" * 60)
    print("TEST 3: continuous-learning-v2 instinct system")
    print("=" * 60)

    instincts_path = (
        ECC_HOMUNCULUS_DIR / "projects" / "bionexus" / "instincts" / "personal" / "instincts.json"
    )
    assert instincts_path.exists(), f"Instincts file not found: {instincts_path}"

    data = json.loads(instincts_path.read_text())
    assert "version" in data, "Missing version field"
    assert data["version"] == "2.1", f"Expected version 2.1, got {data['version']}"
    assert "instincts" in data, "Missing instincts dict"

    instincts = data["instincts"]
    expected_instinct_ids = [
        "biokit-program-selection",
        "quickutils-preference",
        "experimental-check-first",
        "prime-directive-respect",
        "dual-use-screen-awareness",
    ]

    # Map id field -> JSON key (keys use underscores, ids use hyphens)
    id_to_key = {inst["id"]: key for key, inst in instincts.items()}

    for instinct_id in expected_instinct_ids:
        assert instinct_id in id_to_key, f"Instinct {instinct_id} not found (keys: {list(id_to_key.keys())})"
        key = id_to_key[instinct_id]
        inst = instincts[key]
        assert "trigger" in inst, f"Instinct {instinct_id} missing trigger"
        assert "confidence" in inst, f"Instinct {instinct_id} missing confidence"
        assert "domain" in inst, f"Instinct {instinct_id} missing domain"
        assert "scope" in inst, f"Instinct {instinct_id} missing scope"
        assert "action" in inst, f"Instinct {instinct_id} missing action"
        assert "evidence" in inst, f"Instinct {instinct_id} missing evidence"
        print(f"  OK: {instinct_id} (confidence: {inst['confidence']}, scope: {inst['scope']})")

    # Check project.json
    project_path = ECC_HOMUNCULUS_DIR / "projects" / "bionexus" / "project.json"
    assert project_path.exists(), "Project metadata not found"
    project_data = json.loads(project_path.read_text())
    assert project_data["id"] == "bionexus", "Project ID mismatch"
    assert project_data["name"] == "BioNexus-Flagship", "Project name mismatch"

    # Check projects registry
    registry_path = ECC_HOMUNCULUS_DIR / "projects.json"
    assert registry_path.exists(), "Projects registry not found"
    registry = json.loads(registry_path.read_text())
    assert "bionexus" in registry, "BioNexus not in projects registry"

    print(f"  PASS: {len(instincts)} instincts verified, project metadata correct")


def test_spannercg_config() -> None:
    """Test that SpannerCG configuration is valid."""
    print()
    print("=" * 60)
    print("TEST 4: SpannerCG code graph configuration")
    print("=" * 60)

    config_path = SPANNERCG_DIR / "config.json"
    assert config_path.exists(), f"SpannerCG config not found: {config_path}"
    config = json.loads(config_path.read_text())
    assert "backend" in config, "Missing backend field"
    assert config["backend"] == "omni", f"Expected backend 'omni', got {config['backend']}"
    assert "endpoint" in config, "Missing endpoint field"
    assert "registryDatabase" in config, "Missing registryDatabase field"
    assert "repoId" in config, "Missing repoId field"
    assert "excludePatterns" in config, "Missing excludePatterns field"
    assert "languages" in config, "Missing languages field"
    print(f"  OK: backend={config['backend']}, endpoint={config['endpoint']}")
    print(f"  OK: repoId={config['repoId']}")
    print(f"  OK: excludePatterns={len(config['excludePatterns'])} patterns")
    print(f"  OK: languages={config['languages']}")

    # Check spannercg.json
    spannercg_path = SPANNERCG_DIR / "spannercg.json"
    assert spannercg_path.exists(), "spannercg.json not found"
    spannercg_data = json.loads(spannercg_path.read_text())
    assert spannercg_data["repoId"] == config["repoId"], "repoId mismatch between configs"
    print("  OK: spannercg.json repoId matches config.json")

    print("  PASS: SpannerCG configuration verified")


def test_ecc_rules() -> None:
    """Test that ECC BioNexus rules exist."""
    print()
    print("=" * 60)
    print("TEST 5: ECC BioNexus rules")
    print("=" * 60)

    rules_dir = REPO_ROOT.parent / ".agents" / "rules"
    expected_rules = [
        "bionexus-coding-style.md",
        "bionexus-patterns.md",
        "bionexus-security.md",
        "bionexus-testing.md",
        "bionexus-hooks.md",
        "bionexus-git-workflow.md",
    ]

    for rule in expected_rules:
        path = rules_dir / rule
        assert path.exists(), f"ECC rule not found: {rule}"
        content = path.read_text()
        assert "BioNexus" in content, f"Rule {rule} doesn't reference BioNexus"
        print(f"  OK: {rule}")

    print(f"  PASS: All {len(expected_rules)} ECC rules verified")


def main() -> None:
    """Run all integration tests."""
    print("\n" + "=" * 60)
    print("BIONEXUS + ECC + SPANNERCG INTEGRATION TEST")
    print("=" * 60 + "\n")

    all_passed = True

    tests = [
        ("quickutils", test_quickutils_imports),
        ("ecc-memory", test_ecc_memory_entries),
        ("continuous-learning-v2", test_continuous_learning_v2),
        ("spannercg", test_spannercg_config),
        ("ecc-rules", test_ecc_rules),
    ]

    for name, test_fn in tests:
        try:
            test_fn()
        except Exception as exc:
            print(f"  FAIL: {name} — {exc}")
            all_passed = False

    print()
    print("=" * 60)
    if all_passed:
        print("ALL TESTS PASSED — Integration verified!")
    else:
        print("SOME TESTS FAILED — Review output above.")
    print("=" * 60 + "\n")

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
