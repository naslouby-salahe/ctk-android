import numpy as np
import polars as pl
import pytest

from ctk_android.analysis import evidence_statistics
from ctk_android.config import load_config
from ctk_android.enums import (
    ClientId,
    Column,
    Estimand,
    EvaluationPopulation,
    ExecutionMode,
    ExperimentName,
    ExposureCondition,
    Learner,
    Metric,
    TunedParameter,
)
from ctk_android.paths import Paths
from tests.architecture.source_index import REPO_ROOT

CONFIG = load_config(Paths(REPO_ROOT))
ALPHA = CONFIG.experiments.operating.primary_alpha
SEEDS = (100, 101, 102)


def _summary_row(
    experiment: ExperimentName,
    seed: int,
    learner: Learner,
    condition: ExposureCondition,
    value: float,
) -> dict[Column, object]:
    return {
        Column.MODE: ExecutionMode.CONFIRMATORY,
        Column.EXPERIMENT: experiment,
        Column.SEED: seed,
        Column.SALT: 0,
        Column.LEARNER: learner,
        Column.CONDITION: condition,
        Column.DOSE: None,
        Column.PARAMETER: None,
        Column.TUNING_VALUE: None,
        Column.ALPHA: ALPHA,
        Column.METRIC: Metric.FEDERATION_UNSEEN_RECALL,
        Column.VALUE: value,
    }


def _summary(experiment: ExperimentName, peer: float) -> pl.DataFrame:
    arms = {
        (Learner.LOCAL, ExposureCondition.PEER_PRESENT): 0.10,
        (Learner.CENTRAL, ExposureCondition.FULL_EXPOSURE): 0.90,
        (Learner.FEDAVG, ExposureCondition.PEER_PRESENT): peer,
        (Learner.FEDAVG, ExposureCondition.FAMILY_ABSENT_EVERYWHERE): 0.30,
    }
    rows = [
        _summary_row(experiment, seed, learner, condition, value)
        for seed in SEEDS
        for (learner, condition), value in arms.items()
    ]
    return pl.DataFrame(
        rows,
        schema_overrides={
            Column.DOSE: pl.Int64,
            Column.PARAMETER: pl.String,
            Column.TUNING_VALUE: pl.Float64,
        },
    )


def _mean(table: pl.DataFrame, **match: object) -> float:
    return table.filter(*(pl.col(key) == value for key, value in match.items()))[
        Column.MEAN_DIFFERENCE
    ].item()


def test_replay_verification_accepts_equal_values_and_rejects_drift() -> None:
    stored = _summary(ExperimentName.CONTROLLED_EXPOSURE, 0.50)
    evidence_statistics.verify_recomputation(stored, stored)
    drifted = stored.with_columns(pl.col(Column.VALUE) + 1e-6)
    with pytest.raises(ValueError):
        evidence_statistics.verify_recomputation(drifted, stored)
    truncated = stored.head(1)
    with pytest.raises(ValueError):
        evidence_statistics.verify_recomputation(truncated, stored)


def test_decompositions_report_only_difference_estimands() -> None:
    table = evidence_statistics.decompositions(_summary(ExperimentName.CONTROLLED_EXPOSURE, 0.50))
    assert set(table[Column.ESTIMAND]) == set(evidence_statistics.gain_estimands())
    effects = evidence_statistics.effects(table, CONFIG)
    assert _mean(effects, estimand=Estimand.CTK_GAIN) == pytest.approx(0.20)
    assert _mean(effects, estimand=Estimand.POOLING_GAIN) == pytest.approx(0.20)
    assert _mean(effects, estimand=Estimand.TOTAL_GAIN) == pytest.approx(0.40)


def test_experiment_contrasts_pair_seeds_against_the_named_reference() -> None:
    summary = pl.concat(
        [
            _summary(ExperimentName.CONTROLLED_EXPOSURE, 0.50),
            _summary(ExperimentName.PARTITION_OUTCOME_INDEPENDENT, 0.55),
        ]
    )
    reference = pl.DataFrame(
        {
            Column.MODE: [ExecutionMode.CONFIRMATORY],
            Column.EXPERIMENT: [ExperimentName.PARTITION_OUTCOME_INDEPENDENT],
            Column.BASELINE: [ExperimentName.CONTROLLED_EXPOSURE],
        }
    )
    table = evidence_statistics.experiment_contrasts(
        evidence_statistics.decompositions(summary), reference, CONFIG
    )
    assert _mean(table, estimand=Estimand.CTK_GAIN) == pytest.approx(0.05)
    assert _mean(table, estimand=Estimand.POOLING_GAIN) == pytest.approx(0.0)


def test_learner_contrasts_are_paired_differences_at_peer_present() -> None:
    table = evidence_statistics.learner_contrasts(
        _summary(ExperimentName.CONTROLLED_EXPOSURE, 0.50), CONFIG
    )
    assert _mean(table, learner=Learner.FEDAVG, baseline=Learner.LOCAL) == pytest.approx(0.40)


def _family_rows(family: str, condition: ExposureCondition, hits: int) -> dict[Column, object]:
    return {
        Column.MODE: ExecutionMode.CONFIRMATORY,
        Column.EXPERIMENT: ExperimentName.CONTROLLED_EXPOSURE,
        Column.SEED: 100,
        Column.SALT: 0,
        Column.LEARNER: Learner.FEDAVG,
        Column.CONDITION: condition,
        Column.DOSE: None,
        Column.PARAMETER: None,
        Column.CLIENT: ClientId.ANZHI,
        Column.ALPHA: ALPHA,
        Column.POPULATION: EvaluationPopulation.FEDERATION_WIDE,
        Column.FAMILY: family,
        Column.HITS: hits,
        Column.TRIALS: 10,
    }


def _families() -> pl.DataFrame:
    return pl.DataFrame(
        [
            _family_rows("large", ExposureCondition.PEER_PRESENT, 5),
            _family_rows("large", ExposureCondition.FAMILY_ABSENT_EVERYWHERE, 5),
            _family_rows("small", ExposureCondition.PEER_PRESENT, 8),
            _family_rows("small", ExposureCondition.FAMILY_ABSENT_EVERYWHERE, 2),
        ],
        schema_overrides={Column.DOSE: pl.Int64, Column.PARAMETER: pl.String},
    )


def test_family_removal_recomputes_micro_gain_without_the_named_family() -> None:
    table = evidence_statistics.family_removal(_families(), CONFIG)
    pooled = table.filter(pl.col(Column.REMOVED_FAMILY).is_null())
    assert pooled[Column.MEAN_DIFFERENCE].item() == pytest.approx(0.30)
    assert _mean(table, removed_family="large") == pytest.approx(0.60)
    assert _mean(table, removed_family="small") == pytest.approx(0.0)


def test_denominators_count_applications_families_and_eligible_pairs() -> None:
    clients = _families().filter(pl.col(Column.FAMILY) == "large")
    table = evidence_statistics.denominators(clients, _families())
    row = table.filter(pl.col(Column.CONDITION) == ExposureCondition.PEER_PRESENT)
    assert row[Column.TRIALS].item() == 10
    assert row[Column.FAMILIES].item() == 2
    assert row[Column.ELIGIBLE_PAIRS].item() == 2


def _focal_inputs() -> tuple[pl.DataFrame, pl.DataFrame]:
    pairs = ((ClientId.ANZHI, "first"), (ClientId.ANZHI, "second"), (ClientId.APPCHINA, "third"))
    joint = {
        ExposureCondition.PEER_PRESENT: (8, 6, 9),
        ExposureCondition.FAMILY_ABSENT_EVERYWHERE: (2, 1, 3),
    }
    focal = (4, 5, 5)
    rows: list[dict[Column, object]] = []
    targets: list[dict[Column, object]] = []
    for seed in SEEDS:
        for index, (client, family) in enumerate(pairs):
            base = {
                Column.MODE: ExecutionMode.CONFIRMATORY,
                Column.EXPERIMENT: ExperimentName.FOCAL_FAMILY_ABSENCE,
                Column.SEED: seed,
                Column.SALT: 0,
                Column.CLIENT: client,
                Column.FAMILY: family,
            }
            targets.append({**base, Column.TUNING_VALUE: float(index)})
            counted = {
                **base,
                Column.LEARNER: Learner.FEDAVG,
                Column.DOSE: None,
                Column.ALPHA: ALPHA,
                Column.POPULATION: EvaluationPopulation.FEDERATION_WIDE,
                Column.TRIALS: 10,
            }
            rows.extend(
                {
                    **counted,
                    Column.CONDITION: condition,
                    Column.PARAMETER: None,
                    Column.TUNING_VALUE: None,
                    Column.HITS: hits[index],
                }
                for condition, hits in joint.items()
            )
            rows.extend(
                {
                    **counted,
                    Column.CONDITION: ExposureCondition.FOCAL_FAMILY_ABSENT,
                    Column.PARAMETER: TunedParameter.FOCAL_TARGET,
                    Column.TUNING_VALUE: float(removed),
                    Column.HITS: focal[index] if removed == index else 0,
                }
                for removed in range(len(pairs))
            )
    families = pl.DataFrame(
        rows, schema_overrides={Column.DOSE: pl.Int64, Column.PARAMETER: pl.String}
    )
    return families, pl.DataFrame(targets)


def test_focal_contrasts_use_only_the_arm_that_removed_that_family() -> None:
    families, targets = _focal_inputs()
    table = evidence_statistics.focal_effects(families, targets, 1, CONFIG)
    pooled = table.filter(pl.col(Column.FAMILY).is_null())
    assert _mean(pooled, estimand=Estimand.FOCAL_CTK_GAIN) == pytest.approx(0.325)
    assert _mean(pooled, estimand=Estimand.CTK_GAIN) == pytest.approx(0.575)
    assert _mean(pooled, estimand=Estimand.OTHER_REMOVAL_GAIN) == pytest.approx(0.25)
    assert _mean(table, family="first", estimand=Estimand.FOCAL_CTK_GAIN) == pytest.approx(0.4)
    levels = evidence_statistics.focal_levels(families, targets, 1, CONFIG).filter(
        pl.col(Column.FAMILY).is_null()
    )
    assert _mean(levels, condition=ExposureCondition.FOCAL_FAMILY_ABSENT) == pytest.approx(0.475)


def test_effects_are_empty_when_no_experiment_has_a_local_baseline() -> None:
    without_local = _summary(ExperimentName.CONTROLLED_EXPOSURE, 0.50).filter(
        pl.col(Column.LEARNER) != Learner.LOCAL
    )
    table = evidence_statistics.decompositions(without_local)
    assert evidence_statistics.effects(table, CONFIG).is_empty()
    reference = pl.DataFrame(
        {
            Column.MODE: [ExecutionMode.CONFIRMATORY],
            Column.EXPERIMENT: [ExperimentName.PARTITION_OUTCOME_INDEPENDENT],
            Column.BASELINE: [ExperimentName.CONTROLLED_EXPOSURE],
        }
    )
    assert evidence_statistics.experiment_contrasts(table, reference, CONFIG).is_empty()
    assert evidence_statistics.inference(table, CONFIG).is_empty()


def _many_client_inputs() -> tuple[pl.DataFrame, pl.DataFrame]:
    clients = (ClientId.ANZHI, ClientId.APPCHINA, ClientId.PLAY_EARLY, ClientId.PLAY_LATE)
    rows: list[dict[Column, object]] = []
    targets: list[dict[Column, object]] = []
    trials = (7, 11, 13, 17)
    draws = np.random.default_rng(0)
    for seed in range(100, 110):
        for index, client in enumerate(clients):
            base = {
                Column.MODE: ExecutionMode.CONFIRMATORY,
                Column.EXPERIMENT: ExperimentName.FOCAL_FAMILY_ABSENCE,
                Column.SEED: seed,
                Column.SALT: 0,
                Column.CLIENT: client,
                Column.FAMILY: f"family-{index}",
            }
            targets.append({**base, Column.TUNING_VALUE: float(index)})
            counted = {
                **base,
                Column.LEARNER: Learner.FEDAVG,
                Column.DOSE: None,
                Column.ALPHA: ALPHA,
                Column.POPULATION: EvaluationPopulation.FEDERATION_WIDE,
                Column.TRIALS: trials[index],
            }
            for condition, parameter, tuning in (
                (ExposureCondition.PEER_PRESENT, None, None),
                (ExposureCondition.FAMILY_ABSENT_EVERYWHERE, None, None),
                (ExposureCondition.FOCAL_FAMILY_ABSENT, TunedParameter.FOCAL_TARGET, index),
            ):
                rows.append(
                    {
                        **counted,
                        Column.CONDITION: condition,
                        Column.PARAMETER: parameter,
                        Column.TUNING_VALUE: None if tuning is None else float(tuning),
                        Column.HITS: draws.integers(trials[index]).item(),
                    }
                )
    families = pl.DataFrame(
        rows,
        schema_overrides={
            Column.DOSE: pl.Int64,
            Column.PARAMETER: pl.String,
            Column.TUNING_VALUE: pl.Float64,
        },
    )
    return families, pl.DataFrame(targets)


def test_focal_tables_do_not_depend_on_row_order() -> None:
    families, targets = _many_client_inputs()
    expected = evidence_statistics.focal_effects(families, targets, 1, CONFIG)
    expected_levels = evidence_statistics.focal_levels(families, targets, 1, CONFIG)
    for seed in range(40):
        shuffled = families.sample(fraction=1.0, shuffle=True, seed=seed)
        assert evidence_statistics.focal_effects(shuffled, targets, 1, CONFIG).equals(expected)
        assert evidence_statistics.focal_levels(shuffled, targets, 1, CONFIG).equals(
            expected_levels
        )
