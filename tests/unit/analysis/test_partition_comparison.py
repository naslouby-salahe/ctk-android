from pathlib import Path
from types import SimpleNamespace

import polars as pl
import pytest

from ctk_android.data.cache import fingerprint_table
from ctk_android.enums import (
    ClientId,
    Column,
    DiagnosticColumn,
    EvaluationPopulation,
    ExposureCondition,
    Learner,
    OperatingPointStatus,
    PartitionComparisonStatus,
    Representation,
    SplitRole,
)
from ctk_android.reporting.partition_comparison import compare_partitions, comparison_arms
from ctk_android.types import (
    RandomSeed,
    ScoredRun,
    ScoreFiles,
    TargetPair,
    TemporalReferenceIdentity,
)

TARGET = TargetPair(client=ClientId.ANZHI, family="family-a")


def _run(roles: list[SplitRole], peer_scores: list[float]) -> ScoredRun:
    study = pl.DataFrame(
        {
            Column.ROW: [0, 1, 2],
            Column.SHA256: ["a", "b", "c"],
            Column.CLIENT: [ClientId.ANZHI, ClientId.APPCHINA, ClientId.ANZHI],
            Column.LABEL: [1, 1, 1],
            Column.FAMILY: ["family-a"] * 3,
            Column.ROLE: roles,
        }
    )
    scores: ScoreFiles = {}
    thresholds: list[dict[str, object]] = []
    metrics: list[dict[str, object]] = []
    for arm in comparison_arms():
        values = (
            peer_scores
            if (arm.learner is Learner.FEDAVG and arm.condition is ExposureCondition.PEER_PRESENT)
            else [0.0, 0.0, 0.0]
        )
        scores[arm.label()] = pl.DataFrame(
            {Column.ROW: [0, 1, 2], Column.TARGET_CLIENT: [TARGET.client] * 3, Column.SCORE: values}
        )
        base = arm.columns().model_dump()
        thresholds.append(
            {
                **base,
                Column.CLIENT: TARGET.client,
                Column.ALPHA: 0.05,
                Column.THRESHOLD: 0.5,
                Column.OPERATING_STATUS: OperatingPointStatus.VALID,
            }
        )
        for population in (EvaluationPopulation.OWN_DOMAIN, EvaluationPopulation.FEDERATION_WIDE):
            ids = [
                i
                for i in range(3)
                if roles[i] is SplitRole.TEST
                and (population is EvaluationPopulation.FEDERATION_WIDE or i != 1)
            ]
            metrics.append(
                {
                    **base,
                    Column.CLIENT: TARGET.client,
                    Column.FAMILY: TARGET.family,
                    Column.ALPHA: 0.05,
                    Column.POPULATION: population,
                    Column.TRIALS: len(ids),
                    Column.HITS: sum(values[i] > 0.5 for i in ids),
                }
            )
    return ScoredRun(
        representation=Representation.LAMDA_STATIC,
        seed=RandomSeed(100),
        targets=(TARGET,),
        study=study,
        thresholds=pl.DataFrame(thresholds),
        families=pl.DataFrame(metrics),
        operating=pl.DataFrame(),
        scores=scores,
    )


def test_shared_rows_are_the_only_rows_used_for_effect_comparison() -> None:
    reference = _run([SplitRole.TEST, SplitRole.TEST, SplitRole.FIT], [0.0, 0.0, 0.0])
    alternative = _run([SplitRole.FIT, SplitRole.TEST, SplitRole.TEST], [1.0, 1.0, 0.0])
    rows = compare_partitions(reference, alternative, 0.05)
    federation = next(
        row for row in rows if row[Column.POPULATION] is EvaluationPopulation.FEDERATION_WIDE
    )
    own = next(row for row in rows if row[Column.POPULATION] is EvaluationPopulation.OWN_DOMAIN)
    assert federation[DiagnosticColumn.PARTITION_STATUS] is PartitionComparisonStatus.MATCHED
    assert federation[DiagnosticColumn.REFERENCE_TEST_ROWS] == 2
    assert federation[DiagnosticColumn.ALTERNATIVE_TEST_ROWS] == 2
    assert federation[DiagnosticColumn.COMMON_TEST_ROWS] == 1
    assert federation[DiagnosticColumn.REFERENCE_PEER_THRESHOLD] == 0.5
    assert federation[DiagnosticColumn.ALTERNATIVE_PEER_THRESHOLD] == 0.5
    assert federation[DiagnosticColumn.REFERENCE_CTK] == 0.0
    assert federation[DiagnosticColumn.ALTERNATIVE_CTK] == 1.0
    assert federation[DiagnosticColumn.PARTITION_CTK_DIFFERENCE] == 1.0
    assert federation[DiagnosticColumn.ALTERNATIVE_POOLING] == 0.0
    assert federation[DiagnosticColumn.ALTERNATIVE_TOTAL_GAIN] == 1.0
    assert own[DiagnosticColumn.PARTITION_STATUS] is PartitionComparisonStatus.NO_COMMON_TEST_ROWS
    assert own[DiagnosticColumn.REFERENCE_CTK] is None


def test_saved_score_disagreement_is_not_reported_as_a_comparison() -> None:
    reference = _run([SplitRole.TEST, SplitRole.TEST, SplitRole.FIT], [0.0, 0.0, 0.0])
    alternative = _run([SplitRole.FIT, SplitRole.TEST, SplitRole.TEST], [1.0, 1.0, 0.0])
    broken = alternative.model_copy(
        update={"families": alternative.families.with_columns(pl.lit(7).alias(Column.HITS))}
    )
    with pytest.raises(ValueError, match="inconsistent"):
        compare_partitions(reference, broken, 0.05)


def test_different_row_identity_is_rejected() -> None:
    reference = _run([SplitRole.TEST, SplitRole.TEST, SplitRole.FIT], [0.0, 0.0, 0.0])
    alternative = _run([SplitRole.FIT, SplitRole.TEST, SplitRole.TEST], [1.0, 1.0, 0.0])
    broken = alternative.model_copy(
        update={"study": alternative.study.with_columns(pl.lit("other").alias(Column.SHA256))}
    )
    with pytest.raises(ValueError, match="inconsistent"):
        compare_partitions(reference, broken, 0.05)


def test_temporal_comparison_checks_population_targets_and_both_role_assignments(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from ctk_android.config import load_config
    from ctk_android.enums import Artifact, ExecutionMode, ExperimentName
    from ctk_android.paths import Paths
    from ctk_android.reporting import partition_comparison as reporting
    from ctk_android.types import (
        CtkError,
        RunKey,
        RunManifest,
        TemporalReferenceAudit,
        TemporalReferenceReport,
        TemporalRunProvenance,
    )
    from tests.architecture.source_index import REPO_ROOT

    reference = _run([SplitRole.TEST, SplitRole.TEST, SplitRole.FIT], [0.0, 0.0, 0.0])
    alternative = _run([SplitRole.FIT, SplitRole.TEST, SplitRole.TEST], [1.0, 1.0, 0.0])
    reference = reference.model_copy(
        update={
            "study": reference.study.with_columns(
                pl.col(Column.ROW).alias(Column.REPRESENTATION_ROW),
                pl.col(Column.ROW).alias(Column.COMPONENT),
            )
        }
    )
    alternative = alternative.model_copy(
        update={
            "study": alternative.study.with_columns(
                pl.col(Column.ROW).alias(Column.REPRESENTATION_ROW),
                pl.col(Column.ROW).alias(Column.COMPONENT),
            )
        }
    )
    population = (Column.ROW, Column.REPRESENTATION_ROW, Column.CLIENT, Column.COMPONENT)
    identity = TemporalReferenceIdentity.model_construct(
        seed=reference.seed,
        targets=reference.targets,
        population_digest=fingerprint_table(reference.study.select(*population)),
        randomized_assignment_digest=fingerprint_table(
            reference.study.select(Column.ROW, Column.ROLE)
        ),
        chronological_assignment_digest=fingerprint_table(
            alternative.study.select(Column.ROW, Column.ROLE)
        ),
    )
    assert compare_partitions(reference, alternative, 0.05, identity)
    paths = Paths(tmp_path)
    config = load_config(Paths(REPO_ROOT))
    config = config.model_copy(
        update={
            "experiments": config.experiments.model_copy(
                update={
                    "operating": config.experiments.operating.model_copy(
                        update={"primary_alpha": 0.05}
                    )
                }
            )
        }
    )
    reference_key = RunKey(
        mode=ExecutionMode.TEMPORAL,
        experiment=ExperimentName.TEMPORAL_REFERENCE,
        seed=reference.seed,
        salt=0,
    )
    chronological_key = reference_key.model_copy(
        update={"experiment": ExperimentName.TEMPORAL_PERMISSIONS}
    )
    for key, run in ((reference_key, reference), (chronological_key, alternative)):
        thresholds = paths.run_file(key, Artifact.THRESHOLDS)
        thresholds.parent.mkdir(parents=True, exist_ok=True)
        run.thresholds.write_parquet(thresholds)
        families = paths.run_metric_file(key, Artifact.FAMILY_METRICS)
        families.parent.mkdir(parents=True, exist_ok=True)
        run.families.write_parquet(families)
        for arm in comparison_arms():
            score = paths.run_scores_file(key, arm)
            score.parent.mkdir(parents=True, exist_ok=True)
            run.scores[arm.label()].write_parquet(score)
    manifest = RunManifest.model_construct(
        targets=(TARGET,), temporal=TemporalRunProvenance.model_construct(reference=identity)
    )
    monkeypatch.setattr(reporting, "validated_manifest", lambda *_: manifest)
    monkeypatch.setattr(reporting, "temporal_pair_matches", lambda *_: True)
    monkeypatch.setattr(reporting, "run_sources_match", lambda *_: True)
    prepared = TemporalReferenceReport.model_construct(
        identity=identity,
        audit=TemporalReferenceAudit.model_construct(
            study=SimpleNamespace(table=reference.study), ready=True
        ),
    )
    rows = reporting.temporal_pair_rows(
        paths, config, chronological_key, reference_key, alternative.study, prepared
    )
    federation = next(
        row for row in rows if row[Column.POPULATION] is EvaluationPopulation.FEDERATION_WIDE
    )
    assert federation[DiagnosticColumn.COMMON_TEST_ROWS] == 1
    assert federation[DiagnosticColumn.PARTITION_CTK_DIFFERENCE] == 1.0
    monkeypatch.setattr(reporting, "run_sources_match", lambda *_: False)
    with pytest.raises(CtkError, match="temporal targets"):
        reporting.temporal_pair_rows(
            paths, config, chronological_key, reference_key, alternative.study, prepared
        )
    monkeypatch.setattr(reporting, "run_sources_match", lambda *_: True)
    score_file = paths.run_scores_file(chronological_key, comparison_arms()[-1])
    pl.read_parquet(score_file).with_columns(pl.lit(0.0).alias(Column.SCORE)).write_parquet(
        score_file
    )
    with pytest.raises(CtkError, match="inconsistent"):
        reporting.temporal_pair_rows(
            paths, config, chronological_key, reference_key, alternative.study, prepared
        )
    monkeypatch.setattr(reporting, "temporal_pair_matches", lambda *_: False)
    with pytest.raises(CtkError, match="temporal targets"):
        reporting.temporal_pair_rows(
            paths, config, chronological_key, reference_key, alternative.study, prepared
        )
    for changed in (
        identity.model_copy(update={"population_digest": "wrong"}),
        identity.model_copy(update={"randomized_assignment_digest": "wrong"}),
        identity.model_copy(update={"chronological_assignment_digest": "wrong"}),
        identity.model_copy(update={"targets": ()}),
    ):
        with pytest.raises(ValueError, match="inconsistent"):
            compare_partitions(reference, alternative, 0.05, changed)


def test_missing_target_and_invalid_threshold_are_explicit() -> None:
    reference = _run([SplitRole.TEST, SplitRole.TEST, SplitRole.FIT], [0.0, 0.0, 0.0])
    alternative = _run([SplitRole.FIT, SplitRole.TEST, SplitRole.TEST], [1.0, 1.0, 0.0])
    absent = alternative.model_copy(update={"targets": ()})
    rows = compare_partitions(reference, absent, 0.05)
    assert all(
        row[DiagnosticColumn.PARTITION_STATUS] is PartitionComparisonStatus.REFERENCE_ONLY
        for row in rows
    )
    invalid = alternative.model_copy(
        update={
            "thresholds": alternative.thresholds.with_columns(
                pl.lit(OperatingPointStatus.INSUFFICIENT_EVIDENCE).alias(Column.OPERATING_STATUS)
            )
        }
    )
    rows = compare_partitions(reference, invalid, 0.05)
    federation = next(
        row for row in rows if row[Column.POPULATION] is EvaluationPopulation.FEDERATION_WIDE
    )
    assert (
        federation[DiagnosticColumn.PARTITION_STATUS] is PartitionComparisonStatus.INVALID_THRESHOLD
    )
    assert federation[DiagnosticColumn.ALTERNATIVE_CTK] is None
