import polars as pl
from pydantic import ValidationError

from ctk_android import logs
from ctk_android.config import Config
from ctk_android.data.cache import fingerprint_file, fingerprint_table, read_record, write_table
from ctk_android.data.partitions import study_table
from ctk_android.enums import (
    Artifact,
    Column,
    DatasetName,
    DiagnosticColumn,
    ErrorMessage,
    EvaluationPopulation,
    EvidenceClass,
    ExecutionMode,
    ExperimentName,
    ExposureCondition,
    FailureReason,
    Learner,
    LogEvent,
    LogField,
    OperatingPointStatus,
    PartitionComparisonStatus,
    PartitionEvidenceStatus,
    PartitionSourceStatus,
    Representation,
    RunStatus,
    SplitRole,
    Stage,
)
from ctk_android.experiment.planning import run_state
from ctk_android.paths import Paths
from ctk_android.provenance import run_sources_match
from ctk_android.reporting.artifacts import temporal_pair_matches, validated_manifest
from ctk_android.types import (
    Alpha,
    ArmKey,
    CtkError,
    DiagnosticRow,
    DiagnosticRows,
    Directory,
    File,
    PartitionKey,
    PartitionReportRecord,
    RandomSeed,
    RowCount,
    RunKey,
    RunManifest,
    RunPairs,
    RunState,
    ScoredRun,
    StudyTable,
    Table,
    TargetPair,
    TemporalReferenceIdentity,
    TemporalReferenceReport,
    WorkingSourceFile,
)


def comparison_arms() -> tuple[ArmKey, ...]:
    return (
        ArmKey(learner=Learner.LOCAL, condition=ExposureCondition.PEER_PRESENT, dose=None),
        ArmKey(
            learner=Learner.FEDAVG, condition=ExposureCondition.FAMILY_ABSENT_EVERYWHERE, dose=None
        ),
        ArmKey(learner=Learner.FEDAVG, condition=ExposureCondition.PEER_PRESENT, dose=None),
    )


def _population(study: Table, target: TargetPair, population: EvaluationPopulation) -> Table:
    mask = (
        (pl.col(Column.ROLE) == SplitRole.TEST)
        & (pl.col(Column.LABEL) == 1)
        & (pl.col(Column.FAMILY) == target.family)
    )
    if population is EvaluationPopulation.OWN_DOMAIN:
        mask &= pl.col(Column.CLIENT) == target.client
    return study.filter(mask).select(Column.ROW)


def _point(run: ScoredRun, target: TargetPair, arm: ArmKey, alpha: Alpha) -> Table:
    return run.thresholds.filter(
        (pl.col(Column.CLIENT) == target.client)
        & (pl.col(Column.LEARNER) == arm.learner)
        & (pl.col(Column.CONDITION) == arm.condition)
        & pl.col(Column.DOSE).is_null()
        & (pl.col(Column.ALPHA) == alpha)
    )


def _hits(run: ScoredRun, target: TargetPair, arm: ArmKey, rows: Table, alpha: Alpha) -> RowCount:
    point = _point(run, target, arm, alpha)
    scores = run.scores[arm.label()].filter(pl.col(Column.TARGET_CLIENT) == target.client)
    if point.height != 1 or scores[Column.ROW].n_unique() != scores.height:
        raise ValueError(ErrorMessage.PARTITION_SCORES_INCONSISTENT)
    selected = rows.join(scores, on=Column.ROW)
    if selected.height != rows.height or not selected[Column.SCORE].is_finite().all():
        raise ValueError(ErrorMessage.PARTITION_SCORES_INCONSISTENT)
    return (selected[Column.SCORE] > point[Column.THRESHOLD].item()).sum()


def _validate_recall(
    run: ScoredRun,
    target: TargetPair,
    arm: ArmKey,
    population: EvaluationPopulation,
    rows: Table,
    alpha: Alpha,
) -> None:
    stored = run.families.filter(
        (pl.col(Column.CLIENT) == target.client)
        & (pl.col(Column.FAMILY) == target.family)
        & (pl.col(Column.LEARNER) == arm.learner)
        & (pl.col(Column.CONDITION) == arm.condition)
        & pl.col(Column.DOSE).is_null()
        & (pl.col(Column.POPULATION) == population)
        & (pl.col(Column.ALPHA) == alpha)
    )
    if stored.height != 1 or stored[Column.TRIALS].item() != rows.height:
        raise ValueError(ErrorMessage.PARTITION_SCORES_INCONSISTENT)
    if stored[Column.HITS].item() != _hits(run, target, arm, rows, alpha):
        raise ValueError(ErrorMessage.PARTITION_SCORES_INCONSISTENT)


def _require_temporal_identity(
    reference: ScoredRun, alternative: ScoredRun, temporal_identity: TemporalReferenceIdentity
) -> None:
    population = (Column.ROW, Column.REPRESENTATION_ROW, Column.CLIENT, Column.COMPONENT)
    if (
        reference.seed != temporal_identity.seed
        or reference.targets != temporal_identity.targets
        or alternative.targets != temporal_identity.targets
        or fingerprint_table(reference.study.select(*population))
        != temporal_identity.population_digest
        or fingerprint_table(alternative.study.select(*population))
        != temporal_identity.population_digest
        or fingerprint_table(reference.study.select(Column.ROW, Column.ROLE))
        != temporal_identity.randomized_assignment_digest
        or fingerprint_table(alternative.study.select(Column.ROW, Column.ROLE))
        != temporal_identity.chronological_assignment_digest
    ):
        raise ValueError(ErrorMessage.PARTITION_SCORES_INCONSISTENT)


def _comparison_status(
    reference: ScoredRun,
    alternative: ScoredRun,
    target: TargetPair,
    alpha: Alpha,
    first: set[TargetPair],
    second: set[TargetPair],
    shared: Table,
) -> PartitionComparisonStatus:
    if target not in first:
        return PartitionComparisonStatus.ALTERNATIVE_ONLY
    if target not in second:
        return PartitionComparisonStatus.REFERENCE_ONLY
    if shared.is_empty():
        return PartitionComparisonStatus.NO_COMMON_TEST_ROWS
    if any(
        (point := _point(run, target, arm, alpha)).height != 1
        or point[Column.OPERATING_STATUS].item() != OperatingPointStatus.VALID
        for run in (reference, alternative)
        for arm in comparison_arms()
    ):
        return PartitionComparisonStatus.INVALID_THRESHOLD
    return PartitionComparisonStatus.MATCHED


def _unmatched_row(
    seed: RandomSeed,
    target: TargetPair,
    population: EvaluationPopulation,
    alpha: Alpha,
    status: PartitionComparisonStatus,
    counts: DiagnosticRow,
) -> DiagnosticRow:
    return {
        Column.EVIDENCE_CLASS: EvidenceClass.POST_HOC_DIAGNOSTIC,
        Column.SEED: seed,
        Column.CLIENT: target.client,
        Column.FAMILY: target.family,
        Column.POPULATION: population,
        Column.ALPHA: alpha,
        DiagnosticColumn.PARTITION_STATUS: status,
        **counts,
        DiagnosticColumn.REFERENCE_LOCAL_THRESHOLD: None,
        DiagnosticColumn.REFERENCE_ABSENT_THRESHOLD: None,
        DiagnosticColumn.REFERENCE_PEER_THRESHOLD: None,
        DiagnosticColumn.ALTERNATIVE_LOCAL_THRESHOLD: None,
        DiagnosticColumn.ALTERNATIVE_ABSENT_THRESHOLD: None,
        DiagnosticColumn.ALTERNATIVE_PEER_THRESHOLD: None,
        DiagnosticColumn.REFERENCE_LOCAL_HITS: None,
        DiagnosticColumn.REFERENCE_ABSENT_HITS: None,
        DiagnosticColumn.REFERENCE_PEER_HITS: None,
        DiagnosticColumn.ALTERNATIVE_LOCAL_HITS: None,
        DiagnosticColumn.ALTERNATIVE_ABSENT_HITS: None,
        DiagnosticColumn.ALTERNATIVE_PEER_HITS: None,
        DiagnosticColumn.REFERENCE_CTK: None,
        DiagnosticColumn.ALTERNATIVE_CTK: None,
        DiagnosticColumn.PARTITION_CTK_DIFFERENCE: None,
        DiagnosticColumn.REFERENCE_POOLING: None,
        DiagnosticColumn.ALTERNATIVE_POOLING: None,
        DiagnosticColumn.PARTITION_POOLING_DIFFERENCE: None,
        DiagnosticColumn.REFERENCE_TOTAL_GAIN: None,
        DiagnosticColumn.ALTERNATIVE_TOTAL_GAIN: None,
        DiagnosticColumn.PARTITION_TOTAL_DIFFERENCE: None,
    }


def _matched_columns(
    reference: ScoredRun,
    alternative: ScoredRun,
    target: TargetPair,
    shared: Table,
    alpha: Alpha,
) -> DiagnosticRow:
    left_hits = [_hits(reference, target, arm, shared, alpha) for arm in comparison_arms()]
    right_hits = [_hits(alternative, target, arm, shared, alpha) for arm in comparison_arms()]
    left_points = [
        _point(reference, target, arm, alpha)[Column.THRESHOLD].item() for arm in comparison_arms()
    ]
    right_points = [
        _point(alternative, target, arm, alpha)[Column.THRESHOLD].item()
        for arm in comparison_arms()
    ]
    old_ctk = (left_hits[2] - left_hits[1]) / shared.height
    new_ctk = (right_hits[2] - right_hits[1]) / shared.height
    old_pooling = (left_hits[1] - left_hits[0]) / shared.height
    new_pooling = (right_hits[1] - right_hits[0]) / shared.height
    old_total = (left_hits[2] - left_hits[0]) / shared.height
    new_total = (right_hits[2] - right_hits[0]) / shared.height
    return {
        DiagnosticColumn.REFERENCE_LOCAL_THRESHOLD: left_points[0],
        DiagnosticColumn.REFERENCE_ABSENT_THRESHOLD: left_points[1],
        DiagnosticColumn.REFERENCE_PEER_THRESHOLD: left_points[2],
        DiagnosticColumn.ALTERNATIVE_LOCAL_THRESHOLD: right_points[0],
        DiagnosticColumn.ALTERNATIVE_ABSENT_THRESHOLD: right_points[1],
        DiagnosticColumn.ALTERNATIVE_PEER_THRESHOLD: right_points[2],
        DiagnosticColumn.REFERENCE_LOCAL_HITS: left_hits[0],
        DiagnosticColumn.REFERENCE_ABSENT_HITS: left_hits[1],
        DiagnosticColumn.REFERENCE_PEER_HITS: left_hits[2],
        DiagnosticColumn.ALTERNATIVE_LOCAL_HITS: right_hits[0],
        DiagnosticColumn.ALTERNATIVE_ABSENT_HITS: right_hits[1],
        DiagnosticColumn.ALTERNATIVE_PEER_HITS: right_hits[2],
        DiagnosticColumn.REFERENCE_CTK: old_ctk,
        DiagnosticColumn.ALTERNATIVE_CTK: new_ctk,
        DiagnosticColumn.PARTITION_CTK_DIFFERENCE: new_ctk - old_ctk,
        DiagnosticColumn.REFERENCE_POOLING: old_pooling,
        DiagnosticColumn.ALTERNATIVE_POOLING: new_pooling,
        DiagnosticColumn.PARTITION_POOLING_DIFFERENCE: new_pooling - old_pooling,
        DiagnosticColumn.REFERENCE_TOTAL_GAIN: old_total,
        DiagnosticColumn.ALTERNATIVE_TOTAL_GAIN: new_total,
        DiagnosticColumn.PARTITION_TOTAL_DIFFERENCE: new_total - old_total,
    }


def _require_consistent_scores(reference: ScoredRun, alternative: ScoredRun) -> None:
    identity = [Column.ROW, Column.SHA256, Column.CLIENT, Column.LABEL, Column.FAMILY]
    left = reference.study.select(identity).sort(Column.ROW)
    right = alternative.study.select(identity).sort(Column.ROW)
    if (
        reference.seed != alternative.seed
        or len(set(reference.targets)) != len(reference.targets)
        or len(set(alternative.targets)) != len(alternative.targets)
        or not left.equals(right)
        or left[Column.ROW].n_unique() != left.height
    ):
        raise ValueError(ErrorMessage.PARTITION_SCORES_INCONSISTENT)


def _validate_population(
    reference: ScoredRun,
    alternative: ScoredRun,
    old: Table,
    new: Table,
    target: TargetPair,
    population: EvaluationPopulation,
    alpha: Alpha,
) -> None:
    for run, rows in ((reference, old), (alternative, new)):
        for arm in comparison_arms():
            _validate_recall(run, target, arm, population, rows, alpha)


def compare_partitions(
    reference: ScoredRun,
    alternative: ScoredRun,
    alpha: Alpha,
    temporal_identity: TemporalReferenceIdentity | None = None,
) -> DiagnosticRows:
    if temporal_identity is not None:
        _require_temporal_identity(reference, alternative, temporal_identity)
    _require_consistent_scores(reference, alternative)
    first, second = set(reference.targets), set(alternative.targets)
    result: DiagnosticRows = []
    for target in sorted(first | second, key=lambda item: (item.client, item.family)):
        for population in (EvaluationPopulation.OWN_DOMAIN, EvaluationPopulation.FEDERATION_WIDE):
            old = _population(reference.study, target, population)
            new = _population(alternative.study, target, population)
            shared = old.join(new, on=Column.ROW)
            status = _comparison_status(
                reference, alternative, target, alpha, first, second, shared
            )
            counts: DiagnosticRow = {
                DiagnosticColumn.REFERENCE_TEST_ROWS: old.height,
                DiagnosticColumn.ALTERNATIVE_TEST_ROWS: new.height,
                DiagnosticColumn.COMMON_TEST_ROWS: shared.height,
            }
            row = _unmatched_row(reference.seed, target, population, alpha, status, counts)
            if status is PartitionComparisonStatus.MATCHED:
                _validate_population(reference, alternative, old, new, target, population, alpha)
                row.update(_matched_columns(reference, alternative, target, shared, alpha))
            result.append(row)
    return result


def _keys(config: Config) -> RunPairs:
    return tuple(
        (
            RunKey(
                mode=ExecutionMode.CONFIRMATORY,
                experiment=ExperimentName.CONTROLLED_EXPOSURE,
                seed=seed,
                salt=0,
            ),
            RunKey(
                mode=ExecutionMode.DESIGN_STUDIES,
                experiment=ExperimentName.PARTITION_OUTCOME_INDEPENDENT,
                seed=seed,
                salt=0,
            ),
        )
        for seed in config.seeds_for(
            ExperimentName.PARTITION_OUTCOME_INDEPENDENT, ExecutionMode.DESIGN_STUDIES
        )
    )


def _partition(config: Config, key: RunKey) -> PartitionKey:
    spec = config.experiments.experiments[key.experiment]
    return PartitionKey(
        seed=key.seed,
        salt=key.salt,
        grouping=spec.grouping,
        profile=spec.eligibility,
        selection=spec.partition_selection,
    )


def _run_files(paths: Paths, config: Config, key: RunKey) -> list[File]:
    partition = _partition(config, key)
    return [
        paths.run_file(key, Artifact.MANIFEST),
        paths.run_file(key, Artifact.STATUS),
        paths.run_file(key, Artifact.VALIDATION),
        paths.run_file(key, Artifact.THRESHOLDS),
        paths.run_metric_file(key, Artifact.FAMILY_METRICS),
        paths.provenance_file(paths.run_dir(key)),
        paths.partition_file(partition, Artifact.ASSIGNMENTS),
        paths.provenance_file(paths.partition_dir(partition)),
        *(paths.run_scores_file(key, arm) for arm in comparison_arms()),
    ]


def _files(paths: Paths, config: Config, pairs: RunPairs) -> list[File]:
    files = [
        paths.stage_file(Stage.CLIENTS, Artifact.ASSIGNMENTS),
        paths.stage_file(Stage.IDENTITY, Artifact.COMPONENTS),
        *(
            paths.source_file(dataset, Artifact.FINGERPRINT)
            for dataset in (DatasetName.LAMDA, DatasetName.ANDROZOO)
        ),
        *(
            paths.plan_file(mode, artifact)
            for mode in (ExecutionMode.CONFIRMATORY, ExecutionMode.DESIGN_STUDIES)
            for artifact in (Artifact.RUN_MATRIX, Artifact.FAMILY_ASSIGNMENTS)
        ),
    ]
    files.extend(file for pair in pairs for key in pair for file in _run_files(paths, config, key))
    return sorted(set(files))


def _state(paths: Paths, config: Config, key: RunKey) -> RunState:
    state = run_state(paths, key)
    if state.status is not RunStatus.COMPLETED or not state.intact:
        return state
    if not all(file.is_file() for file in _run_files(paths, config, key)):
        return RunState(key=key, status=RunStatus.INCOMPLETE, intact=False)
    try:
        validated_manifest(paths, config, key)
    except (CtkError, OSError, ValidationError, pl.exceptions.PolarsError) as error:
        logs.warning(
            LogEvent.CHECK_REJECTED,
            {
                LogField.EXPERIMENT: key.experiment,
                LogField.SEED: key.seed,
                LogField.ERROR: f"{error}",
            },
        )
        return RunState(key=key, status=RunStatus.STALE, intact=False)
    return state


def _scored(
    paths: Paths, config: Config, key: RunKey, study_override: StudyTable | None = None
) -> ScoredRun:
    manifest = validated_manifest(paths, config, key)
    spec = config.experiments.experiments[key.experiment]
    study = (
        study_override
        if study_override is not None
        else study_table(
            pl.read_parquet(paths.stage_file(Stage.CLIENTS, Artifact.ASSIGNMENTS)),
            pl.read_parquet(paths.stage_file(Stage.IDENTITY, Artifact.COMPONENTS)),
            pl.read_parquet(paths.partition_file(manifest.partition, Artifact.ASSIGNMENTS)),
            manifest.partition,
            config.data,
            spec.family_labels,
            config.experiments.permutation_seed_offset,
        )
    )
    return ScoredRun(
        representation=Representation.LAMDA_STATIC,
        seed=key.seed,
        targets=manifest.targets,
        study=study,
        thresholds=pl.read_parquet(paths.run_file(key, Artifact.THRESHOLDS)),
        families=pl.read_parquet(paths.run_metric_file(key, Artifact.FAMILY_METRICS)),
        operating=pl.DataFrame(),
        scores={
            arm.label(): pl.read_parquet(paths.run_scores_file(key, arm))
            for arm in comparison_arms()
        },
    )


def temporal_pair_rows(
    paths: Paths,
    config: Config,
    chronological: RunKey,
    reference: RunKey,
    source_study: StudyTable,
    prepared: TemporalReferenceReport,
) -> DiagnosticRows:
    first = validated_manifest(paths, config, reference)
    second = validated_manifest(paths, config, chronological)
    if (
        not temporal_pair_matches(first, second)
        or first.temporal is None
        or not run_sources_match(paths, reference)
        or not run_sources_match(paths, chronological)
    ):
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.TEMPORAL_TARGETS_CHANGED)
    if first.temporal.reference != prepared.identity or not prepared.audit.ready:
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.TEMPORAL_TARGETS_CHANGED)
    try:
        return compare_partitions(
            _scored(paths, config, reference, prepared.audit.study.table),
            _scored(paths, config, chronological, source_study),
            config.experiments.operating.primary_alpha,
            prepared.identity,
        )
    except (ValueError, pl.exceptions.PolarsError) as error:
        raise CtkError(
            FailureReason.SCHEMA_MISMATCH, ErrorMessage.PARTITION_SCORES_INCONSISTENT
        ) from error


@logs.stage
def partition_report(paths: Paths, config: Config, directory: Directory) -> PartitionReportRecord:
    pairs = _keys(config)
    states = [_state(paths, config, key) for pair in pairs for key in pair]
    completed = sum(state.intact and state.status is RunStatus.COMPLETED for state in states)
    alternatives = states[1::2]
    if all(state.intact and state.status is RunStatus.INCOMPLETE for state in alternatives):
        return PartitionReportRecord(
            status=PartitionEvidenceStatus.NOT_RUN,
            completed=completed,
            expected=len(states),
            states=tuple(states),
            training_source_status=PartitionSourceStatus.NOT_ASSESSED,
            inputs=(),
            output_digest=None,
        )
    if completed != len(states):
        return PartitionReportRecord(
            status=PartitionEvidenceStatus.INCOMPLETE,
            completed=completed,
            expected=len(states),
            states=tuple(states),
            training_source_status=PartitionSourceStatus.NOT_ASSESSED,
            inputs=(),
            output_digest=None,
        )
    files = _files(paths, config, pairs)
    for file in files:
        if not file.is_file():
            raise CtkError(
                FailureReason.SCHEMA_MISMATCH, ErrorMessage.STALE_PREPROCESSING.format(path=file)
            )
    inventory = tuple(
        WorkingSourceFile(
            name=file.relative_to(paths.root).as_posix(), digest=fingerprint_file(file)
        )
        for file in files
    )
    rows: DiagnosticRows = []
    for reference, alternative in pairs:
        try:
            rows.extend(
                compare_partitions(
                    _scored(paths, config, reference),
                    _scored(paths, config, alternative),
                    config.experiments.operating.primary_alpha,
                )
            )
        except ValueError as error:
            raise CtkError(
                FailureReason.SCHEMA_MISMATCH, ErrorMessage.PARTITION_SCORES_INCONSISTENT
            ) from error
    executions = [
        read_record(paths.run_file(key, Artifact.MANIFEST), RunManifest).execution
        for pair in pairs
        for key in pair
    ]
    source_status = (
        PartitionSourceStatus.CLEAN_REVISIONS_RECORDED
        if all(item is not None and item.sources_clean for item in executions)
        else PartitionSourceStatus.DIRTY_SOURCES_NOT_VERIFIED
    )
    if any(
        fingerprint_file(file) != item.digest for file, item in zip(files, inventory, strict=True)
    ):
        raise CtkError(
            FailureReason.SOURCE_STATE,
            ErrorMessage.SOURCE_CHANGED_DURING_SNAPSHOT.format(path=paths.root),
        )
    output = paths.working_file(directory, Artifact.PARTITION_COMPARISON)
    write_table(pl.DataFrame(rows, infer_schema_length=None), output)
    return PartitionReportRecord(
        status=PartitionEvidenceStatus.COMPLETE,
        completed=completed,
        expected=len(states),
        states=tuple(states),
        training_source_status=source_status,
        inputs=inventory,
        output_digest=fingerprint_file(output),
    )
