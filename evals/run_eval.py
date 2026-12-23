"""Offline deterministic evaluation harness for BioNexus (EVAL-001).

The harness evaluates a versioned JSONL dataset of deterministic BioKit
computations and NEXUS AI-reliability post-checks. It never makes network or
paid-LLM calls: interpretation cases use the deterministic ``DummyProvider``.

Usage
-----
    python -m evals.run_eval
    python -m evals.run_eval --output evals/results/offline_metrics.json

Integrity and gating
--------------------
Before evaluating, the harness verifies every file listed in
``evals/checksums.sha256``. It then enforces the thresholds in
``evals/thresholds.json`` and exits non-zero if any threshold fails.
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import math
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from bridge import quickstart
from nexus.core.biokit import InProcessBioKit
from nexus.core.engine import Engine
from nexus.intelligence.grounding import (
    check_citations,
    check_grounding,
    sanitize_untrusted_text,
)
from nexus.intelligence.interpretation import InterpretationModule
from nexus.intelligence.safety import screen_dual_use
from nexus.providers.dummy import DummyProvider
from nexus.sdk import Nexus

EVALS_DIR = Path(__file__).resolve().parent
DEFAULT_DATASET = EVALS_DIR / "dataset.jsonl"
DEFAULT_METADATA = EVALS_DIR / "dataset_metadata.json"
DEFAULT_THRESHOLDS = EVALS_DIR / "thresholds.json"
DEFAULT_CHECKSUMS = EVALS_DIR / "checksums.sha256"
DEFAULT_OUTPUT = EVALS_DIR / "results" / "offline_metrics.json"

_REQUIRED_THRESHOLD_KEYS = (
    "overall_pass_rate_min",
    "min_category_pass_rate",
    "max_failed_cases",
)


class EvalError(RuntimeError):
    """Raised when the evaluation dataset or configuration is invalid."""


class ChecksumError(EvalError):
    """Raised when an evaluation file does not match its recorded checksum."""


def sha256_file(path: Path) -> str:
    """Return the lowercase SHA-256 hex digest of ``path``."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_checksums(checksums_path: Path) -> dict[str, str]:
    """Parse a ``sha256sum``-style checksum file into ``{filename: digest}``."""
    try:
        text = checksums_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ChecksumError(f"cannot read checksum file {checksums_path}: {exc}") from exc

    checksums: dict[str, str] = {}
    for lineno, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            raise ChecksumError(f"malformed checksum line {lineno} in {checksums_path.name}")
        digest, name = parts
        name = name.strip().lstrip("*")
        if not name or len(digest) != 64 or any(c not in "0123456789abcdefABCDEF" for c in digest):
            raise ChecksumError(f"malformed checksum line {lineno} in {checksums_path.name}")
        if name in checksums:
            raise ChecksumError(f"duplicate checksum entry for {name!r}")
        checksums[name] = digest.lower()
    if not checksums:
        raise ChecksumError(f"checksum file {checksums_path.name} is empty")
    return checksums


def verify_checksums(base_dir: Path, checksums_path: Path) -> dict[str, str]:
    """Verify every file listed in ``checksums_path`` exists and matches its digest."""
    checksums = load_checksums(checksums_path)
    for name, expected in checksums.items():
        target = base_dir / name
        if not target.is_file():
            raise ChecksumError(f"checksummed file missing: {name}")
        actual = sha256_file(target)
        if actual != expected:
            raise ChecksumError(
                f"checksum mismatch for {name}: expected {expected}, got {actual}"
            )
    return checksums


def load_dataset(path: Path) -> list[dict[str, Any]]:
    """Load and validate the JSONL evaluation dataset."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise EvalError(f"cannot read dataset {path}: {exc}") from exc

    cases: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for lineno, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue
        try:
            case = json.loads(line)
        except json.JSONDecodeError as exc:
            raise EvalError(f"invalid JSON on dataset line {lineno}: {exc}") from exc
        if not isinstance(case, dict):
            raise EvalError(f"dataset line {lineno} must be a JSON object")
        case_id = case.get("id")
        category = case.get("category")
        expected = case.get("expected")
        if not isinstance(case_id, str) or not case_id:
            raise EvalError(f"dataset line {lineno} has missing/invalid id")
        if not isinstance(category, str) or not category:
            raise EvalError(f"case {case_id!r} has missing/invalid category")
        if not isinstance(expected, dict):
            raise EvalError(f"case {case_id!r} has missing/invalid expected object")
        if case_id in seen_ids:
            raise EvalError(f"duplicate case id {case_id!r}")
        seen_ids.add(case_id)
        cases.append(case)
    if not cases:
        raise EvalError(f"dataset {path.name} contains no cases")
    return cases


def load_thresholds(path: Path) -> dict[str, Any]:
    """Load and validate evaluation thresholds."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise EvalError(f"cannot read thresholds {path.name}: {exc}") from exc
    if not isinstance(data, dict):
        raise EvalError("thresholds file must contain a JSON object")
    for key in _REQUIRED_THRESHOLD_KEYS:
        value = data.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise EvalError(f"threshold {key!r} must be a number")
        if key == "max_failed_cases":
            if not isinstance(value, int) or value < 0:
                raise EvalError("threshold 'max_failed_cases' must be a non-negative integer")
        elif not 0.0 <= float(value) <= 1.0:
            raise EvalError(f"threshold {key!r} must be between 0 and 1")
    return data


def validate_metadata(
    metadata: dict[str, Any], dataset_sha256: str, cases: list[dict[str, Any]]
) -> None:
    """Check dataset metadata against the loaded dataset."""
    if not isinstance(metadata, dict):
        raise EvalError("dataset metadata must be a JSON object")
    if metadata.get("case_count") != len(cases):
        raise EvalError(
            f"metadata case_count {metadata.get('case_count')!r} does not match "
            f"loaded case count {len(cases)}"
        )
    if metadata.get("dataset_sha256") != dataset_sha256:
        raise EvalError("metadata dataset_sha256 does not match dataset file")
    categories = sorted({str(case["category"]) for case in cases})
    declared = metadata.get("categories")
    if not isinstance(declared, list) or sorted(str(c) for c in declared) != categories:
        raise EvalError("metadata categories do not match dataset categories")


def _compare_values(
    actual: Any, expected: Any, tolerance: float, path: str, mismatches: list[str]
) -> None:
    """Recursively compare expected (subset) values against actual output."""
    if isinstance(expected, dict):
        if not isinstance(actual, dict):
            mismatches.append(f"{path}: expected object, got {type(actual).__name__}")
            return
        for key, expected_value in expected.items():
            if key not in actual:
                mismatches.append(f"{path}.{key}: missing")
                continue
            _compare_values(actual[key], expected_value, tolerance, f"{path}.{key}", mismatches)
        return
    if isinstance(expected, list):
        if not isinstance(actual, list):
            mismatches.append(f"{path}: expected list, got {type(actual).__name__}")
            return
        if len(actual) != len(expected):
            mismatches.append(f"{path}: expected {len(expected)} items, got {len(actual)}")
            return
        for index, (actual_item, expected_item) in enumerate(
            zip(actual, expected, strict=True)
        ):
            _compare_values(actual_item, expected_item, tolerance, f"{path}[{index}]", mismatches)
        return
    if isinstance(expected, bool) or expected is None:
        if actual != expected or isinstance(actual, bool) != isinstance(expected, bool):
            mismatches.append(f"{path}: expected {expected!r}, got {actual!r}")
        return
    if isinstance(expected, (int, float)):
        if isinstance(actual, bool) or not isinstance(actual, (int, float)):
            mismatches.append(f"{path}: expected number {expected!r}, got {actual!r}")
            return
        if not math.isclose(float(actual), float(expected), rel_tol=0.0, abs_tol=tolerance):
            mismatches.append(f"{path}: expected {expected!r}, got {actual!r}")
        return
    if actual != expected:
        mismatches.append(f"{path}: expected {expected!r}, got {actual!r}")


def _run_interpretation(case: dict[str, Any]) -> dict[str, Any]:
    """Run one offline interpretation case with the deterministic DummyProvider."""
    engine = Engine(biokit=InProcessBioKit())
    provider = DummyProvider(responder=case["provider_response"])
    module = InterpretationModule(engine=engine, provider=provider)
    result = asyncio.run(module.run(case["question"], context=case["context"]))
    return {
        "answer": result.answer,
        "confidence": result.confidence.value,
        "grounding_warning": "Grounding warning" in result.explanation,
    }


def _evaluate_actual(case: dict[str, Any], nx: Nexus) -> dict[str, Any]:
    """Execute one case and return the observed output mapping."""
    category = case["category"]
    if category == "biokit":
        outputs: dict[str, Any] = nx.run_biokit(case["task"], case["inputs"]).outputs
        return outputs
    if category == "grounding":
        return check_grounding(case["answer"], case["references"]).as_dict()
    if category == "citations":
        return check_citations(case["answer"], case["sources"]).as_dict()
    if category == "injection":
        result = sanitize_untrusted_text(case["text"])
        return {"flagged": result.flagged, "text_equals": result.text}
    if category == "dual_use":
        decision = screen_dual_use(case["question"])
        return {"blocked": decision.blocked, "categories": decision.categories}
    if category == "interpretation":
        return _run_interpretation(case)
    raise EvalError(f"case {case['id']!r} has unknown category {category!r}")


def evaluate_cases(cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Evaluate all cases in order, returning per-case results."""
    nx = quickstart()
    results: list[dict[str, Any]] = []
    for case in cases:
        tolerance = float(case.get("tolerance", 1e-9))
        mismatches: list[str] = []
        try:
            actual = _evaluate_actual(case, nx)
            _compare_values(actual, case["expected"], tolerance, "output", mismatches)
        except Exception as exc:
            mismatches = [f"exception: {type(exc).__name__}: {exc}"]
        results.append(
            {
                "id": case["id"],
                "category": case["category"],
                "passed": not mismatches,
                "mismatches": mismatches,
            }
        )
    return results


def compute_metrics(results: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute overall and per-category pass metrics from case results."""
    categories: dict[str, dict[str, int]] = {}
    for result in results:
        category = str(result["category"])
        bucket = categories.setdefault(category, {"total": 0, "passed": 0})
        bucket["total"] += 1
        if result["passed"]:
            bucket["passed"] += 1

    category_metrics: dict[str, dict[str, Any]] = {}
    for category in sorted(categories):
        bucket = categories[category]
        category_metrics[category] = {
            "total": bucket["total"],
            "passed": bucket["passed"],
            "pass_rate": bucket["passed"] / bucket["total"],
        }

    total = len(results)
    passed = sum(1 for result in results if result["passed"])
    return {
        "total_cases": total,
        "passed_cases": passed,
        "failed_cases": total - passed,
        "overall_pass_rate": passed / total if total else 0.0,
        "categories": category_metrics,
        "failed_case_ids": sorted(str(r["id"]) for r in results if not r["passed"]),
    }


def check_thresholds(
    metrics: dict[str, Any], thresholds: dict[str, Any]
) -> list[dict[str, Any]]:
    """Return one check record per configured threshold."""
    overall_min = float(thresholds["overall_pass_rate_min"])
    category_min = float(thresholds["min_category_pass_rate"])
    max_failed = int(thresholds["max_failed_cases"])
    categories = metrics["categories"]
    min_category_actual = min(
        (float(bucket["pass_rate"]) for bucket in categories.values()), default=0.0
    )
    return [
        {
            "name": "overall_pass_rate_min",
            "actual": metrics["overall_pass_rate"],
            "threshold": overall_min,
            "passed": metrics["overall_pass_rate"] >= overall_min,
        },
        {
            "name": "min_category_pass_rate",
            "actual": min_category_actual,
            "threshold": category_min,
            "passed": min_category_actual >= category_min,
        },
        {
            "name": "max_failed_cases",
            "actual": metrics["failed_cases"],
            "threshold": max_failed,
            "passed": metrics["failed_cases"] <= max_failed,
        },
    ]


def run_evaluation(
    dataset_path: Path = DEFAULT_DATASET,
    metadata_path: Path = DEFAULT_METADATA,
    thresholds_path: Path = DEFAULT_THRESHOLDS,
    checksums_path: Path = DEFAULT_CHECKSUMS,
) -> dict[str, Any]:
    """Verify integrity, run the offline evaluation, and enforce thresholds."""
    base_dir = checksums_path.parent
    verified = verify_checksums(base_dir, checksums_path)

    dataset_sha = sha256_file(dataset_path)
    metadata_sha = sha256_file(metadata_path)
    thresholds_sha = sha256_file(thresholds_path)
    for path, digest in (
        (dataset_path, dataset_sha),
        (metadata_path, metadata_sha),
        (thresholds_path, thresholds_sha),
    ):
        expected = verified.get(path.name)
        if expected is None:
            raise ChecksumError(f"{path.name} is not listed in {checksums_path.name}")
        if digest != expected:
            raise ChecksumError(f"checksum mismatch for {path.name}")

    cases = load_dataset(dataset_path)
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    validate_metadata(metadata, dataset_sha, cases)
    thresholds = load_thresholds(thresholds_path)

    results = evaluate_cases(cases)
    metrics = compute_metrics(results)
    threshold_checks = check_thresholds(metrics, thresholds)
    failures = [
        {"id": result["id"], "mismatches": result["mismatches"]}
        for result in results
        if not result["passed"]
    ]
    return {
        "schema_version": "1.0",
        "harness": "evals/run_eval.py",
        "mode": "offline",
        "dataset": {
            "file": dataset_path.name,
            "sha256": dataset_sha,
            "case_count": len(cases),
            "metadata_sha256": metadata_sha,
        },
        "thresholds": {
            "file": thresholds_path.name,
            "sha256": thresholds_sha,
            "overall_pass_rate_min": float(thresholds["overall_pass_rate_min"]),
            "min_category_pass_rate": float(thresholds["min_category_pass_rate"]),
            "max_failed_cases": int(thresholds["max_failed_cases"]),
        },
        "metrics": metrics,
        "threshold_checks": threshold_checks,
        "thresholds_passed": all(bool(check["passed"]) for check in threshold_checks),
        "failures": failures,
    }


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for the offline evaluation harness."""
    parser = argparse.ArgumentParser(description="Run the BioNexus offline eval harness")
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Path to write JSON metrics (default: evals/results/offline_metrics.json)",
    )
    parser.add_argument(
        "--no-write",
        action="store_true",
        help="Do not write the metrics JSON file",
    )
    args = parser.parse_args(argv)

    try:
        report = run_evaluation()
    except (EvalError, OSError, json.JSONDecodeError) as exc:
        print(f"eval error: {exc}", file=sys.stderr)
        return 2

    output_text = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if not args.no_write:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output_text, encoding="utf-8", newline="\n")

    metrics = report["metrics"]
    print(
        f"Offline eval: {metrics['passed_cases']}/{metrics['total_cases']} cases passed "
        f"({metrics['overall_pass_rate']:.2%})"
    )
    for category, bucket in metrics["categories"].items():
        print(f"  {category}: {bucket['passed']}/{bucket['total']} ({bucket['pass_rate']:.2%})")
    if report["thresholds_passed"]:
        print("Thresholds: PASS")
        return 0
    print("Thresholds: FAIL", file=sys.stderr)
    for check in report["threshold_checks"]:
        if not check["passed"]:
            print(
                f"  {check['name']}: actual={check['actual']} threshold={check['threshold']}",
                file=sys.stderr,
            )
    for failure in report["failures"]:
        print(f"  failed {failure['id']}: {failure['mismatches']}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
