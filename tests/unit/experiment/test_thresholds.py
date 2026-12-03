import numpy as np

from ctk_android.enums import OperatingPointStatus
from ctk_android.experiment.evaluation import calibrate

MIN_EXCEEDANCES = 10
ALPHA = 0.05
SAMPLES = 2000


def test_threshold_is_the_benign_calibration_quantile() -> None:
    scores = np.random.default_rng(0).normal(size=SAMPLES)
    point = calibrate(scores, ALPHA, MIN_EXCEEDANCES)
    assert (scores > point.threshold).mean() <= ALPHA
    assert point.status is OperatingPointStatus.VALID
    assert point.calibration_benign == SAMPLES
    assert point.calibration_exceedances == (scores > point.threshold).sum()
    assert point.calibration_ties == (scores == point.threshold).sum()


def test_tail_target_without_resolution_is_insufficient_evidence() -> None:
    scores = np.random.default_rng(0).normal(size=200)
    assert (
        calibrate(scores, 0.01, MIN_EXCEEDANCES).status
        is OperatingPointStatus.INSUFFICIENT_EVIDENCE
    )


def test_empty_calibration_is_insufficient_evidence() -> None:
    point = calibrate(np.empty(0), ALPHA, MIN_EXCEEDANCES)
    assert point.status is OperatingPointStatus.INSUFFICIENT_EVIDENCE
    assert point.calibration_exceedances == point.calibration_ties == 0


def test_tied_calibration_scores_report_both_sides_of_threshold() -> None:
    scores = np.r_[np.zeros(90), np.ones(10)]
    point = calibrate(scores, ALPHA, 1)
    assert point.threshold == 1.0
    assert point.calibration_exceedances == 0
    assert point.calibration_ties == 10
    assert point.status is OperatingPointStatus.VALID
