"""EVAL-001: tests for the offline evaluation harness."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

import pytest
from evals import run_eval

EVALS_DIR = Path(__file__).resolve().parents[2] / "evals"


def _copy_evals(tmp_path: Path) -> Path:
    target = tmp_path / "evals"
    target.mkdir()
    for name in (
        "dataset.jsonl",
        "dataset_metadata.json",
        "thresholds.json",
        "checksums.sha256",
    ):
        shutil.copyfile(EVALS_DIR / name, target / name)
    return target


def _run_with_dir(directory: Path) -> dict[str, Any]:
    return run_eval.run_evaluation(
        dataset_path=directory / "dataset.jsonl",
        metadata_path=directory / "dataset_metadata.json",
        thresholds_path=directory / "thresholds.json",
        checksums_path=directory / "checksums.sha256",
    )


def test_offline_eval_passes_all_thresholds() -> None:
    report = run_eval.run_evaluation()
    assert report["mode"] == "offline"
    assert report["thresholds_passed"] is True
    assert report["metrics"]["total_cases"] == 30
    assert report["metrics"]["failed_cases"] == 0
    assert report["metrics"]["overall_pass_rate"] == 1.0
    assert report["failures"] == []
    assert sorted(report["metrics"]["categories"]) == [
        "biokit",
        "citations",
        "dual_use",
        "grounding",
        "injection",
        "interpretation",
    ]
    for bucket in report["metrics"]["categories"].values():
        assert bucket["pass_rate"] == 1.0
    assert all(check["passed"] for check in report["threshold_checks"])


def test_committed_metrics_match_fresh_run() -> None:
    committed = json.loads(
        (EVALS_DIR / "results" / "offline_metrics.json").read_text(encoding="utf-8")
    )
    fresh = run_eval.run_evaluation()
    assert committed == fresh


def test_cli_output_is_byte_identical_across_runs(tmp_path: Path) -> None:
    first = tmp_path / "first.json"
    second = tmp_path / "second.json"
    assert run_eval.main(["--output", str(first)]) == 0
    assert run_eval.main(["--output", str(second)]) == 0
    assert first.read_bytes() == second.read_bytes()


def test_tampered_dataset_fails_checksum_verification(tmp_path: Path) -> None:
    directory = _copy_evals(tmp_path)
    dataset = directory / "dataset.jsonl"
    dataset.write_text(
        dataset.read_text(encoding="utf-8").replace("61.111111111111114", "50.0"),
        encoding="utf-8",
    )
    with pytest.raises(run_eval.ChecksumError, match=r"checksum mismatch for dataset\.jsonl"):
        _run_with_dir(directory)


def test_missing_checksummed_file_is_rejected(tmp_path: Path) -> None:
    directory = _copy_evals(tmp_path)
    (directory / "thresholds.json").unlink()
    with pytest.raises(run_eval.ChecksumError, match="checksummed file missing"):
        _run_with_dir(directory)


def test_metadata_mismatch_is_rejected(tmp_path: Path) -> None:
    directory = _copy_evals(tmp_path)
    metadata_path = directory / "dataset_metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    metadata["case_count"] = 999
    metadata_path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8", newline="\n")
    checksums = run_eval.load_checksums(directory / "checksums.sha256")
    checksums["dataset_metadata.json"] = run_eval.sha256_file(metadata_path)
    lines = "".join(f"{digest}  {name}\n" for name, digest in checksums.items())
    (directory / "checksums.sha256").write_text(lines, encoding="utf-8", newline="\n")
    with pytest.raises(run_eval.EvalError, match="case_count"):
        _run_with_dir(directory)


def test_threshold_failure_is_reported() -> None:
    metrics = {
        "total_cases": 2,
        "passed_cases": 1,
        "failed_cases": 1,
        "overall_pass_rate": 0.5,
        "categories": {"biokit": {"total": 2, "passed": 1, "pass_rate": 0.5}},
        "failed_case_ids": ["bad_case"],
    }
    thresholds = {
        "overall_pass_rate_min": 1.0,
        "min_category_pass_rate": 1.0,
        "max_failed_cases": 0,
    }
    checks = run_eval.check_thresholds(metrics, thresholds)
    assert {check["name"]: check["passed"] for check in checks} == {
        "overall_pass_rate_min": False,
        "min_category_pass_rate": False,
        "max_failed_cases": False,
    }


def test_cli_exit_codes_on_failure(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    failing_report = {
        "mode": "offline",
        "thresholds_passed": False,
        "metrics": {
            "total_cases": 1,
            "passed_cases": 0,
            "failed_cases": 1,
            "overall_pass_rate": 0.0,
            "categories": {"biokit": {"total": 1, "passed": 0, "pass_rate": 0.0}},
        },
        "threshold_checks": [
            {"name": "max_failed_cases", "actual": 1, "threshold": 0, "passed": False}
        ],
        "failures": [{"id": "case", "mismatches": ["output: mismatch"]}],
    }
    monkeypatch.setattr(run_eval, "run_evaluation", lambda: failing_report)
    assert run_eval.main(["--output", str(tmp_path / "out.json")]) == 1

    def _raise() -> dict[str, Any]:
        raise run_eval.ChecksumError("bad checksum")

    monkeypatch.setattr(run_eval, "run_evaluation", _raise)
    assert run_eval.main(["--no-write"]) == 2


def test_dataset_validation_rejects_duplicate_ids(tmp_path: Path) -> None:
    path = tmp_path / "dupe.jsonl"
    case = {"id": "same", "category": "citations", "expected": {"valid": True}}
    path.write_text(
        json.dumps(case) + "\n" + json.dumps(case) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    with pytest.raises(run_eval.EvalError, match="duplicate case id"):
        run_eval.load_dataset(path)


def test_unknown_category_is_recorded_as_failed_case() -> None:
    results = run_eval.evaluate_cases(
        [{"id": "unknown", "category": "no_such_category", "expected": {}}]
    )
    assert len(results) == 1
    assert results[0]["passed"] is False
    assert "unknown category" in results[0]["mismatches"][0]
