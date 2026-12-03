import numpy as np
import polars as pl
from scipy.special import expit

from ctk_android import logs
from ctk_android.analysis import evidence_statistics
from ctk_android.config import Config
from ctk_android.data.cache import (
    fingerprint_file,
    read_record,
)
from ctk_android.data.partitions import study_table
from ctk_android.enums import (
    Artifact,
    Column,
    ErrorMessage,
    ExecutionMode,
    ExperimentDesign,
    ExperimentName,
    ExposureCondition,
    FailureReason,
    Learner,
    LibraryOption,
    RunStatus,
    Stage,
)
from ctk_android.experiment import design
from ctk_android.experiment.evaluation import (
    ArmEvaluation,
    arm_columns,
    build_pools,
    evaluate_arm,
    rank_max_scores,
    row_attributes,
    summarize,
)
from ctk_android.paths import Paths
from ctk_android.reporting.tables import (
    operating_calibration,
    primary_calibration_sensitivity,
)
from ctk_android.types import (
    ArmKey,
    ArmScores,
    ArtifactTables,
    ClientPools,
    CtkError,
    FamilyCountsTable,
    FrameLists,
    RunKey,
    RunManifest,
    StudyData,
    StudyTable,
    SupportCount,
    Table,
)


@logs.stage
def saved_run_keys(evidence: Paths, config: Config) -> list[RunKey]:
    return [
        key
        for mode in ExecutionMode
        for key in config.mode_keys(mode)
        if mode is not ExecutionMode.SMOKE
        and evidence.run_file(key, Artifact.MANIFEST).is_file()
        and read_record(evidence.run_file(key, Artifact.MANIFEST), RunManifest).status
        is RunStatus.COMPLETED
    ]


def _verified_manifest(evidence: Paths, key: RunKey) -> RunManifest:
    manifest = read_record(evidence.run_file(key, Artifact.MANIFEST), RunManifest)
    for entry in manifest.outputs:
        file = evidence.root / entry.name
        if not file.is_file() or fingerprint_file(file) != entry.digest:
            raise CtkError(
                FailureReason.SOURCE_STATE, ErrorMessage.EVIDENCE_OUTPUT_CHANGED.format(path=file)
            )
    return manifest


def _tagged_run(table: Table, key: RunKey) -> Table:
    return table.with_columns(
        pl.lit(key.mode).alias(Column.MODE),
        pl.lit(key.experiment).alias(Column.EXPERIMENT),
        pl.lit(key.seed).alias(Column.SEED),
        pl.lit(key.salt).alias(Column.SALT),
    )


def _run_tables(evidence: Paths, config: Config, keys: list[RunKey]) -> FrameLists:
    tables: FrameLists = {
        Artifact.SUMMARY: [],
        Artifact.CLIENT_METRICS: [],
        Artifact.FAMILY_METRICS: [],
    }
    for key in keys:
        manifest = _verified_manifest(evidence, key)
        clients, families, discrimination, points, stored = (
            pl.read_parquet(evidence.run_metric_file(key, artifact))
            for artifact in (
                Artifact.CLIENT_METRICS,
                Artifact.FAMILY_METRICS,
                Artifact.DISCRIMINATION,
                Artifact.OPERATING_POINTS,
                Artifact.SUMMARY,
            )
        )
        rule = config.data.eligibility[manifest.partition.profile]
        summary = summarize(clients, families, discrimination, points, rule.own_domain_min_test)
        evidence_statistics.verify_recomputation(summary, stored)
        for artifact, table in (
            (Artifact.SUMMARY, summary),
            (Artifact.CLIENT_METRICS, clients),
            (Artifact.FAMILY_METRICS, families),
        ):
            tables[artifact].append(_tagged_run(table, key))
    return tables


def _saved_scores(evidence: Paths, key: RunKey, arm: ArmKey, pools: ClientPools) -> ArmScores:
    file = evidence.run_scores_file(key, arm)
    table = pl.read_parquet(file)
    scores: ArmScores = {}
    for client, rows in pools.items():
        saved = table.filter(pl.col(Column.TARGET_CLIENT).cast(pl.String) == client)
        if not np.array_equal(saved[Column.ROW].to_numpy(), rows):
            raise CtkError(
                FailureReason.SOURCE_STATE, ErrorMessage.SCORE_REPLAY_MISMATCH.format(path=file)
            )
        scores[client] = saved[Column.SCORE].to_numpy()
    return scores


def _combination_arm(learner: Learner, condition: ExposureCondition) -> ArmKey:
    return ArmKey(learner=learner, condition=condition, dose=None)


def _combination_arms() -> tuple[ArmKey, ...]:
    return (
        _combination_arm(Learner.LOCAL, ExposureCondition.PEER_PRESENT),
        _combination_arm(Learner.FEDPROX, ExposureCondition.PEER_PRESENT),
        _combination_arm(Learner.FEDPROX, ExposureCondition.FAMILY_ABSENT_EVERYWHERE),
        _combination_arm(Learner.FEDAVG, ExposureCondition.FAMILY_ABSENT_EVERYWHERE),
        _combination_arm(Learner.BLEND, ExposureCondition.FAMILY_ABSENT_EVERYWHERE),
    )


def _combined_run(
    evidence: Paths, config: Config, key: RunKey, manifest: RunManifest, study: StudyTable
) -> ArtifactTables:
    pairs = manifest.targets
    labels = StudyData(table=study, features=np.empty((study.height, 0), dtype=np.uint8))
    attributes = row_attributes(
        labels, design.family_masks(labels, tuple(pair.family for pair in pairs))
    )
    pools = build_pools(attributes, pairs)
    saved = {arm: _saved_scores(evidence, key, arm, pools) for arm in _combination_arms()}
    operating = config.experiments.operating
    stored_file = evidence.run_metric_file(key, Artifact.CLIENT_METRICS)
    anchor = _combination_arm(Learner.FEDPROX, ExposureCondition.PEER_PRESENT)
    anchored = evaluate_arm(anchor, saved[anchor], pools, attributes, pairs, operating)
    replayed = anchored.clients
    keys = [*arm_columns(), Column.CLIENT, Column.ALPHA, Column.POPULATION]
    matched = replayed.join(
        pl.read_parquet(stored_file),
        on=[*keys, Column.HITS, Column.TRIALS],
        how=LibraryOption.JOIN_SEMI,
        nulls_equal=True,
    )
    if matched.height != replayed.height:
        raise CtkError(
            FailureReason.SOURCE_STATE,
            ErrorMessage.SCORE_REPLAY_MISMATCH.format(path=stored_file),
        )
    weight = config.training_for(key.mode).blend_weight
    evaluations: list[ArmEvaluation] = []
    for condition in (ExposureCondition.PEER_PRESENT, ExposureCondition.FAMILY_ABSENT_EVERYWHERE):
        if condition is ExposureCondition.PEER_PRESENT:
            logits = saved[_combination_arm(Learner.LOCAL, condition)]
            local = {client: expit(values) for client, values in logits.items()}
        else:
            blend = saved[_combination_arm(Learner.BLEND, condition)]
            shared = saved[_combination_arm(Learner.FEDAVG, condition)]
            local = {
                client: np.clip(
                    (blend[client] - (1.0 - weight) * expit(shared[client])) / weight, 0.0, 1.0
                )
                for client in pools
            }
        proximal = {
            client: expit(values)
            for client, values in saved[_combination_arm(Learner.FEDPROX, condition)].items()
        }
        evaluations.append(
            evaluate_arm(
                ArmKey(learner=Learner.RANK_MAX_FEDPROX, condition=condition, dose=None),
                rank_max_scores(local, proximal, pools, attributes),
                pools,
                attributes,
                pairs,
                operating,
            )
        )
    clients, families, discrimination, points = (
        pl.concat(tables)
        for tables in (
            [item.clients for item in evaluations],
            [item.families for item in evaluations],
            [item.discrimination for item in evaluations],
            [item.operating for item in evaluations],
        )
    )
    rule = config.data.eligibility[manifest.partition.profile]
    return {
        Artifact.SUMMARY: summarize(
            clients, families, discrimination, points, rule.own_domain_min_test
        ),
        Artifact.CLIENT_METRICS: clients,
        Artifact.FAMILY_METRICS: families,
    }


def _score_combinations(evidence: Paths, config: Config, keys: list[RunKey]) -> FrameLists:
    tables: FrameLists = {
        Artifact.SUMMARY: [],
        Artifact.CLIENT_METRICS: [],
        Artifact.FAMILY_METRICS: [],
    }
    required = set(_combination_arms())
    for key in keys:
        spec = config.experiments.experiments[key.experiment]
        if key.mode is ExecutionMode.TEMPORAL or spec.representation is not None:
            continue
        manifest = read_record(evidence.run_file(key, Artifact.MANIFEST), RunManifest)
        if not required <= set(manifest.arms):
            continue
        study = study_table(
            pl.read_parquet(evidence.stage_file(Stage.CLIENTS, Artifact.ASSIGNMENTS)),
            pl.read_parquet(evidence.stage_file(Stage.IDENTITY, Artifact.COMPONENTS)),
            pl.read_parquet(evidence.partition_file(manifest.partition, Artifact.ASSIGNMENTS)),
            manifest.partition,
            config.data,
            spec.family_labels,
            config.experiments.permutation_seed_offset,
        )
        for artifact, table in _combined_run(evidence, config, key, manifest, study).items():
            tables[artifact].append(_tagged_run(table, key))
    return tables


def _focal(
    evidence: Paths, config: Config, keys: list[RunKey], families: FamilyCountsTable
) -> ArtifactTables:
    targets: list[Table] = []
    minimum: SupportCount = 0
    for key in keys:
        spec = config.experiments.experiments[key.experiment]
        if spec.design is not ExperimentDesign.FOCAL_ABSENCE:
            continue
        minimum = config.data.eligibility[spec.eligibility].own_domain_min_test
        pairs = read_record(evidence.run_file(key, Artifact.MANIFEST), RunManifest).targets
        table = pl.DataFrame(
            [
                {
                    Column.CLIENT: pair.client,
                    Column.FAMILY: pair.family,
                    Column.TUNING_VALUE: index,
                }
                for index, pair in enumerate(pairs)
            ]
        ).with_columns(pl.col(Column.TUNING_VALUE).cast(pl.Float64))
        targets.append(_tagged_run(table, key))
    if not targets:
        return {
            Artifact.EVIDENCE_FOCAL_LEVELS: pl.DataFrame(),
            Artifact.EVIDENCE_FOCAL_EFFECTS: pl.DataFrame(),
        }
    planned = pl.concat(targets)
    return {
        Artifact.EVIDENCE_FOCAL_LEVELS: evidence_statistics.focal_levels(
            families, planned, minimum, config
        ),
        Artifact.EVIDENCE_FOCAL_EFFECTS: evidence_statistics.focal_effects(
            families, planned, minimum, config
        ),
    }


def _comparisons() -> Table:
    pairs = (
        (
            ExecutionMode.CONFIRMATORY,
            ExperimentName.CONTROLLED_EXPOSURE,
            ExperimentName.PARTITION_OUTCOME_INDEPENDENT,
        ),
        (
            ExecutionMode.TEMPORAL,
            ExperimentName.TEMPORAL_REFERENCE,
            ExperimentName.TEMPORAL_PERMISSIONS,
        ),
        (
            ExecutionMode.TEMPORAL,
            ExperimentName.TEMPORAL_WIDE_REFERENCE,
            ExperimentName.TEMPORAL_WIDE,
        ),
        (
            ExecutionMode.TEMPORAL,
            ExperimentName.TEMPORAL_PERMISSIONS,
            ExperimentName.TEMPORAL_WIDE,
        ),
    )
    return pl.DataFrame(
        [
            {Column.MODE: mode, Column.BASELINE: baseline, Column.EXPERIMENT: experiment}
            for mode, baseline, experiment in pairs
        ]
    )


def _calibration_tables(evidence: Paths, config: Config, keys: list[RunKey]) -> ArtifactTables:
    operating: list[Table] = []
    sensitivity = pl.DataFrame()
    for mode in ExecutionMode:
        selected = [key for key in keys if key.mode is mode]
        if not selected:
            continue
        index = pl.DataFrame(
            [
                {
                    Column.EXPERIMENT: key.experiment,
                    Column.SEED: key.seed,
                    Column.SALT: key.salt,
                    Column.STATUS: RunStatus.COMPLETED,
                }
                for key in selected
            ]
        )
        operating.append(
            operating_calibration(evidence, config, mode, index).with_columns(
                pl.lit(mode).alias(Column.MODE)
            )
        )
        if mode is ExecutionMode.CONFIRMATORY and any(
            key.experiment is ExperimentName.CONTROLLED_EXPOSURE for key in selected
        ):
            sensitivity = primary_calibration_sensitivity(evidence, config, mode, index)
    return {
        Artifact.EVIDENCE_OPERATING: pl.concat(
            operating, how=LibraryOption.CONCAT_DIAGONAL_RELAXED
        ),
        Artifact.EVIDENCE_CALIBRATION: sensitivity,
    }


@logs.stage
def evidence_tables(evidence: Paths, config: Config, keys: list[RunKey]) -> ArtifactTables:
    tables = _run_tables(evidence, config, keys)
    for artifact, frames in _score_combinations(evidence, config, keys).items():
        tables[artifact].extend(frames)
    summary = pl.concat(tables[Artifact.SUMMARY], how=LibraryOption.CONCAT_DIAGONAL_RELAXED)
    clients = pl.concat(tables[Artifact.CLIENT_METRICS], how=LibraryOption.CONCAT_DIAGONAL_RELAXED)
    families = pl.concat(tables[Artifact.FAMILY_METRICS], how=LibraryOption.CONCAT_DIAGONAL_RELAXED)
    decomposition = evidence_statistics.decompositions(summary)
    return {
        Artifact.EVIDENCE_LEVELS: evidence_statistics.levels(summary, config),
        Artifact.EVIDENCE_EFFECTS: evidence_statistics.effects(decomposition, config),
        Artifact.EVIDENCE_INFERENCE: evidence_statistics.inference(decomposition, config),
        Artifact.EVIDENCE_LEARNER_CONTRASTS: evidence_statistics.learner_contrasts(summary, config),
        Artifact.EVIDENCE_EXPERIMENT_CONTRASTS: evidence_statistics.experiment_contrasts(
            decomposition, _comparisons(), config
        ),
        Artifact.EVIDENCE_DENOMINATORS: evidence_statistics.denominators(clients, families),
        Artifact.EVIDENCE_FAMILY_REMOVAL: evidence_statistics.family_removal(families, config),
        **_focal(evidence, config, keys, families),
        **_calibration_tables(evidence, config, keys),
    }
