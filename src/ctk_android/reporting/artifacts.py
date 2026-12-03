import shutil
from pathlib import Path

import polars as pl
from pydantic import ValidationError

from ctk_android import logs
from ctk_android.config import Config
from ctk_android.data.cache import (
    data_fingerprints,
    fingerprint_file,
    fingerprint_model,
    is_reusable,
    normalise_arm_columns,
    read_record,
    run_provenance,
    temporal_input_fingerprint,
    temporal_input_inventory,
    write_record,
    write_table,
)
from ctk_android.data.partitions import temporal_protocol_checks, temporal_reference_checks
from ctk_android.data.representations import run_inputs_match
from ctk_android.enums import (
    Artifact,
    Column,
    DatasetName,
    DetailMessage,
    ErrorMessage,
    EvidenceClass,
    EvidenceFigure,
    ExecutionMode,
    ExecutionRevisionLabel,
    ExperimentName,
    FailureReason,
    FileSuffix,
    LogEvent,
    LogField,
    PromotionBlock,
    PromotionState,
    ReportFigure,
    ReportTable,
    ResultsDirectory,
    ResultsFile,
    RunStatus,
    Stage,
    StudyName,
    TemporalReferenceMethod,
    ValidationCheck,
)
from ctk_android.experiment import planning
from ctk_android.experiment.planning import planned_targets
from ctk_android.paths import Paths, chronological_pair, is_chronological, is_temporal
from ctk_android.provenance import git_revision, run_sources_match, sources_are_clean
from ctk_android.reporting import evidence as saved_evidence
from ctk_android.types import (
    CodeProvenance,
    CtkError,
    DataFingerprints,
    DesignPromotion,
    ExecutionRecord,
    ExperimentScope,
    File,
    FrameLists,
    IsFairnessGrid,
    LogFields,
    ManifestEntry,
    PartitionKey,
    Passed,
    PlaceboTable,
    PlanSummary,
    PromotedOutput,
    PromotionDecision,
    ProtocolProvenance,
    ResultNames,
    ResultsManifest,
    RunConfigFingerprint,
    RunEvidence,
    RunIndexTable,
    RunKey,
    RunManifest,
    RunProvenanceDocument,
    RunStatusDocument,
    RunValidationProvenance,
    SourceFingerprint,
    SourceProvenance,
    Stale,
    StudyProvenance,
    StudyRegistry,
    StudyRequest,
    Table,
    TemporalInputFingerprint,
    ValidationDocument,
    ValidationRecord,
    ValidationRecords,
)


@logs.stage
def temporal_pair_matches(reference: RunManifest, chronological: RunManifest) -> Passed:
    randomized, source = reference.temporal, chronological.temporal
    execution, source_execution = reference.execution, chronological.execution
    if (
        chronological_pair(reference.key.experiment) is None
        or chronological.key.experiment is not chronological_pair(reference.key.experiment)
        or randomized is None
        or source is None
        or randomized.reference is None
        or source.reference is not None
        or execution is None
        or source_execution is None
    ):
        return False
    identity = randomized.reference
    return (
        identity.method
        in (
            TemporalReferenceMethod.GROUP_RANDOMIZED_MATCHED_PROPORTIONS,
            TemporalReferenceMethod.GROUP_RANDOMIZED_CONFIGURED_PROPORTIONS,
        )
        and reference.key.mode is chronological.key.mode
        and reference.key.seed == chronological.key.seed == identity.seed
        and reference.key.salt == chronological.key.salt
        and reference.targets == chronological.targets == identity.targets
        and randomized.protocol == source.protocol == identity.protocol
        and randomized.preparation_config
        == source.preparation_config
        == identity.preparation_config
        and randomized.inputs == source.inputs
        and identity.input_digest
        == fingerprint_model(
            TemporalInputFingerprint(config=source.preparation_config, inputs=source.inputs)
        )
        and identity.reference_config == execution.protocol
        and randomized.family_audit == source.family_audit
        and randomized.feature_audit == source.feature_audit
        and reference.training == chronological.training
        and reference.budget == chronological.budget
        and execution.protocol == source_execution.protocol
        and execution.revision == source_execution.revision
        and execution.sources_clean == source_execution.sources_clean
        and (execution.sources_clean or execution.workspace_snapshot_digest is not None)
        and execution.workspace_snapshot_digest == source_execution.workspace_snapshot_digest
        and execution.data == source_execution.data
    )


@logs.stage
def temporal_manifest_valid(
    paths: Paths,
    config: Config,
    key: RunKey,
    manifest: RunManifest,
    validations: ValidationDocument,
    paired_manifest: RunManifest | None = None,
) -> Passed:
    temporal = manifest.temporal
    if temporal is None or not planning.run_state(paths, key).intact:
        return False
    plan = read_record(paths.plan_file(key.mode, Artifact.PLAN), PlanSummary)
    source_valid = (
        manifest.evidence_class is EvidenceClass.POST_HOC_DIAGNOSTIC
        and plan.mode is key.mode
        and plan.config_fingerprint == config.fingerprint()
        and plan.temporal_inputs == temporal_input_fingerprint(paths, config)
        and temporal.protocol == plan.temporal_protocol
        and temporal.preparation_config == config.temporal_permissions().fingerprint()
        and temporal.inputs == temporal_input_inventory(paths, config)
        and len(temporal.validations) == len(temporal_protocol_checks())
        and {record.check for record in temporal.validations} == set(temporal_protocol_checks())
        and all(record.passed for record in temporal.validations)
    )
    if not source_valid:
        return False
    if is_chronological(key.experiment):
        return temporal.reference is None and all(
            record in validations.validations for record in temporal.validations
        )
    if chronological_pair(key.experiment) is None:
        return False
    return (
        planning.reference_manifest_matches_plan(paths, key, manifest)
        and (paired_manifest is None or temporal_pair_matches(manifest, paired_manifest))
        and len(temporal.reference_validations) == len(temporal_reference_checks())
        and {record.check for record in temporal.reference_validations}
        == set(temporal_reference_checks())
        and all(
            record.passed and record in validations.validations
            for record in temporal.reference_validations
        )
        and not any(
            record.check is ValidationCheck.TEMPORAL_CHRONOLOGY
            for record in validations.validations
        )
    )


def validated_manifest(paths: Paths, config: Config, key: RunKey) -> RunManifest:
    manifest = read_record(paths.run_file(key, Artifact.MANIFEST), RunManifest)
    plan = planned_targets(paths, key)
    validations = read_record(paths.run_file(key, Artifact.VALIDATION), ValidationDocument)
    provenance = run_provenance(paths, config, key, plan.targets)
    spec = config.experiments.experiments[key.experiment]
    partition = PartitionKey(
        seed=key.seed,
        salt=key.salt,
        grouping=spec.grouping,
        profile=spec.eligibility,
        selection=spec.partition_selection,
    )
    if (
        plan.status is not RunStatus.COMPLETED
        or manifest.status is not RunStatus.COMPLETED
        or any(
            not check.passed and check.check is not ValidationCheck.OPERATING_POINT_REALISED
            for check in validations.validations
        )
        or manifest.key != key
        or manifest.partition != partition
        or manifest.provenance != provenance
        or (
            (manifest.inputs or manifest.outputs)
            and not run_inputs_match(paths, config, key, manifest)
        )
        or manifest.execution is None
        or manifest.execution.data != data_fingerprints(paths, False)
        or (
            key.experiment is ExperimentName.PARTITION_OUTCOME_INDEPENDENT
            and manifest.evidence_class is not EvidenceClass.POST_HOC_DIAGNOSTIC
        )
        or (
            is_temporal(key.experiment)
            and not temporal_manifest_valid(paths, config, key, manifest, validations)
        )
        or manifest.targets != plan.targets
        or not is_reusable(paths.provenance_file(paths.run_dir(key)), provenance)
    ):
        raise CtkError(
            FailureReason.SOURCE_STATE,
            ErrorMessage.SOURCE_CHANGED_DURING_SNAPSHOT.format(path=paths.run_dir(key)),
        )
    return manifest


def _tagged(frame: Table, key: RunKey) -> Table:
    return normalise_arm_columns(frame).with_columns(
        pl.lit(key.experiment).alias(Column.EXPERIMENT),
        pl.lit(key.seed).alias(Column.SEED),
        pl.lit(key.salt).alias(Column.SALT),
    )


def _concat(frames: list[Table]) -> Table:
    return pl.concat(frames) if frames else pl.DataFrame()


def _is_stale(paths: Paths, config: Config, key: RunKey) -> Stale:
    current = run_provenance(paths, config, key, planned_targets(paths, key).targets)
    return not is_reusable(paths.provenance_file(paths.run_dir(key)), current)


def _stale_fields(key: RunKey) -> LogFields:
    return {
        LogField.EXPERIMENT: key.experiment,
        LogField.SEED: key.seed,
        LogField.SALT: key.salt,
    }


def _run_keys(
    config: Config, mode: ExecutionMode, fairness: IsFairnessGrid, only: ExperimentScope
) -> list[RunKey]:
    experiments = config.experiments.experiments
    return [
        key
        for key in config.mode_keys(mode)
        if experiments[key.experiment].fairness_grid == fairness
        and (
            key.experiment in only
            if only is not None
            else experiments[key.experiment].representation is None
        )
    ]


def _document(paths: Paths, config: Config, key: RunKey) -> RunStatusDocument:
    status_file = paths.run_file(key, Artifact.STATUS)
    if not status_file.is_file():
        return RunStatusDocument(status=RunStatus.INCOMPLETE, reason=None)
    document = read_record(status_file, RunStatusDocument)
    if document.status is RunStatus.COMPLETED and _is_stale(paths, config, key):
        logs.warning(LogEvent.RUN_STALE, _stale_fields(key))
        return RunStatusDocument(status=RunStatus.STALE, reason=document.reason)
    return document


def _load_tables(paths: Paths, key: RunKey, tables: FrameLists) -> None:
    for artifact, frames in tables.items():
        file = (
            paths.run_file(key, artifact)
            if artifact in (Artifact.EXPOSURE, Artifact.NOVELTY)
            else paths.run_metric_file(key, artifact)
        )
        frames.append(_tagged(pl.read_parquet(file), key))


@logs.stage
def collect_placebo_pairs(paths: Paths, index: RunIndexTable, mode: ExecutionMode) -> PlaceboTable:
    completed = index.filter(pl.col(Column.STATUS) == RunStatus.COMPLETED)
    frames = [
        _tagged(
            pl.read_parquet(
                paths.run_file(
                    RunKey(
                        mode=mode,
                        experiment=row[Column.EXPERIMENT],
                        seed=row[Column.SEED],
                        salt=row[Column.SALT],
                    ),
                    Artifact.PLACEBO_PAIRS,
                )
            ),
            RunKey(
                mode=mode,
                experiment=row[Column.EXPERIMENT],
                seed=row[Column.SEED],
                salt=row[Column.SALT],
            ),
        )
        for row in completed.iter_rows(named=True)
    ]
    return _concat(frames)


@logs.stage
def collect_evidence(
    paths: Paths,
    config: Config,
    mode: ExecutionMode,
    fairness: IsFairnessGrid,
    only: ExperimentScope = None,
) -> RunEvidence:
    index: list[RunIndexTable] = []
    tables: FrameLists = {
        Artifact.SUMMARY: [],
        Artifact.CLIENT_METRICS: [],
        Artifact.FAMILY_METRICS: [],
        Artifact.EXPOSURE: [],
        Artifact.NOVELTY: [],
    }
    for key in _run_keys(config, mode, fairness, only):
        document = _document(paths, config, key)
        index.append(
            _tagged(
                pl.DataFrame({Column.STATUS: [document.status], Column.REASON: [document.reason]}),
                key,
            )
        )
        if document.status is RunStatus.COMPLETED:
            _load_tables(paths, key, tables)
    return RunEvidence(
        index=_concat(index),
        summary=_concat(tables[Artifact.SUMMARY]),
        clients=_concat(tables[Artifact.CLIENT_METRICS]),
        families=_concat(tables[Artifact.FAMILY_METRICS]),
        exposure=_concat(tables[Artifact.EXPOSURE]),
        novelty=_concat(tables[Artifact.NOVELTY]),
    )


def row_level_columns() -> list[Column]:
    return [Column.SHA256, Column.ROW]


def evidence_files() -> list[Artifact]:
    return [
        Artifact.RUN_INDEX,
        Artifact.ARM_METRICS,
        Artifact.COLLABORATION_DECOMPOSITION,
        Artifact.FAMILY_RESCUE,
        Artifact.PEER_DOSE_RESPONSE,
        Artifact.FEATURE_NOVELTY,
        Artifact.ROBUSTNESS,
        Artifact.CLIENT_CTK,
        Artifact.FAMILY_CLIENT_CTK,
        Artifact.CTK_VARIANCE,
        Artifact.FAMILY_ASSOCIATIONS,
        Artifact.ANCHORED_WORST_CLIENT,
        Artifact.ANCHORED_CLIENT_SELECTION,
        Artifact.ARM_TRADEOFF,
        Artifact.ROBUSTNESS_SYNTHESIS,
        Artifact.FAMILY_PATTERNS,
        Artifact.NATURAL_COMPARISON,
        Artifact.PERMUTATION_AUDIT,
        Artifact.MECHANISM_HEADROOM,
        Artifact.OPERATING_FIDELITY,
        Artifact.OPERATING_CALIBRATION,
        Artifact.OPERATING_CLIENT_SUMMARY,
        Artifact.TRAINING_CONVERGENCE,
    ]


def hidden_family_files() -> list[Artifact]:
    return [
        Artifact.HETEROGENEITY_COMPONENTS,
        Artifact.AGGREGATE_MASKING,
        Artifact.NEGATIVE_TRANSFER,
    ]


def statistics_files() -> list[Artifact]:
    return [Artifact.PAIRED_EFFECTS, Artifact.CLUSTER_BOOTSTRAP]


def _stale_runs(
    paths: Paths, config: Config, mode: ExecutionMode, only: ExperimentScope = None
) -> Stale:
    for key in config.mode_keys(mode):
        if only is not None and key.experiment not in only:
            continue
        current = run_provenance(paths, config, key, planned_targets(paths, key).targets)
        if not is_reusable(paths.provenance_file(paths.run_dir(key)), current):
            return True
    return False


@logs.stage
def promotion_blocks(
    paths: Paths, config: Config, mode: ExecutionMode
) -> tuple[PromotionBlock, ...]:
    if mode is not ExecutionMode.CONFIRMATORY:
        return (PromotionBlock.NOT_CONFIRMATORY,)
    blocks: list[PromotionBlock] = []
    index = pl.read_parquet(paths.analysis_file(mode, Artifact.RUN_INDEX))
    if index.filter(pl.col(Column.STATUS) == RunStatus.FAILED_VALIDATION).height:
        blocks.append(PromotionBlock.VALIDATION_FAILED)
    if index.filter(pl.col(Column.STATUS) != RunStatus.COMPLETED).height:
        blocks.append(PromotionBlock.RUNS_INCOMPLETE)
    if _stale_runs(paths, config, mode):
        blocks.append(PromotionBlock.PROVENANCE_STALE)
    for artifact in evidence_files() + statistics_files():
        source = paths.analysis_file(mode, artifact)
        if not source.is_file():
            source = paths.statistics_file(mode, artifact)
        if set(row_level_columns()) & set(pl.read_parquet(source).columns):
            blocks.append(PromotionBlock.ROW_LEVEL_DATA)
            break
    return tuple(blocks)


def _entry(target: File, evidence: EvidenceClass) -> ManifestEntry:
    return ManifestEntry(
        name=f"{target.relative_to(target.parents[1])}",
        digest=fingerprint_file(target),
        evidence_class=evidence,
    )


def _copy(source: File, target: File, evidence: EvidenceClass) -> ManifestEntry:
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    return _entry(target, evidence)


def _write_csv(frame: Table, target: File, evidence: EvidenceClass) -> ManifestEntry:
    target.parent.mkdir(parents=True, exist_ok=True)
    frame.write_csv(target)
    return _entry(target, evidence)


def _merge_manifest(target: File, mode: ExecutionMode, added: list[ManifestEntry]) -> None:
    names = {entry.name for entry in added}
    kept = read_record(target, ResultsManifest).files if target.is_file() else ()
    write_record(
        target,
        ResultsManifest(
            mode=mode, files=(*(entry for entry in kept if entry.name not in names), *added)
        ),
    )


def _run_provenance(
    paths: Paths, index: RunIndexTable, mode: ExecutionMode
) -> RunProvenanceDocument:
    records: list[RunValidationProvenance] = []
    for row in index.filter(pl.col(Column.STATUS) == RunStatus.COMPLETED).iter_rows(named=True):
        key = RunKey(
            mode=mode,
            experiment=row[Column.EXPERIMENT],
            seed=row[Column.SEED],
            salt=row[Column.SALT],
        )
        records.append(
            RunValidationProvenance(
                manifest=read_record(paths.run_file(key, Artifact.MANIFEST), RunManifest),
                validation=read_record(
                    paths.run_file(key, Artifact.VALIDATION), ValidationDocument
                ),
            )
        )
    return RunProvenanceDocument(runs=tuple(records))


def _study_blocks(
    paths: Paths,
    config: Config,
    mode: ExecutionMode,
    only: ExperimentScope = None,
    index_artifact: Artifact = Artifact.RUN_INDEX,
) -> tuple[PromotionBlock, ...]:
    index = pl.read_parquet(paths.analysis_file(mode, index_artifact))
    blocks: list[PromotionBlock] = []
    if index.filter(pl.col(Column.STATUS) == RunStatus.FAILED_VALIDATION).height:
        blocks.append(PromotionBlock.VALIDATION_FAILED)
    if index.filter(pl.col(Column.STATUS) != RunStatus.COMPLETED).height:
        blocks.append(PromotionBlock.RUNS_INCOMPLETE)
    if _stale_runs(paths, config, mode, only):
        blocks.append(PromotionBlock.PROVENANCE_STALE)
    return tuple(blocks)


def _promote_permutation_control(
    paths: Paths, config: Config, mode: ExecutionMode
) -> PromotionDecision:
    blocks = _study_blocks(paths, config, mode)
    if blocks:
        return PromotionDecision(state=PromotionState.BLOCKED, blocks=blocks)
    index = pl.read_parquet(paths.analysis_file(mode, Artifact.RUN_INDEX))
    added: list[ManifestEntry] = []
    for artifact, source in (
        (Artifact.RUN_INDEX, paths.analysis_file(mode, Artifact.RUN_INDEX)),
        (Artifact.PERMUTATION_AUDIT, paths.analysis_file(mode, Artifact.PERMUTATION_AUDIT)),
        (Artifact.PAIRED_EFFECTS, paths.statistics_file(mode, Artifact.PAIRED_EFFECTS)),
    ):
        added.append(
            _copy(
                source,
                paths.results_file(ResultsDirectory.PERMUTATION_CONTROL, artifact),
                EvidenceClass.PROSPECTIVE_STUDY,
            )
        )
    audit = pl.read_parquet(paths.analysis_file(mode, Artifact.PERMUTATION_AUDIT))
    added.append(
        _write_csv(
            audit,
            paths.results_file(
                ResultsDirectory.PERMUTATION_CONTROL, ResultsFile.PERMUTATION_AUDIT_CSV
            ),
            EvidenceClass.PROSPECTIVE_STUDY,
        )
    )
    code = _code(paths, index, mode)
    code_path = paths.results_file(ResultsDirectory.PERMUTATION_CONTROL, ResultsFile.CODE)
    write_record(code_path, code)
    added.append(_entry(code_path, EvidenceClass.PROSPECTIVE_STUDY))
    _merge_manifest(
        paths.results_file(ResultsDirectory.PERMUTATION_CONTROL, ResultsFile.MANIFEST), mode, added
    )
    record_study(
        paths,
        config,
        StudyRequest(
            study=StudyName.PERMUTATION_CONTROL,
            mode=mode,
            experiments=config.experiments.permutation_control_experiments,
            evidence_class=EvidenceClass.PROSPECTIVE_STUDY,
            code=code,
            artifacts=tuple(added),
        ),
    )
    return PromotionDecision(state=PromotionState.PROMOTED, blocks=())


@logs.stage
def promote_hidden_family(
    paths: Paths, mode: ExecutionMode, index: RunIndexTable
) -> PromotionDecision:
    manifest_file = paths.results_root_file(ResultsFile.MANIFEST)
    if mode is not ExecutionMode.CONFIRMATORY or not manifest_file.is_file():
        return PromotionDecision(
            state=PromotionState.BLOCKED, blocks=(PromotionBlock.NOT_CONFIRMATORY,)
        )
    if index.filter(pl.col(Column.STATUS) != RunStatus.COMPLETED).height:
        return PromotionDecision(
            state=PromotionState.BLOCKED, blocks=(PromotionBlock.RUNS_INCOMPLETE,)
        )
    added: list[ManifestEntry] = []
    for artifact in hidden_family_files():
        source = paths.analysis_file(mode, artifact)
        added.append(
            _copy(
                source,
                paths.results_file(ResultsDirectory.EVIDENCE, artifact),
                EvidenceClass.POST_CONFIRMATORY,
            )
        )
        added.append(
            _write_csv(
                pl.read_parquet(source),
                paths.results_file(
                    ResultsDirectory.TABLES, f"{Path(artifact).stem}{FileSuffix.CSV}"
                ),
                EvidenceClass.POST_CONFIRMATORY,
            )
        )
    _merge_manifest(manifest_file, mode, added)
    return PromotionDecision(state=PromotionState.PROMOTED, blocks=())


@logs.stage
def promote_large_family(paths: Paths, config: Config, mode: ExecutionMode) -> PromotionDecision:
    if mode is not ExecutionMode.DESIGN_STUDIES:
        return PromotionDecision(
            state=PromotionState.BLOCKED, blocks=(PromotionBlock.NOT_DESIGN_STUDIES,)
        )
    blocks = _study_blocks(paths, config, mode, config.experiments.large_family_experiments)
    if blocks:
        return PromotionDecision(state=PromotionState.BLOCKED, blocks=blocks)
    index = pl.read_parquet(paths.analysis_file(mode, Artifact.RUN_INDEX))
    added: list[ManifestEntry] = []
    for artifact, source in (
        (Artifact.RUN_INDEX, paths.analysis_file(mode, Artifact.RUN_INDEX)),
        (Artifact.LARGE_FAMILY_CTK, paths.analysis_file(mode, Artifact.LARGE_FAMILY_CTK)),
        (Artifact.LARGE_FAMILY_SEED_CTK, paths.analysis_file(mode, Artifact.LARGE_FAMILY_SEED_CTK)),
        (Artifact.LARGE_FAMILY_SUMMARY, paths.analysis_file(mode, Artifact.LARGE_FAMILY_SUMMARY)),
        (Artifact.LARGE_SELECTION, paths.stage_file(Stage.FAMILIES, Artifact.LARGE_SELECTION)),
        *(
            (artifact, paths.analysis_file(mode, artifact))
            for artifact in (
                Artifact.LARGE_FAMILY_STABILITY,
                Artifact.LARGE_FAMILY_STABILITY_SEEDS,
                Artifact.LARGE_FAMILY_STABILITY_SUMMARY,
            )
        ),
    ):
        added.append(
            _copy(
                source,
                paths.results_file(ResultsDirectory.DESIGN_STUDIES, artifact),
                EvidenceClass.PROSPECTIVE_STUDY,
            )
        )
        added.append(
            _write_csv(
                pl.read_parquet(source),
                paths.results_file(
                    ResultsDirectory.DESIGN_STUDIES, f"{Path(artifact).stem}{FileSuffix.CSV}"
                ),
                EvidenceClass.PROSPECTIVE_STUDY,
            )
        )
    code = _code(paths, index, mode)
    code_path = paths.results_file(ResultsDirectory.DESIGN_STUDIES, ResultsFile.CODE)
    write_record(code_path, code)
    added.append(_entry(code_path, EvidenceClass.PROSPECTIVE_STUDY))
    _merge_manifest(
        paths.results_file(ResultsDirectory.DESIGN_STUDIES, ResultsFile.MANIFEST), mode, added
    )
    record_study(
        paths,
        config,
        StudyRequest(
            study=StudyName.LARGE_FAMILY,
            mode=mode,
            experiments=config.experiments.large_family_experiments,
            evidence_class=EvidenceClass.PROSPECTIVE_STUDY,
            code=code,
            artifacts=tuple(added),
        ),
    )
    return PromotionDecision(state=PromotionState.PROMOTED, blocks=())


def _promote_pair(
    paths: Paths,
    mode: ExecutionMode,
    output: PromotedOutput,
    directory: ResultsDirectory = ResultsDirectory.DESIGN_STUDIES,
) -> list[ManifestEntry]:
    source = paths.analysis_file(mode, output.artifact)
    return [
        _copy(
            source,
            paths.results_file(directory, output.artifact),
            output.evidence_class,
        ),
        _write_csv(
            pl.read_parquet(source),
            paths.results_file(directory, f"{Path(output.artifact).stem}{FileSuffix.CSV}"),
            output.evidence_class,
        ),
    ]


@logs.stage
def promote_design_study(
    paths: Paths, config: Config, mode: ExecutionMode, request: DesignPromotion
) -> PromotionDecision:
    temporal = mode is ExecutionMode.TEMPORAL and request.study is StudyName.TEMPORAL
    if not temporal and (
        mode is not ExecutionMode.DESIGN_STUDIES or request.study is StudyName.TEMPORAL
    ):
        return PromotionDecision(
            state=PromotionState.BLOCKED, blocks=(PromotionBlock.NOT_DESIGN_STUDIES,)
        )
    if temporal and request.evidence_class is not EvidenceClass.POST_HOC_DIAGNOSTIC:
        return PromotionDecision(
            state=PromotionState.BLOCKED, blocks=(PromotionBlock.INVALID_EVIDENCE_CLASS,)
        )
    blocks = _study_blocks(paths, config, mode, request.experiments, request.index_artifact)
    if blocks:
        return PromotionDecision(state=PromotionState.BLOCKED, blocks=blocks)
    if temporal and any(
        set(row_level_columns()) & set(pl.read_parquet(paths.analysis_file(mode, artifact)).columns)
        for artifact in (request.index_artifact, *request.artifacts)
    ):
        return PromotionDecision(
            state=PromotionState.BLOCKED, blocks=(PromotionBlock.ROW_LEVEL_DATA,)
        )
    index = pl.read_parquet(paths.analysis_file(mode, request.index_artifact))
    directory = ResultsDirectory.TEMPORAL if temporal else ResultsDirectory.DESIGN_STUDIES
    added: list[ManifestEntry] = []
    for artifact in (request.index_artifact, *request.artifacts):
        added += _promote_pair(
            paths,
            mode,
            PromotedOutput(artifact=artifact, evidence_class=request.evidence_class),
            directory,
        )
    code = _code(paths, index, mode)
    code_path = paths.results_file(directory, request.code_file)
    write_record(code_path, code)
    added.append(_entry(code_path, request.evidence_class))
    if temporal:
        provenance_path = paths.results_file(directory, ResultsFile.RUN_PROVENANCE)
        write_record(provenance_path, _run_provenance(paths, index, mode))
        added.append(_entry(provenance_path, request.evidence_class))
    _merge_manifest(paths.results_file(directory, ResultsFile.MANIFEST), mode, added)
    record_study(
        paths,
        config,
        StudyRequest(
            study=request.study,
            mode=mode,
            experiments=request.experiments,
            evidence_class=request.evidence_class,
            code=code,
            artifacts=tuple(added),
        ),
    )
    return PromotionDecision(state=PromotionState.PROMOTED, blocks=())


def _data_fingerprints(paths: Paths, study: StudyName) -> DataFingerprints:
    return data_fingerprints(paths, study in (StudyName.REPRESENTATION, StudyName.DIAGNOSTICS))


@logs.stage
def record_study(paths: Paths, config: Config, request: StudyRequest) -> None:
    target = paths.results_root_file(ResultsFile.STUDY_PROVENANCE)
    kept = read_record(target, StudyRegistry).studies if target.is_file() else ()
    experiments = config.experiments.experiments
    entry = StudyProvenance(
        name=request.study,
        mode=request.mode,
        seeds=tuple(
            sorted(
                {
                    seed
                    for experiment in request.experiments
                    for seed in config.seeds_for(experiment, request.mode)
                }
            )
        ),
        evidence_class=request.evidence_class,
        config_fingerprint=config.fingerprint(),
        run_fingerprints=tuple(
            RunConfigFingerprint(
                experiment=experiment,
                fingerprint=config.run_fingerprint(experiments[experiment], request.mode),
            )
            for experiment in request.experiments
        ),
        data=_data_fingerprints(paths, request.study),
        code=request.code,
        artifacts=request.artifacts,
    )
    order = list(StudyName)
    studies = sorted(
        [*(study for study in kept if study.name is not request.study), entry],
        key=lambda study: order.index(study.name),
    )
    write_record(target, StudyRegistry(studies=tuple(studies)))


def _code(paths: Paths, index: RunIndexTable, mode: ExecutionMode) -> CodeProvenance:
    executions = [record.manifest.execution for record in _run_provenance(paths, index, mode).runs]
    revisions = {execution.revision for execution in executions if execution is not None}
    if not executions or any(execution is None for execution in executions):
        revision = ExecutionRevisionLabel.NOT_RECORDED
    elif len(revisions) != 1:
        revision = ExecutionRevisionLabel.MULTIPLE
    else:
        revision = next(iter(revisions))
    return CodeProvenance(
        execution_revision=revision,
        analysis_revision=git_revision(paths),
        analysis_sources_clean=sources_are_clean(paths),
    )


@logs.stage
def promote_diagnostics(
    paths: Paths, config: Config, mode: ExecutionMode, request: DesignPromotion
) -> PromotionDecision:
    if mode is not ExecutionMode.DESIGN_STUDIES:
        return PromotionDecision(
            state=PromotionState.BLOCKED, blocks=(PromotionBlock.NOT_DESIGN_STUDIES,)
        )
    blocks = _study_blocks(paths, config, mode, request.experiments, request.index_artifact)
    if blocks:
        return PromotionDecision(state=PromotionState.BLOCKED, blocks=blocks)
    index = pl.read_parquet(paths.analysis_file(mode, request.index_artifact))
    added: list[ManifestEntry] = []
    added += _promote_pair(
        paths,
        mode,
        PromotedOutput(
            artifact=request.index_artifact,
            evidence_class=EvidenceClass.PROSPECTIVE_STUDY,
        ),
    )
    for output in request.outputs:
        added += _promote_pair(paths, mode, output)
    run_provenance_path = paths.results_file(
        ResultsDirectory.DESIGN_STUDIES, ResultsFile.RUN_PROVENANCE
    )
    write_record(run_provenance_path, _run_provenance(paths, index, mode))
    added.append(_entry(run_provenance_path, EvidenceClass.PROSPECTIVE_STUDY))
    code = _code(paths, index, mode)
    code_path = paths.results_file(ResultsDirectory.DESIGN_STUDIES, request.code_file)
    write_record(code_path, code)
    added.append(_entry(code_path, EvidenceClass.POST_HOC_DIAGNOSTIC))
    _merge_manifest(
        paths.results_file(ResultsDirectory.DESIGN_STUDIES, ResultsFile.MANIFEST), mode, added
    )
    record_study(
        paths,
        config,
        StudyRequest(
            study=request.study,
            mode=mode,
            experiments=request.experiments,
            evidence_class=EvidenceClass.POST_HOC_DIAGNOSTIC,
            code=code,
            artifacts=tuple(added),
        ),
    )
    return PromotionDecision(state=PromotionState.PROMOTED, blocks=())


def _copy_confirmatory_artifacts(paths: Paths, mode: ExecutionMode) -> list[ManifestEntry]:
    entries: list[ManifestEntry] = []
    for artifact in evidence_files():
        entries.append(
            _copy(
                paths.analysis_file(mode, artifact),
                paths.results_file(ResultsDirectory.EVIDENCE, artifact),
                EvidenceClass.CONFIRMATORY_SEEDS,
            )
        )
    for artifact in statistics_files():
        entries.append(
            _copy(
                paths.statistics_file(mode, artifact),
                paths.results_file(ResultsDirectory.STATISTICS, artifact),
                EvidenceClass.CONFIRMATORY_SEEDS,
            )
        )
    return entries


def _write_confirmatory_provenance(
    paths: Paths, config: Config, mode: ExecutionMode, index: RunIndexTable
) -> list[ManifestEntry]:
    entries: list[ManifestEntry] = []
    write_record(
        paths.results_file(ResultsDirectory.PROVENANCE, ResultsFile.SOURCE_DATA),
        SourceProvenance(
            lamda=read_record(
                paths.source_file(DatasetName.LAMDA, Artifact.FINGERPRINT), SourceFingerprint
            ).fingerprint,
            androzoo=read_record(
                paths.source_file(DatasetName.ANDROZOO, Artifact.FINGERPRINT), SourceFingerprint
            ).fingerprint,
        ),
    )
    source_path = paths.results_file(ResultsDirectory.PROVENANCE, ResultsFile.SOURCE_DATA)
    entries.append(_entry(source_path, EvidenceClass.CONFIRMATORY_SEEDS))
    write_record(
        paths.results_file(ResultsDirectory.PROVENANCE, ResultsFile.PROTOCOL),
        ProtocolProvenance(config=config.fingerprint()),
    )
    protocol_path = paths.results_file(ResultsDirectory.PROVENANCE, ResultsFile.PROTOCOL)
    entries.append(_entry(protocol_path, EvidenceClass.CONFIRMATORY_SEEDS))
    first = index.filter(pl.col(Column.STATUS) == RunStatus.COMPLETED).row(0, named=True)
    manifest = read_record(
        paths.run_file(
            RunKey(
                mode=mode,
                experiment=first[Column.EXPERIMENT],
                seed=first[Column.SEED],
                salt=first[Column.SALT],
            ),
            Artifact.MANIFEST,
        ),
        RunManifest,
    )
    write_record(
        paths.results_file(ResultsDirectory.PROVENANCE, ResultsFile.ENVIRONMENT),
        manifest.environment,
    )
    environment_path = paths.results_file(ResultsDirectory.PROVENANCE, ResultsFile.ENVIRONMENT)
    entries.append(_entry(environment_path, EvidenceClass.CONFIRMATORY_SEEDS))
    code = _code(paths, index, mode)
    write_record(paths.results_file(ResultsDirectory.PROVENANCE, ResultsFile.CODE), code)
    code_path = paths.results_file(ResultsDirectory.PROVENANCE, ResultsFile.CODE)
    entries.append(_entry(code_path, EvidenceClass.CONFIRMATORY_SEEDS))
    run_provenance_path = paths.results_file(
        ResultsDirectory.PROVENANCE, ResultsFile.RUN_PROVENANCE
    )
    write_record(run_provenance_path, _run_provenance(paths, index, mode))
    entries.append(_entry(run_provenance_path, EvidenceClass.CONFIRMATORY_SEEDS))
    return entries


@logs.stage
def promote(paths: Paths, config: Config, mode: ExecutionMode) -> PromotionDecision:
    if mode is ExecutionMode.PERMUTATION_CONTROL:
        return _promote_permutation_control(paths, config, mode)
    blocks = promotion_blocks(paths, config, mode)
    if blocks:
        return PromotionDecision(state=PromotionState.BLOCKED, blocks=blocks)
    entries = _copy_confirmatory_artifacts(paths, mode)
    index = pl.read_parquet(paths.analysis_file(mode, Artifact.RUN_INDEX))
    entries.append(
        _write_csv(
            index,
            paths.results_file(ResultsDirectory.GATES, ResultsFile.SEED_STATUS),
            EvidenceClass.CONFIRMATORY_SEEDS,
        )
    )
    for table in ReportTable:
        entries.append(
            _copy(
                paths.report_table_file(mode, table),
                paths.results_file(
                    ResultsDirectory.TABLES, paths.report_table_file(mode, table).name
                ),
                EvidenceClass.CONFIRMATORY_SEEDS,
            )
        )
    for figure in ReportFigure:
        for suffix in (FileSuffix.PDF, FileSuffix.PNG):
            source = paths.report_figure_file(mode, figure, suffix)
            entries.append(
                _copy(
                    source,
                    paths.results_file(ResultsDirectory.FIGURES, source.name),
                    EvidenceClass.CONFIRMATORY_SEEDS,
                )
            )
    entries.extend(_write_confirmatory_provenance(paths, config, mode, index))
    write_record(
        paths.results_root_file(ResultsFile.MANIFEST),
        ResultsManifest(mode=mode, files=tuple(entries)),
    )
    return PromotionDecision(state=PromotionState.PROMOTED, blocks=())


def _figure_class(figure: EvidenceFigure) -> EvidenceClass:
    if figure is EvidenceFigure.FPR_CLIENT_DIAGNOSTICS:
        return EvidenceClass.POST_HOC_DIAGNOSTIC
    return EvidenceClass.PROSPECTIVE_STUDY


@logs.stage
def promote_evidence_figures(paths: Paths) -> PromotionDecision:
    manifest_file = paths.results_root_file(ResultsFile.MANIFEST)
    if not manifest_file.is_file():
        return PromotionDecision(
            state=PromotionState.BLOCKED, blocks=(PromotionBlock.NOT_CONFIRMATORY,)
        )
    added: list[ManifestEntry] = []
    for figure in EvidenceFigure:
        for suffix in (FileSuffix.PDF, FileSuffix.PNG):
            source = paths.evidence_figure_file(figure, suffix)
            added.append(
                _copy(
                    source,
                    paths.results_file(ResultsDirectory.FIGURES, source.name),
                    _figure_class(figure),
                )
            )
    _merge_manifest(manifest_file, ExecutionMode.CONFIRMATORY, added)
    return PromotionDecision(state=PromotionState.PROMOTED, blocks=())


def evidence_statistics_files() -> tuple[Artifact, ...]:
    return (
        Artifact.EVIDENCE_LEVELS,
        Artifact.EVIDENCE_EFFECTS,
        Artifact.EVIDENCE_INFERENCE,
        Artifact.EVIDENCE_LEARNER_CONTRASTS,
        Artifact.EVIDENCE_EXPERIMENT_CONTRASTS,
        Artifact.EVIDENCE_DENOMINATORS,
        Artifact.EVIDENCE_FAMILY_REMOVAL,
        Artifact.EVIDENCE_FOCAL_LEVELS,
        Artifact.EVIDENCE_FOCAL_EFFECTS,
        Artifact.EVIDENCE_OPERATING,
        Artifact.EVIDENCE_CALIBRATION,
    )


@logs.stage
def publish_evidence_statistics(paths: Paths, config: Config) -> PromotionDecision:
    keys = saved_evidence.saved_run_keys(paths, config)
    if not keys:
        return PromotionDecision(
            state=PromotionState.BLOCKED, blocks=(PromotionBlock.RUNS_INCOMPLETE,)
        )
    tables = saved_evidence.evidence_tables(paths, config, keys)
    for artifact, table in tables.items():
        write_table(table, paths.analysis_file(ExecutionMode.CONFIRMATORY, artifact))
    return promote_evidence_statistics(paths, tuple(tables))


@logs.stage
def promote_evidence_statistics(paths: Paths, produced: tuple[Artifact, ...]) -> PromotionDecision:
    added: list[ManifestEntry] = []
    for artifact in produced:
        added += _promote_pair(
            paths,
            ExecutionMode.CONFIRMATORY,
            PromotedOutput(artifact=artifact, evidence_class=EvidenceClass.POST_HOC_DIAGNOSTIC),
            ResultsDirectory.EVIDENCE_STATISTICS,
        )
    _merge_manifest(
        paths.results_file(ResultsDirectory.EVIDENCE_STATISTICS, ResultsFile.MANIFEST),
        ExecutionMode.CONFIRMATORY,
        added,
    )
    return PromotionDecision(state=PromotionState.PROMOTED, blocks=())


def _manifests(paths: Paths) -> list[ResultsManifest]:
    return [
        read_record(target, ResultsManifest)
        for target in (
            paths.results_root_file(ResultsFile.MANIFEST),
            paths.results_file(ResultsDirectory.PERMUTATION_CONTROL, ResultsFile.MANIFEST),
            paths.results_file(ResultsDirectory.DESIGN_STUDIES, ResultsFile.MANIFEST),
            paths.results_file(ResultsDirectory.TEMPORAL, ResultsFile.MANIFEST),
            paths.results_file(ResultsDirectory.EVIDENCE_STATISTICS, ResultsFile.MANIFEST),
        )
        if target.is_file()
    ]


def _expected_evidence(paths: Paths) -> ResultNames:
    names = [
        paths.results_entry(ResultsDirectory.EVIDENCE, artifact) for artifact in evidence_files()
    ]
    names += [
        paths.results_entry(ResultsDirectory.STATISTICS, artifact)
        for artifact in statistics_files()
    ]
    names += [
        paths.results_entry(ResultsDirectory.TABLES, f"{table}{FileSuffix.CSV}")
        for table in ReportTable
    ]
    names += [
        paths.results_entry(ResultsDirectory.FIGURES, f"{figure}{suffix}")
        for figure in ReportFigure
        for suffix in (FileSuffix.PDF, FileSuffix.PNG)
    ]
    names += [
        paths.results_entry(ResultsDirectory.TEMPORAL, artifact)
        for artifact in (
            Artifact.RUN_INDEX,
            Artifact.COLLABORATION_DECOMPOSITION,
            Artifact.PAIRED_EFFECTS,
            Artifact.TEMPORAL_TRADEOFF,
            Artifact.ANCHORED_WORST_CLIENT,
            Artifact.OPERATING_CALIBRATION,
            ResultsFile.TEMPORAL_CODE,
            ResultsFile.RUN_PROVENANCE,
        )
    ]
    names += [
        paths.results_entry(ResultsDirectory.FIGURES, f"{figure}{suffix}")
        for figure in EvidenceFigure
        for suffix in (FileSuffix.PDF, FileSuffix.PNG)
    ]
    names += [
        paths.results_entry(ResultsDirectory.EVIDENCE_STATISTICS, artifact)
        for artifact in evidence_statistics_files()
    ]
    return names


def _unlisted_allowed(paths: Paths) -> ResultNames:
    return [
        paths.results_entry(ResultsDirectory.PERMUTATION_CONTROL, ResultsFile.MANIFEST),
        paths.results_entry(ResultsDirectory.DESIGN_STUDIES, ResultsFile.MANIFEST),
        paths.results_entry(ResultsDirectory.TEMPORAL, ResultsFile.MANIFEST),
        paths.results_entry(ResultsDirectory.EVIDENCE_STATISTICS, ResultsFile.MANIFEST),
        *(
            paths.results_name(name)
            for name in (
                ResultsFile.MANIFEST,
                ResultsFile.STUDY_PROVENANCE,
                ResultsFile.VALIDATION,
            )
        ),
    ]


@logs.stage
def validate_results(paths: Paths) -> ValidationRecords:
    entries = [entry for manifest in _manifests(paths) for entry in manifest.files]
    listed = {entry.name for entry in entries}
    changed = [
        entry
        for entry in entries
        if not paths.results_at(entry.name).is_file()
        or fingerprint_file(paths.results_at(entry.name)) != entry.digest
    ]
    stray = [
        name
        for name in paths.results_listing()
        if name not in listed | set(_unlisted_allowed(paths))
    ]
    provenance = paths.results_root_file(ResultsFile.STUDY_PROVENANCE)
    recorded: set[StudyName] = (
        {study.name for study in read_record(provenance, StudyRegistry).studies}
        if provenance.is_file()
        else set()
    )
    missing = [name for name in _expected_evidence(paths) if name not in listed]
    code_file = paths.results_file(ResultsDirectory.PROVENANCE, ResultsFile.CODE)
    code = read_record(code_file, CodeProvenance) if code_file.is_file() else None
    records = [
        ValidationRecord(
            check=ValidationCheck.RESULTS_DIGESTS_MATCH,
            passed=len(entries) > 0 and not changed,
            detail=DetailMessage.RESULTS_DIGESTS.format(entries=len(entries), bad=len(changed)),
        ),
        ValidationRecord(
            check=ValidationCheck.RESULTS_NO_STRAY_FILES,
            passed=not stray,
            detail=DetailMessage.RESULTS_STRAY.format(count=len(stray)),
        ),
        ValidationRecord(
            check=ValidationCheck.RESULTS_STUDIES_RECORDED,
            passed=recorded == set(StudyName),
            detail=DetailMessage.RESULTS_STUDIES.format(
                recorded=len(recorded), expected=len(StudyName)
            ),
        ),
        ValidationRecord(
            check=ValidationCheck.RESULTS_CONFIRMATORY_COMPLETE,
            passed=not missing,
            detail=DetailMessage.RESULTS_CONFIRMATORY.format(missing=len(missing)),
        ),
        ValidationRecord(
            check=ValidationCheck.RESULTS_SOURCES_CLEAN,
            passed=code is not None and code.analysis_sources_clean,
            detail=DetailMessage.RESULTS_SOURCES.format(
                revision=None if code is None else code.analysis_revision,
                clean=None if code is None else code.analysis_sources_clean,
            ),
        ),
    ]
    write_record(
        paths.results_root_file(ResultsFile.VALIDATION),
        ValidationDocument(validations=tuple(records)),
    )
    return tuple(records)


def _executions(paths: Paths, config: Config) -> list[ExecutionRecord | None]:
    return [
        read_record(paths.run_file(state.key, Artifact.MANIFEST), RunManifest).execution
        for state in planning.campaign_states(paths, config)
    ]


def _current_run_inputs(paths: Paths, config: Config, key: RunKey) -> Passed:
    try:
        manifest = read_record(paths.run_file(key, Artifact.MANIFEST), RunManifest)
        return run_inputs_match(paths, config, key, manifest)
    except (OSError, ValidationError) as error:
        logs.warning(
            LogEvent.CHECK_REJECTED,
            {
                LogField.EXPERIMENT: key.experiment,
                LogField.SEED: key.seed,
                LogField.ERROR: f"{error}",
            },
        )
        return False


@logs.stage
def require_final_state(paths: Paths, config: Config) -> None:
    states = planning.campaign_states(paths, config)
    unfinished = [
        state for state in states if state.status is not RunStatus.COMPLETED or not state.intact
    ]
    if unfinished:
        raise CtkError(
            FailureReason.NO_COMPLETED_RUNS,
            ErrorMessage.RUNS_NOT_COMPLETE.format(missing=len(unfinished), expected=len(states)),
        )
    if not sources_are_clean(paths):
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.SOURCES_DIRTY)
    executions = _executions(paths, config)
    recorded = [record for record in executions if record is not None]
    if len(recorded) != len(states):
        missing = abs(len(states) - len(recorded))
        logs.warning(LogEvent.RUNS_WITHOUT_EXECUTION_RECORD, {LogField.COUNT: missing})
        raise CtkError(
            FailureReason.SOURCE_STATE, ErrorMessage.RUN_EXECUTIONS_MISSING.format(count=missing)
        )
    dirty = [record for record in recorded if not record.sources_clean]
    if dirty:
        raise CtkError(
            FailureReason.SOURCE_STATE, ErrorMessage.RUN_SOURCES_DIRTY.format(count=len(dirty))
        )
    revisions = {record.revision for record in recorded}
    if len(revisions) > 1:
        raise CtkError(
            FailureReason.SOURCE_STATE,
            ErrorMessage.RUN_REVISIONS_DIFFER.format(count=len(revisions)),
        )
    revision = git_revision(paths)
    if revisions and revisions != {revision}:
        raise CtkError(
            FailureReason.SOURCE_STATE,
            ErrorMessage.RUN_REVISION_MISMATCH.format(
                run_revision=next(iter(revisions)), analysis_revision=revision
            ),
        )
    invalid = sum(not run_sources_match(paths, state.key) for state in states)
    if invalid:
        raise CtkError(
            FailureReason.SOURCE_STATE, ErrorMessage.RUN_SNAPSHOTS_INVALID.format(count=invalid)
        )
    invalid_inputs = sum(not _current_run_inputs(paths, config, state.key) for state in states)
    if invalid_inputs:
        raise CtkError(
            FailureReason.SOURCE_STATE, ErrorMessage.RUN_INPUTS_INVALID.format(count=invalid_inputs)
        )
