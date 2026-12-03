import numpy as np
import polars as pl
import pytest

from ctk_android.analysis.design_effects import (
    controls_effects,
    controls_experiments,
    matched_replacement_effects,
    matched_replacement_summary,
    placebo_table,
)
from ctk_android.config import load_config
from ctk_android.enums import (
    Aggregation,
    ClientId,
    Column,
    DesignContrast,
    DesignContrastFamily,
    EvaluationPopulation,
    EvidenceClass,
    ExecutionMode,
    ExperimentName,
    ExposureCondition,
    FamilySetScope,
    Learner,
    TunedParameter,
)
from ctk_android.paths import Paths
from tests.architecture.source_index import REPO_ROOT

CONFIG = load_config(Paths(REPO_ROOT))
MODE = ExecutionMode.DESIGN_STUDIES
EXPERIMENTS = controls_experiments(CONFIG, MODE)
ALPHA = CONFIG.experiments.operating.primary_alpha
SEEDS = tuple(range(320, 330))
TRIALS = 200
MARGIN = CONFIG.statistics.thresholds.ctk_min_gain
ABSENT = 0.3
PEER = 0.5
PLACEBO = 0.305
TRIMMED = (0.29, 0.49)
MEDIAN = (0.29, 0.48)


def _hits(recall: float, seed: int, arm: int) -> int:
    wobble = ((seed * 11 + arm) % 7 - 3) * 0.004
    return round(np.clip(recall + wobble, 0.0, 1.0) * TRIALS)


def _rows(scale: float = 1.0) -> pl.DataFrame:
    arms = [
        (ExposureCondition.FAMILY_ABSENT_EVERYWHERE, None, ABSENT),
        (ExposureCondition.PEER_PRESENT, None, PEER),
        (ExposureCondition.PLACEBO, None, PLACEBO),
        (ExposureCondition.FAMILY_ABSENT_EVERYWHERE, Aggregation.TRIMMED_MEAN, TRIMMED[0]),
        (ExposureCondition.PEER_PRESENT, Aggregation.TRIMMED_MEAN, TRIMMED[1]),
        (ExposureCondition.FAMILY_ABSENT_EVERYWHERE, Aggregation.COORDINATE_MEDIAN, MEDIAN[0]),
        (ExposureCondition.PEER_PRESENT, Aggregation.COORDINATE_MEDIAN, MEDIAN[1]),
    ]
    rows: list[dict[Column, object]] = []
    for experiment in EXPERIMENTS:
        for seed in SEEDS:
            for family in ("f-one", "f-two"):
                for index, (condition, rule, recall) in enumerate(arms):
                    for population in (
                        EvaluationPopulation.FEDERATION_WIDE,
                        EvaluationPopulation.OWN_DOMAIN,
                    ):
                        rows.append(
                            {
                                Column.EXPERIMENT: experiment,
                                Column.SEED: seed,
                                Column.SALT: 0,
                                Column.CLIENT: ClientId.ANZHI,
                                Column.FAMILY: family,
                                Column.LEARNER: Learner.FEDAVG,
                                Column.CONDITION: condition,
                                Column.DOSE: None,
                                Column.PARAMETER: None
                                if rule is None
                                else TunedParameter.AGGREGATION,
                                Column.TUNING_VALUE: None if rule is None else float(rule),
                                Column.ALPHA: ALPHA,
                                Column.POPULATION: population,
                                Column.HITS: _hits(recall * scale, seed, index),
                                Column.TRIALS: TRIALS,
                            }
                        )
    return pl.DataFrame(
        rows,
        schema_overrides={
            Column.DOSE: pl.Int64,
            Column.PARAMETER: pl.String,
            Column.TUNING_VALUE: pl.Float64,
        },
    )


EFFECTS = controls_effects(_rows(), CONFIG, EXPERIMENTS)


def _row(contrast: DesignContrast, scope: FamilySetScope = FamilySetScope.POOLED):
    return next(
        row
        for row in EFFECTS.rows
        if row.contrast is contrast
        and row.scope is scope
        and row.population is EvaluationPopulation.FEDERATION_WIDE
    )


def test_experiments_are_the_two_family_set_variants() -> None:
    assert set(EXPERIMENTS) == {
        ExperimentName.PLACEBO_ROBUST_PRIMARY,
        ExperimentName.PLACEBO_ROBUST_REPLICATION,
    }


def test_estimands_are_seed_paired_arm_differences() -> None:
    assert _row(DesignContrast.CTK_MEAN).mean == pytest.approx(PEER - ABSENT, abs=0.02)
    assert _row(DesignContrast.PLACEBO_EFFECT).mean == pytest.approx(PLACEBO - ABSENT, abs=0.02)
    assert _row(DesignContrast.CTK_MINUS_PLACEBO).mean == pytest.approx(PEER - PLACEBO, abs=0.02)
    assert _row(DesignContrast.CTK_TRIMMED).mean == pytest.approx(TRIMMED[1] - TRIMMED[0], abs=0.02)
    assert _row(DesignContrast.CTK_MEDIAN).mean == pytest.approx(MEDIAN[1] - MEDIAN[0], abs=0.02)
    assert _row(DesignContrast.TRIMMED_MINUS_MEAN).mean == pytest.approx(
        (TRIMMED[1] - TRIMMED[0]) - (PEER - ABSENT), abs=0.02
    )
    assert _row(DesignContrast.MEDIAN_MINUS_MEAN).seed_count == len(SEEDS)


def test_placebo_specificity_uses_the_equivalence_band_and_the_margin_test() -> None:
    placebo = _row(DesignContrast.PLACEBO_EFFECT)
    assert placebo.contrast_family is DesignContrastFamily.PLACEBO
    assert placebo.ci_low is not None
    assert placebo.ci_low >= -MARGIN
    assert placebo.ci_high is not None
    assert placebo.ci_high <= MARGIN
    beyond = _row(DesignContrast.CTK_MINUS_PLACEBO)
    assert beyond.ci_low is not None
    assert beyond.ci_low > MARGIN
    assert beyond.null_reference == MARGIN


def test_robust_aggregation_is_holm_adjusted_across_the_two_aggregators_only() -> None:
    trimmed, median = (_row(DesignContrast.CTK_TRIMMED), _row(DesignContrast.CTK_MEDIAN))
    assert trimmed.p_holm is not None
    assert median.p_holm is not None
    assert trimmed.p_holm >= trimmed.p_value
    assert _row(DesignContrast.CTK_MEAN).p_holm is None
    assert _row(DesignContrast.PLACEBO_EFFECT).p_holm is None
    for contrast in (DesignContrast.TRIMMED_MINUS_MEAN, DesignContrast.MEDIAN_MINUS_MEAN):
        assert _row(contrast).null_reference == -MARGIN
        assert _row(contrast).p_holm is not None


def test_placebo_pairs_are_sorted_by_run_and_family() -> None:
    frame = pl.DataFrame(
        {
            Column.EXPERIMENT: ["b", "a", "a"],
            Column.SEED: [1, 2, 1],
            Column.FAMILY: ["x", "x", "z"],
        }
    )
    ordered = placebo_table(frame)
    assert ordered[Column.FAMILY].to_list() == ["z", "x", "x"]
    assert placebo_table(pl.DataFrame()).height == 0


def test_matched_replacement_effect_is_a_paired_exposure_difference() -> None:
    names = (
        ExperimentName.MATCHED_REPLACEMENT_PRIMARY,
        ExperimentName.MATCHED_REPLACEMENT_REPLICATION,
    )
    source = _rows().with_columns(
        pl.col(Column.EXPERIMENT)
        .replace_strict(dict(zip(EXPERIMENTS, names, strict=True)))
        .cast(pl.String)
    )
    effects = matched_replacement_effects(source, CONFIG, names)
    assert effects.height > 0
    assert set(effects[Column.EVIDENCE_CLASS]) == {EvidenceClass.POST_HOC_DIAGNOSTIC}
    assert effects[Column.DIFFERENCE].mean() == pytest.approx(PEER - ABSENT, abs=0.02)
    summary = matched_replacement_summary(effects, CONFIG)
    assert summary.height > 0
    assert set(summary[Column.EVIDENCE_CLASS]) == {EvidenceClass.POST_HOC_DIAGNOSTIC}
    assert summary[Column.MEAN].mean() == pytest.approx(effects[Column.DIFFERENCE].mean(), abs=0.02)
    assert matched_replacement_summary(pl.DataFrame(), CONFIG).is_empty()


def test_matched_summary_keeps_family_sets_separate_and_counts_paired_seeds() -> None:
    differences = pl.DataFrame(
        {
            Column.SCOPE: [FamilySetScope.PRIMARY_SET] * 3 + [FamilySetScope.REPLICATION_SET] * 3,
            Column.POPULATION: [EvaluationPopulation.FEDERATION_WIDE] * 6,
            Column.ALPHA: [0.05] * 6,
            Column.SEED: [320, 321, 322] * 2,
            Column.DIFFERENCE: [0.1, 0.2, 0.3, -0.3, -0.2, -0.1],
        }
    )
    summary = matched_replacement_summary(differences, CONFIG)
    primary = summary.filter(pl.col(Column.SCOPE) == FamilySetScope.PRIMARY_SET)
    replication = summary.filter(pl.col(Column.SCOPE) == FamilySetScope.REPLICATION_SET)
    assert primary[Column.SEED_COUNT].item() == replication[Column.SEED_COUNT].item() == 3
    assert primary[Column.MEAN].item() == pytest.approx(0.2)
    assert replication[Column.MEAN].item() == pytest.approx(-0.2)


def test_matched_replacement_effect_rejects_missing_paired_arm() -> None:
    names = (
        ExperimentName.MATCHED_REPLACEMENT_PRIMARY,
        ExperimentName.MATCHED_REPLACEMENT_REPLICATION,
    )
    source = _rows().with_columns(
        pl.col(Column.EXPERIMENT)
        .replace_strict(dict(zip(EXPERIMENTS, names, strict=True)))
        .cast(pl.String)
    )
    missing = (
        (pl.col(Column.EXPERIMENT) == names[0])
        & (pl.col(Column.SEED) == SEEDS[0])
        & (pl.col(Column.CONDITION) == ExposureCondition.PEER_PRESENT)
    )
    incomplete = source.filter(~missing)
    with pytest.raises(ValueError, match="requires both arms"):
        matched_replacement_effects(incomplete, CONFIG, names)


def test_matched_replacement_effect_rejects_missing_family_cell() -> None:
    names = (
        ExperimentName.MATCHED_REPLACEMENT_PRIMARY,
        ExperimentName.MATCHED_REPLACEMENT_REPLICATION,
    )
    source = _rows().with_columns(
        pl.col(Column.EXPERIMENT)
        .replace_strict(dict(zip(EXPERIMENTS, names, strict=True)))
        .cast(pl.String)
    )
    missing = (
        (pl.col(Column.EXPERIMENT) == names[0])
        & (pl.col(Column.SEED) == SEEDS[0])
        & (pl.col(Column.CONDITION) == ExposureCondition.PEER_PRESENT)
        & (pl.col(Column.FAMILY) == "f-one")
    )
    incomplete = source.filter(~missing)
    with pytest.raises(ValueError, match="requires both arms"):
        matched_replacement_effects(incomplete, CONFIG, names)
