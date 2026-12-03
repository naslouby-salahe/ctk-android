from pathlib import Path
from typing import cast

import numpy as np
import polars as pl

from ctk_android.config import load_config
from ctk_android.enums import (
    ClientId,
    Column,
    ExposureCondition,
    Learner,
    OperatingPointStatus,
    SplitRole,
    TemporalClientId,
)
from ctk_android.experiment import design, evaluation
from ctk_android.paths import Paths
from ctk_android.types import (
    ArmKey,
    ArmScores,
    ClientIdentifier,
    ClientPools,
    StudyData,
    TargetPair,
)
from tests.architecture.source_index import REPO_ROOT
from tests.unit.synthetic import synthetic_study, synthetic_targets

OPERATING = load_config(Paths(REPO_ROOT)).experiments.operating
STUDY = synthetic_study()
TARGETS = synthetic_targets()
MASKS = design.family_masks(STUDY, ("alpha", "beta"))
ATTRIBUTES = evaluation.row_attributes(STUDY, MASKS)
POOLS = evaluation.build_pools(ATTRIBUTES, TARGETS)
ARM = ArmKey(learner=Learner.CENTRAL, condition=ExposureCondition.PEER_PRESENT, dose=None)


def _scores(seed: int) -> dict[ClientIdentifier, np.ndarray]:
    rng = np.random.default_rng(seed)
    return {client: rng.normal(size=rows.size) for client, rows in POOLS.items()}


def test_pools_contain_hidden_family_calibration_rows_but_evaluation_never_uses_them() -> None:
    roles = ATTRIBUTES.roles
    pooled_hidden_calibration = [
        rows[MASKS["alpha"][rows] & (roles[rows] == SplitRole.CALIBRATION)].size
        for rows in POOLS.values()
    ]
    assert max(pooled_hidden_calibration) > 0
    result = evaluation.evaluate_arm(ARM, _scores(0), POOLS, ATTRIBUTES, TARGETS, OPERATING)
    assert (roles[result.hidden_rows] == SplitRole.TEST).all()
    assert result.hidden_rows.size > 0


def test_thresholds_depend_only_on_benign_calibration_scores() -> None:
    base = _scores(1)
    altered = {client: scores.copy() for client, scores in base.items()}
    for client, rows in POOLS.items():
        malware_calibration = (
            (ATTRIBUTES.roles[rows] == SplitRole.CALIBRATION)
            & (ATTRIBUTES.labels[rows] == 1)
            & (ATTRIBUTES.clients[rows] == client)
        )
        altered[client][malware_calibration] += 100.0
    first = evaluation.evaluate_arm(ARM, base, POOLS, ATTRIBUTES, TARGETS, OPERATING)
    second = evaluation.evaluate_arm(ARM, altered, POOLS, ATTRIBUTES, TARGETS, OPERATING)
    assert (
        first.operating[Column.THRESHOLD].to_list() == second.operating[Column.THRESHOLD].to_list()
    )


def test_calibration_and_test_discrimination_are_reported_separately() -> None:
    result = evaluation.evaluate_arm(ARM, _scores(2), POOLS, ATTRIBUTES, TARGETS, OPERATING)
    splits = set(result.discrimination[Column.SPLIT].to_list())
    assert splits == {SplitRole.TEST, SplitRole.CALIBRATION}


def test_evaluation_handles_merged_market_and_original_clients() -> None:
    table = STUDY.table.with_columns(
        pl.when(pl.col(Column.CLIENT) == ClientId.PLAY_LATE)
        .then(pl.lit(TemporalClientId.GOOGLE_PLAY))
        .otherwise(pl.col(Column.CLIENT).cast(pl.String))
        .alias(Column.CLIENT)
    )
    study = StudyData(table=table, features=STUDY.features)
    masks = design.family_masks(study, ("alpha", "beta"))
    attributes = evaluation.row_attributes(study, masks)
    targets = (
        TargetPair(client=TemporalClientId.GOOGLE_PLAY, family="alpha"),
        TargetPair(client=ClientId.APPCHINA, family="beta"),
    )
    pools = evaluation.build_pools(attributes, targets)
    scores = {client: np.linspace(-1.0, 1.0, rows.size) for client, rows in pools.items()}
    result = evaluation.evaluate_arm(ARM, scores, pools, attributes, targets, OPERATING)
    assert TemporalClientId.GOOGLE_PLAY in result.operating[Column.CLIENT].to_list()
    assert TemporalClientId.GOOGLE_PLAY in result.clients[Column.CLIENT].to_list()
    assert TemporalClientId.GOOGLE_PLAY in result.families[Column.CLIENT].to_list()
    assert set(result.discrimination[Column.CLIENT]) == set(pools)


def test_a_tail_target_without_calibration_support_is_labelled_insufficient() -> None:
    result = evaluation.evaluate_arm(ARM, _scores(3), POOLS, ATTRIBUTES, TARGETS, OPERATING)
    statuses = result.operating.filter(pl.col(Column.ALPHA) == min(OPERATING.alphas))[
        Column.OPERATING_STATUS
    ]
    assert set(statuses.to_list()) == {OperatingPointStatus.INSUFFICIENT_EVIDENCE}


def testfirst_occurrence_counts_each_feature_identity_once() -> None:
    ids = np.array([5, 5, 7, 5, 7, 9])
    mask = np.array([True, True, True, False, True, True])
    first = evaluation.first_occurrence(mask, ids)
    assert first.tolist() == [True, False, True, False, False, True]


def test_unique_counts_never_exceed_raw_counts() -> None:
    result = evaluation.evaluate_arm(ARM, _scores(0), POOLS, ATTRIBUTES, TARGETS, OPERATING)
    families = result.families
    assert (families[Column.UNIQUE_TRIALS] <= families[Column.TRIALS]).all()
    assert (families[Column.UNIQUE_HITS] <= families[Column.UNIQUE_TRIALS]).all()


def test_score_table_preserves_original_client_enum() -> None:
    table = evaluation.score_table(POOLS, _scores(0))
    assert table.schema[Column.TARGET_CLIENT] == pl.Enum([client.value for client in ClientId])


def test_score_table_preserves_float64_calibration_values() -> None:
    client = ClientId.ANZHI
    values = np.array([0.1, np.nextafter(0.1, 1.0), 0.7], dtype=np.float64)
    pools: ClientPools = {client: np.arange(values.size)}
    table = evaluation.score_table(pools, {client: values})
    assert table.schema[Column.SCORE] == pl.Float64
    assert np.array_equal(table[Column.SCORE].to_numpy(), values)
    assert np.quantile(table[Column.SCORE].to_numpy(), 0.5, method="higher") == np.quantile(
        values, 0.5, method="higher"
    )


def test_score_table_keeps_float32_without_unnecessary_widening() -> None:
    client = ClientId.ANZHI
    values = np.array([0.1, 0.3], dtype=np.float32)
    table = evaluation.score_table(
        {client: np.arange(values.size)}, cast(ArmScores, {client: values})
    )
    assert table.schema[Column.SCORE] == pl.Float32
    assert np.array_equal(table[Column.SCORE].to_numpy(), values)


def test_serialized_blend_reproduces_its_calibration_threshold(tmp_path: Path) -> None:
    client = ClientId.ANZHI
    local = np.array([-2.3, -0.17, 0.93, 2.8], dtype=np.float64)
    shared = np.array([-1.2, 0.13, 1.07, 3.3], dtype=np.float64)
    scores = evaluation.blend_scores({client: local}, {client: shared}, 0.5)
    table = evaluation.score_table({client: np.arange(local.size)}, scores)
    file = tmp_path / "scores.parquet"
    table.write_parquet(file)
    restored = pl.read_parquet(file)[Column.SCORE].to_numpy()
    assert np.array_equal(restored, scores[client])
    assert np.quantile(restored, 0.75, method="higher") == np.quantile(
        scores[client], 0.75, method="higher"
    )


def test_blend_extreme_logits_remain_finite_without_overflow() -> None:
    client = ClientId.ANZHI
    local = np.array([-1000.0, 0.0, 1000.0])
    shared = local[::-1]
    with np.errstate(over="raise", invalid="raise"):
        result = evaluation.blend_scores({client: local}, {client: shared}, 0.75)[client]
    np.testing.assert_allclose(result, [0.25, 0.5, 0.75])


def test_score_table_uses_highest_precision_across_clients() -> None:
    first = np.array([0.1], dtype=np.float32)
    second = np.array([np.nextafter(0.1, 1.0)], dtype=np.float64)
    pools: ClientPools = {ClientId.ANZHI: np.array([0]), ClientId.APPCHINA: np.array([1])}
    scores = cast(ArmScores, {ClientId.ANZHI: first, ClientId.APPCHINA: second})
    table = evaluation.score_table(pools, scores)
    assert table.schema[Column.SCORE] == pl.Float64
    assert table[Column.SCORE].to_list() == [float(first[0]), float(second[0])]


def test_rank_max_ranks_each_model_against_the_client_benign_calibration() -> None:
    pools = evaluation.build_pools(ATTRIBUTES, ())
    first = {client: np.linspace(0.0, 1.0, rows.size) for client, rows in pools.items()}
    second = {client: values**3 for client, values in first.items()}
    combined = evaluation.rank_max_scores(first, second, pools, ATTRIBUTES)
    alone = evaluation.rank_max_scores(first, first, pools, ATTRIBUTES)
    for client, values in combined.items():
        assert np.array_equal(values, alone[client])
        assert np.array_equal(np.argsort(values, kind="stable"), np.arange(values.size))
        assert values.min() >= 0.0
        assert values.max() < 1.0
