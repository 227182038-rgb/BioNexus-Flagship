"""Tests for the uncertainty calibration module.

Covers the Days 31-60 evaluation deliverable: conformal prediction and
calibration metrics for AI-assisted claim uncertainty envelopes (P6).
"""

from __future__ import annotations

from nexus.core.types import EvidenceClass
from nexus.intelligence.uncertainty import (
    CalibrationRecord,
    ConformalPredictor,
    brier_score,
    calibrate_uncertainty,
    calibrated_confidence_from_interpretation,
    calibration_curve,
    expected_calibration_error,
)

# ── brier_score ───────────────────────────────────────────────────────────


def test_brier_score_perfect_calibration_is_zero() -> None:
    records = [
        CalibrationRecord(confidence=1.0, correct=1.0),
        CalibrationRecord(confidence=0.0, correct=0.0),
    ]
    assert brier_score(records) == 0.0


def test_brier_score_worst_case() -> None:
    records = [
        CalibrationRecord(confidence=1.0, correct=0.0),
        CalibrationRecord(confidence=0.0, correct=1.0),
    ]
    assert brier_score(records) == 1.0


def test_brier_score_empty_is_zero() -> None:
    assert brier_score([]) == 0.0


def test_brier_score_midpoint() -> None:
    records = [CalibrationRecord(confidence=0.5, correct=1.0)]
    assert brier_score(records) == 0.25


# ── expected_calibration_error ────────────────────────────────────────────


def test_ece_perfectly_calibrated_is_zero() -> None:
    # Within each bin, accuracy == confidence (truly calibrated).
    # Bin 8 (confidence ~0.8): 80 % correct -> accuracy 0.8 == confidence 0.8.
    records = [CalibrationRecord(confidence=0.8, correct=1.0) for _ in range(8)]
    records += [CalibrationRecord(confidence=0.8, correct=0.0) for _ in range(2)]
    # Bin 2 (confidence ~0.2): 20 % correct -> accuracy 0.2 == confidence 0.2.
    records += [CalibrationRecord(confidence=0.2, correct=1.0) for _ in range(2)]
    records += [CalibrationRecord(confidence=0.2, correct=0.0) for _ in range(8)]
    assert abs(expected_calibration_error(records, n_bins=10)) < 1e-9


def test_ece_miscalibrated_is_positive() -> None:
    # Overconfident: high confidence but always wrong.
    records = [CalibrationRecord(confidence=0.9, correct=0.0) for _ in range(10)]
    ece = expected_calibration_error(records, n_bins=10)
    assert 0.0 < ece <= 1.0


def test_ece_empty_is_zero() -> None:
    assert expected_calibration_error([], n_bins=10) == 0.0


def test_ece_rejects_bad_confidence() -> None:
    try:
        CalibrationRecord(confidence=1.5, correct=1.0)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for confidence > 1")


# ── calibration_curve ─────────────────────────────────────────────────────


def test_calibration_curve_structure() -> None:
    records = [CalibrationRecord(confidence=0.5, correct=1.0) for _ in range(5)]
    curve = calibration_curve(records, n_bins=5)
    assert isinstance(curve, list)
    for entry in curve:
        assert set(entry) == {"bin_index", "mean_confidence", "accuracy", "count"}
        assert 0.0 <= entry["mean_confidence"] <= 1.0
        assert 0.0 <= entry["accuracy"] <= 1.0
        assert entry["count"] > 0


def test_calibration_curve_empty() -> None:
    assert calibration_curve([], n_bins=5) == []


# ── ConformalPredictor ──────────────────────────────────────────────────


def test_conformal_predictor_threshold_increases_with_coverage() -> None:
    records = [CalibrationRecord(confidence=c, correct=1.0) for c in [0.1, 0.4, 0.7, 0.9]]
    predictor = ConformalPredictor.fit(records)
    # Higher coverage (lower alpha) -> higher or equal threshold.
    t_90 = predictor.threshold(alpha=0.1)
    t_99 = predictor.threshold(alpha=0.01)
    assert 0.0 <= t_90 <= 1.0
    assert 0.0 <= t_99 <= 1.0
    assert t_99 >= t_90


def test_conformal_predictor_empty_records() -> None:
    predictor = ConformalPredictor.fit([])
    assert predictor.threshold(alpha=0.1) == 0.0


def test_conformal_predictor_coverage_guarantee() -> None:
    predictor = ConformalPredictor.fit([CalibrationRecord(confidence=0.5, correct=1.0)])
    assert predictor.coverage_guarantee(alpha=0.1) == 0.9


def test_conformal_predictor_invalid_alpha() -> None:
    predictor = ConformalPredictor.fit([CalibrationRecord(confidence=0.5, correct=1.0)])
    assert predictor.threshold(alpha=0.0) == 0.0
    assert predictor.threshold(alpha=1.0) == 0.0


# ── calibrate_uncertainty ─────────────────────────────────────────────────


def test_calibrate_uncertainty_never_deterministic() -> None:
    records = [CalibrationRecord(confidence=0.8, correct=1.0) for _ in range(5)]
    uncertainty, confidence = calibrate_uncertainty(
        raw_confidence=0.8,
        calibration_records=records,
        evidence_class=EvidenceClass.COMPUTATIONAL,
    )
    assert confidence.evidence_class != EvidenceClass.DETERMINISTIC
    assert uncertainty is not None


def test_calibrate_uncertainty_rejects_deterministic_class() -> None:
    try:
        calibrate_uncertainty(
            raw_confidence=0.8,
            calibration_records=[],
            evidence_class=EvidenceClass.DETERMINISTIC,
        )
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for DETERMINISTIC evidence class")


def test_calibrate_uncertainty_is_deterministic() -> None:
    records = [CalibrationRecord(confidence=0.8, correct=1.0) for _ in range(5)]
    u1, c1 = calibrate_uncertainty(0.8, records)
    u2, c2 = calibrate_uncertainty(0.8, records)
    assert u1 == u2
    assert c1 == c2


def test_calibrate_uncertainty_gap_sizes_epistemic() -> None:
    # Raw confidence well below threshold -> large epistemic gap.
    records = [CalibrationRecord(confidence=0.95, correct=1.0) for _ in range(10)]
    uncertainty, confidence = calibrate_uncertainty(
        raw_confidence=0.5, calibration_records=records, alpha=0.1
    )
    assert uncertainty.epistemic is not None and uncertainty.epistemic > 0.0


def test_calibrate_uncertainty_no_records_conservative() -> None:
    uncertainty, _ = calibrate_uncertainty(raw_confidence=0.9, calibration_records=[])
    # No calibration data -> conservative default epistemic of 0.5.
    assert uncertainty.epistemic is not None and uncertainty.epistemic == 0.5


def test_calibrate_uncertainty_values_in_unit_interval() -> None:
    records = [CalibrationRecord(confidence=c, correct=1.0) for c in [0.3, 0.7, 0.9]]
    uncertainty, confidence = calibrate_uncertainty(0.7, records)
    for comp in (
        uncertainty.aleatoric,
        uncertainty.epistemic,
        uncertainty.calibration_drift,
    ):
        assert comp is None or 0.0 <= comp <= 1.0
    assert 0.0 <= confidence.value <= 1.0


def test_calibrate_uncertainty_uncertainty_fields_set() -> None:
    records = [CalibrationRecord(confidence=0.8, correct=1.0) for _ in range(5)]
    uncertainty, _ = calibrate_uncertainty(0.8, records)
    assert uncertainty.model_form is None
    assert uncertainty.aleatoric is not None
    assert uncertainty.epistemic is not None


# ── calibrated_confidence_from_interpretation ─────────────────────────────


def test_calibrated_confidence_from_interpretation_passthrough() -> None:
    records = [CalibrationRecord(confidence=0.8, correct=1.0) for _ in range(5)]
    value, uncertainty = calibrated_confidence_from_interpretation(
        interpretation_confidence=0.8,
        uncertainty=None,
        calibration_records=records,
    )
    assert 0.0 <= value <= 1.0
    assert uncertainty is not None
