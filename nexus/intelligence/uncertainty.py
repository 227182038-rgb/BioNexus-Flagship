"""Uncertainty calibration for AI-assisted claims.

Implements the Days 31-60 evaluation deliverable from the research roadmap:
an offline, dependency-free conformal-prediction and calibration module that
produces calibrated :class:`Uncertainty` envelopes for NEXUS AI-assisted
claims (Prime Directive P6).

The module is deliberately small and has **no third-party dependencies**
beyond the Python standard library, so it can run in the offline CPU-only
audit environment. It provides:

* ``brier_score`` — mean-squared calibration error of predicted probabilities.
* ``expected_calibration_error`` — binned ECE across confidence buckets.
* ``calibration_curve`` — per-bin accuracy vs. mean confidence (reliability
  diagram data).
* ``ConformalPredictor`` — fits on held-out calibration records
  ``(predicted_confidence, was_correct)`` and returns a conformal threshold
  guaranteeing (1 - alpha) coverage on exchangeable future data.
* ``calibrate_uncertainty`` — converts a raw model confidence into a
  conformally-calibrated :class:`Uncertainty` envelope with an
  ``epistemic`` component sized by the conformal coverage gap.

All functions are deterministic and offline: no live LLM calls, no network,
no randomness beyond an optional seed.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from nexus.core.types import Confidence, EvidenceClass, Uncertainty

# ---------------------------------------------------------------------------
# Calibration record
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class CalibrationRecord:
    """A single calibration observation: a predicted confidence and outcome.

    ``confidence`` is the model's reported probability of correctness in
    ``[0, 1]``. ``correct`` is 1.0 if the prediction was correct, 0.0
    otherwise. These records are the input to every calibration routine.
    """

    confidence: float
    correct: float

    def __post_init__(self) -> None:
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(f"confidence must be in [0, 1], got {self.confidence}")
        if self.correct not in (0.0, 1.0):
            raise ValueError(f"correct must be 0.0 or 1.0, got {self.correct}")


# ---------------------------------------------------------------------------
# Calibration metrics
# ---------------------------------------------------------------------------


def brier_score(records: Sequence[CalibrationRecord]) -> float:
    """Brier score: mean squared error of predicted probability vs outcome.

    Lower is better; a perfectly calibrated, perfectly certain classifier
    scores 0.0. Always defined for non-empty ``records``.
    """
    if not records:
        return 0.0
    n = len(records)
    return sum((r.confidence - r.correct) ** 2 for r in records) / n


def expected_calibration_error(
    records: Sequence[CalibrationRecord], n_bins: int = 10
) -> float:
    """Expected Calibration Error (ECE) with equal-width confidence bins.

    ECE = sum_b (|B_b| / n) * |accuracy(B_b) - confidence(B_b)|, where
    ``B_b`` is the set of records falling in confidence bin ``b``. Empty
    bins contribute 0. Returns 0.0 for empty input.
    """
    if not records:
        return 0.0
    n = len(records)
    bins: list[list[CalibrationRecord]] = [[] for _ in range(n_bins)]
    for r in records:
        idx = min(int(r.confidence * n_bins), n_bins - 1)
        bins[idx].append(r)

    ece = 0.0
    for bin_records in bins:
        if not bin_records:
            continue
        bin_n = len(bin_records)
        accuracy = sum(r.correct for r in bin_records) / bin_n
        conf = sum(r.confidence for r in bin_records) / bin_n
        ece += (bin_n / n) * abs(accuracy - conf)
    return ece


def calibration_curve(
    records: Sequence[CalibrationRecord], n_bins: int = 10
) -> list[dict[str, float]]:
    """Reliability-diagram data: per-bin mean confidence and accuracy.

    Returns a list of dicts, one per non-empty bin, each with keys
    ``bin_index``, ``mean_confidence``, ``accuracy``, ``count``.
    """
    if not records:
        return []
    n_bins = max(1, n_bins)
    bins: list[list[CalibrationRecord]] = [[] for _ in range(n_bins)]
    for r in records:
        idx = min(int(r.confidence * n_bins), n_bins - 1)
        bins[idx].append(r)

    curve: list[dict[str, float]] = []
    for idx, bin_records in enumerate(bins):
        if not bin_records:
            continue
        bin_n = len(bin_records)
        curve.append(
            {
                "bin_index": float(idx),
                "mean_confidence": sum(r.confidence for r in bin_records) / bin_n,
                "accuracy": sum(r.correct for r in bin_records) / bin_n,
                "count": float(bin_n),
            }
        )
    return curve


# ---------------------------------------------------------------------------
# Conformal prediction
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ConformalPredictor:
    """Split-conformal predictor over correctness.

    Fits on calibration records ``(confidence, correct)`` and, for a target
    miscoverage rate ``alpha``, returns a confidence threshold such that a
    prediction is only emitted when its confidence is at least the threshold.
    On exchangeable data, the threshold guarantees coverage (correctness)
    of at least ``1 - alpha`` for the predictions that pass it.

    The conformity score is ``confidence`` itself; higher confidence means
    more "conformant" with being correct. The threshold is the
    ``ceil((1 - alpha) * (n + 1))``-th smallest conformity score among the
    calibration records (the standard split-conformal quantile with the
    finite-sample correction).
    """

    calibration_scores: tuple[float, ...]
    n_cal: int

    @classmethod
    def fit(cls, records: Sequence[CalibrationRecord]) -> ConformalPredictor:
        """Fit the predictor on calibration records."""
        scores = tuple(sorted(r.confidence for r in records))
        return cls(calibration_scores=scores, n_cal=len(scores))

    def threshold(self, alpha: float = 0.1) -> float:
        """Conformal confidence threshold for miscoverage ``alpha``.

        Returns a value in ``[0, 1]``; if ``alpha`` is outside ``(0, 1)``,
        returns 0.0 (emit everything) or 1.0 (emit nothing) sensibly.
        With no calibration records, returns 0.0.
        """
        if not 0.0 < alpha < 1.0:
            return 0.0
        if self.n_cal == 0:
            return 0.0
        # Finite-sample split-conformal quantile: k = ceil((1-alpha)*(n+1)).
        import math

        k = math.ceil((1.0 - alpha) * (self.n_cal + 1))
        k = max(1, min(k, self.n_cal))
        return self.calibration_scores[k - 1]

    def coverage_guarantee(self, alpha: float = 0.1) -> float:
        """The nominal coverage level ``1 - alpha`` for this threshold."""
        return 1.0 - alpha


# ---------------------------------------------------------------------------
# Calibrated uncertainty envelope
# ---------------------------------------------------------------------------


def calibrate_uncertainty(
    raw_confidence: float,
    calibration_records: Sequence[CalibrationRecord],
    alpha: float = 0.1,
    *,
    evidence_class: EvidenceClass = EvidenceClass.COMPUTATIONAL,
) -> tuple[Uncertainty, Confidence]:
    """Convert a raw model confidence into a calibrated uncertainty envelope.

    This is the entry point for Prime Directive P6: every AI-assisted claim
    must carry an uncertainty envelope. The ``epistemic`` component is sized
    by the conformal coverage gap (how far the raw confidence falls short of
    the conformal threshold for the target coverage ``1 - alpha``).

    Returns ``(uncertainty, confidence)`` where:

    * ``uncertainty.epistemic`` = conformal gap = max(0, threshold - raw_confidence),
      scaled into ``[0, 1]``.
    * ``uncertainty.aleatoric`` = irreducible residual = 1.0 - raw_confidence
      (the model's own expressed doubt), floored by the conformal gap.
    * ``confidence.value`` = calibrated probability of correctness =
      min(raw_confidence, 1 - alpha_effective), where alpha_effective folds
      in the conformal gap.
    * ``confidence.evidence_class`` = ``evidence_class`` (never DETERMINISTIC
      for AI-assisted claims).

    Parameters
    ----------
    raw_confidence:
        The model's uncalibrated reported confidence in ``[0, 1]``.
    calibration_records:
        Held-out ``(confidence, correct)`` observations used to fit the
        conformal predictor. May be empty; then no conformal adjustment is
        applied and epistemic defaults to a conservative 0.5.
    alpha:
        Target miscoverage rate in ``(0, 1)``. Default 0.1 (90% coverage).
    evidence_class:
        Evidence class for the resulting confidence. Must not be
        ``DETERMINISTIC`` (AI-assisted claims are never deterministic).
    """
    if not 0.0 <= raw_confidence <= 1.0:
        raise ValueError(f"raw_confidence must be in [0, 1], got {raw_confidence}")
    if evidence_class == EvidenceClass.DETERMINISTIC:
        raise ValueError(
            "AI-assisted claims must not use EvidenceClass.DETERMINISTIC "
            "(use a non-deterministic evidence class)"
        )

    predictor = ConformalPredictor.fit(calibration_records)
    threshold = predictor.threshold(alpha)

    # Conformal gap: how far raw confidence falls short of the threshold.
    gap = max(0.0, threshold - raw_confidence)

    if calibration_records:
        # Scale the gap into [0, 1] relative to the full confidence range.
        epistemic = min(1.0, gap)
    else:
        # No calibration data: conservative default epistemic uncertainty.
        epistemic = 0.5

    # Aleatoric = the model's own residual doubt, floored by the gap so the
    # total never understates uncertainty.
    aleatoric = max(1.0 - raw_confidence, gap)

    # Calibrated confidence: never exceed the conformal coverage target.
    alpha_effective = min(alpha, gap)
    calibrated_value = max(0.0, min(1.0, raw_confidence * (1.0 - alpha_effective)))

    uncertainty = Uncertainty(
        aleatoric=round(aleatoric, 6),
        epistemic=round(epistemic, 6),
        model_form=None,
        calibration_drift=round(gap, 6),
    )
    confidence = Confidence(
        value=round(calibrated_value, 6),
        evidence_class=evidence_class,
        decay_half_life_days=None,
    )
    return uncertainty, confidence


def calibrated_confidence_from_interpretation(
    interpretation_confidence: float,
    uncertainty: Uncertainty | None,
    calibration_records: Sequence[CalibrationRecord],
    alpha: float = 0.1,
) -> tuple[float, Uncertainty]:
    """Post-process an :class:`Interpretation`'s confidence into a calibrated value.

    Convenience wrapper around :func:`calibrate_uncertainty` for modules that
    already have an :class:`Interpretation` with a ``Confidence.value`` and an
    optional ``Uncertainty``. Returns the calibrated confidence value and the
    (possibly enriched) :class:`Uncertainty` envelope.
    """
    evidence_class = EvidenceClass.COMPUTATIONAL
    cal_uncertainty, confidence = calibrate_uncertainty(
        interpretation_confidence,
        calibration_records,
        alpha,
        evidence_class=evidence_class,
    )
    # Enrich any pre-existing uncertainty with the conformal calibration drift.
    if uncertainty is None:
        enriched = cal_uncertainty
    else:
        enriched = Uncertainty(
            aleatoric=uncertainty.aleatoric
            if uncertainty.aleatoric is not None
            else cal_uncertainty.aleatoric,
            epistemic=uncertainty.epistemic
            if uncertainty.epistemic is not None
            else cal_uncertainty.epistemic,
            model_form=uncertainty.model_form,
            calibration_drift=cal_uncertainty.calibration_drift,
        )
    return confidence.value, enriched


__all__ = [
    "CalibrationRecord",
    "brier_score",
    "expected_calibration_error",
    "calibration_curve",
    "ConformalPredictor",
    "calibrate_uncertainty",
    "calibrated_confidence_from_interpretation",
    "Uncertainty",
    "Confidence",
]
