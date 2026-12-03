import platform
import shutil
import sys
from datetime import UTC, datetime
from importlib.metadata import version
from uuid import uuid4

import polars as pl
import torch
from pydantic import ValidationError

from ctk_android import logs
from ctk_android.analysis.design_effects import (
    design_experiments,
    matched_replacement_effects,
    matched_replacement_summary,
)
from ctk_android.analysis.statistics import inference_sensitivity_table
from ctk_android.config import Config, load_config
from ctk_android.data.cache import data_fingerprints, fingerprint_file, write_record, write_table
from ctk_android.enums import (
    Artifact,
    Column,
    DatasetName,
    Device,
    DiagnosticColumn,
    ErrorMessage,
    EvidenceClass,
    ExecutionMode,
    ExperimentDesign,
    ExperimentName,
    FailureReason,
    LogEvent,
    LogField,
    MatchedProvisionalField,
    PartitionComparisonStatus,
    PartitionEvidenceStatus,
    PartitionSourceStatus,
    RunStatus,
    TrackedPackage,
)
from ctk_android.experiment import planning
from ctk_android.logs import Stopwatch
from ctk_android.paths import Paths
from ctk_android.provenance import git_revision, run_sources_match, sources_are_clean
from ctk_android.reporting import evidence as saved_evidence
from ctk_android.reporting.artifacts import collect_evidence, validated_manifest
from ctk_android.reporting.partition_comparison import partition_report, temporal_pair_rows
from ctk_android.reporting.tables import operating_calibration
from ctk_android.types import (
    ArtifactOutputs,
    CtkError,
    Directory,
    EnvironmentRecord,
    EvidenceManifest,
    File,
    MatchedProvisionalReport,
    Message,
    PartitionKey,
    PartitionReportRecord,
    ProvisionalReportManifest,
    RunKey,
    RunManifest,
    RunPairs,
    WorkingSourceFile,
)
from ctk_android.workflows.operations import (
    audit_matched_reference,
    prepare_temporal_permissions_locked,
)


def _matched_input_files(paths: Paths, config: Config, keys: tuple[RunKey, ...]) -> list[File]:
    mode = ExecutionMode.DESIGN_STUDIES
    files = [
        paths.plan_file(mode, artifact)
        for artifact in (Artifact.RUN_MATRIX, Artifact.FAMILY_ASSIGNMENTS)
    ]
    files.extend(
        paths.source_file(dataset, Artifact.FINGERPRINT)
        for dataset in (DatasetName.LAMDA, DatasetName.ANDROZOO)
    )
    for key in keys:
        spec = config.experiments.experiments[key.experiment]
        partition = PartitionKey(
            seed=key.seed,
            salt=key.salt,
            grouping=spec.grouping,
            profile=spec.eligibility,
            selection=spec.partition_selection,
        )
        files.extend(
            [
                paths.provenance_file(paths.partition_dir_for(partition, spec.representation)),
                paths.provenance_file(paths.run_dir(key)),
                *(
                    paths.run_file(key, artifact)
                    for artifact in (
                        Artifact.STATUS,
                        Artifact.MANIFEST,
                        Artifact.VALIDATION,
                        Artifact.EXPOSURE,
                        Artifact.NOVELTY,
                        Artifact.REPLACEMENT_DIAGNOSTICS,
                    )
                ),
                *(
                    paths.run_metric_file(key, artifact)
                    for artifact in (
                        Artifact.SUMMARY,
                        Artifact.CLIENT_METRICS,
                        Artifact.FAMILY_METRICS,
                        Artifact.OPERATING_POINTS,
                    )
                ),
            ]
        )
    return sorted(set(files))


def _invalid_run_blocker(
    paths: Paths, config: Config, completed: tuple[RunKey, ...]
) -> Message | None:
    for key in completed:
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
            return ErrorMessage.MATCHED_PROVISIONAL_INVALID.format(path=paths.run_dir(key))
    return None


def _require_matched_inputs(
    paths: Paths, files: list[File], inputs: tuple[WorkingSourceFile, ...]
) -> None:
    if any(fingerprint_file(file) != item.digest for file, item in zip(files, inputs, strict=True)):
        raise CtkError(
            FailureReason.SOURCE_STATE,
            ErrorMessage.SOURCE_CHANGED_DURING_SNAPSHOT.format(path=paths.root),
        )


def _write_matched_outputs(
    paths: Paths,
    directory: Directory,
    files: list[File],
    inputs: tuple[WorkingSourceFile, ...],
    outputs: ArtifactOutputs,
) -> tuple[WorkingSourceFile, ...]:
    _require_matched_inputs(paths, files, inputs)
    for artifact, table in outputs:
        write_table(table, paths.working_file(directory, artifact))
    _require_matched_inputs(paths, files, inputs)
    return tuple(
        WorkingSourceFile(
            name=paths.working_file(directory, artifact).relative_to(paths.root).as_posix(),
            digest=fingerprint_file(paths.working_file(directory, artifact)),
        )
        for artifact, _ in outputs
    )


@logs.stage
def matched_provisional_report(
    paths: Paths, config: Config, directory: Directory
) -> MatchedProvisionalReport:
    mode = ExecutionMode.DESIGN_STUDIES
    experiments = design_experiments(config, ExperimentDesign.MATCHED_REPLACEMENT, mode)
    keys = tuple(key for key in config.mode_keys(mode) if key.experiment in experiments)
    states = tuple(planning.run_state(paths, key) for key in keys)
    completed = tuple(
        state.key for state in states if state.status is RunStatus.COMPLETED and state.intact
    )
    result = MatchedProvisionalReport(
        status=PartitionEvidenceStatus.INCOMPLETE,
        evidence_class=EvidenceClass.POST_HOC_DIAGNOSTIC,
        expected=len(keys),
        completed=len(completed),
        states=states,
        sources_match_current=None,
        blocker=None,
        inputs=(),
        outputs=(),
    )
    if not completed:
        status = (
            PartitionEvidenceStatus.NOT_RUN
            if all(state.status is RunStatus.INCOMPLETE and state.intact for state in states)
            else PartitionEvidenceStatus.INCOMPLETE
        )
        return result.model_copy(update={Column.STATUS: status})
    files = _matched_input_files(paths, config, completed)
    missing = next((file for file in files if not file.is_file()), None)
    if missing is not None:
        return result.model_copy(
            update={
                MatchedProvisionalField.BLOCKER: ErrorMessage.MATCHED_PROVISIONAL_MISSING.format(
                    path=missing
                )
            }
        )
    inputs = tuple(
        WorkingSourceFile(
            name=file.relative_to(paths.root).as_posix(), digest=fingerprint_file(file)
        )
        for file in files
    )
    blocker = _invalid_run_blocker(paths, config, completed)
    if blocker is not None:
        return result.model_copy(
            update={
                MatchedProvisionalField.BLOCKER: blocker,
                MatchedProvisionalField.INPUTS: inputs,
            }
        )
    evidence = collect_evidence(paths, config, mode, fairness=False, only=experiments)
    effects = matched_replacement_effects(evidence.families, config, experiments)
    complete = (
        len(completed) == len(keys)
        and evidence.index.height == len(keys)
        and evidence.index.filter(pl.col(Column.STATUS) != RunStatus.COMPLETED).is_empty()
    )
    summary = (
        matched_replacement_summary(effects, config)
        if complete and effects.height
        else pl.DataFrame()
    )
    outputs = (
        (Artifact.CONTROLS_MATCHED_INDEX, evidence.index),
        (Artifact.CONTROLS_MATCHED_SEEDS, effects),
        (Artifact.CONTROLS_MATCHED_EFFECTS, summary),
        (
            Artifact.CONTROLS_MATCHED_CALIBRATION,
            operating_calibration(paths, config, mode, evidence.index),
        ),
    )
    generated = _write_matched_outputs(paths, directory, files, inputs, outputs)
    return result.model_copy(
        update={
            Column.STATUS: PartitionEvidenceStatus.COMPLETE
            if complete and summary.height
            else PartitionEvidenceStatus.INCOMPLETE,
            MatchedProvisionalField.SOURCE_MATCHES_CURRENT: all(
                run_sources_match(paths, key) for key in completed
            ),
            MatchedProvisionalField.BLOCKER: ErrorMessage.MATCHED_PROVISIONAL_NO_CELLS
            if complete and not summary.height
            else None,
            MatchedProvisionalField.INPUTS: inputs,
            MatchedProvisionalField.OUTPUTS: generated,
        }
    )


def _temporal_run_pairs(config: Config) -> RunPairs:
    chronological_keys = config.campaign_keys(ExperimentName.TEMPORAL_PERMISSIONS)
    reference_keys = config.campaign_keys(ExperimentName.TEMPORAL_REFERENCE)
    pairs: RunPairs = tuple(
        (chronological, reference)
        for chronological in chronological_keys
        for reference in reference_keys
        if chronological.seed == reference.seed and chronological.salt == reference.salt
    )
    if (
        len(pairs) != len(chronological_keys)
        or len(pairs) != len(reference_keys)
        or len({(key.seed, key.salt) for key, _ in pairs}) != len(chronological_keys)
        or len({(key.seed, key.salt) for _, key in pairs}) != len(reference_keys)
    ):
        raise CtkError(FailureReason.SCHEMA_MISMATCH, ErrorMessage.PARTITION_SCORES_INCONSISTENT)
    return pairs


def _temporal_inputs(
    paths: Paths, pairs: RunPairs, manifests: tuple[RunManifest, ...]
) -> tuple[WorkingSourceFile, ...]:
    files = sorted(
        {
            paths.root / entry.name
            for manifest in manifests
            for entry in (*manifest.inputs, *manifest.outputs)
        }
        | {
            paths.run_file(key, artifact)
            for pair in pairs
            for key in pair
            for artifact in (Artifact.MANIFEST, Artifact.STATUS, Artifact.VALIDATION)
        }
    )
    return tuple(
        WorkingSourceFile(
            name=file.relative_to(paths.root).as_posix(), digest=fingerprint_file(file)
        )
        for file in files
    )


def _require_unchanged(
    paths: Paths, pairs: RunPairs, inputs: tuple[WorkingSourceFile, ...]
) -> None:
    if any(fingerprint_file(paths.root / item.name) != item.digest for item in inputs) or any(
        not run_sources_match(paths, key) for pair in pairs for key in pair
    ):
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.CAMPAIGN_SOURCE_CHANGED)


@logs.stage
def temporal_provisional_report(
    paths: Paths, config: Config, directory: Directory
) -> PartitionReportRecord:
    pairs = _temporal_run_pairs(config)
    states = tuple(planning.run_state(paths, key) for pair in pairs for key in pair)
    completed = sum(state.intact and state.status is RunStatus.COMPLETED for state in states)
    if not pairs or completed != len(states):
        return PartitionReportRecord(
            status=PartitionEvidenceStatus.NOT_RUN
            if all(state.intact and state.status is RunStatus.INCOMPLETE for state in states)
            else PartitionEvidenceStatus.INCOMPLETE,
            completed=completed,
            expected=len(states),
            states=states,
            inputs=(),
            output_digest=None,
        )
    manifests = tuple(validated_manifest(paths, config, key) for pair in pairs for key in pair)
    inputs = _temporal_inputs(paths, pairs, manifests)
    prepared = prepare_temporal_permissions_locked(paths, config.temporal_permissions())
    pair_rows = [
        temporal_pair_rows(
            paths,
            config,
            chronological,
            reference,
            prepared.study.table,
            audit_matched_reference(prepared, config, reference.seed),
        )
        for chronological, reference in pairs
    ]
    rows = [row for group in pair_rows for row in group]
    _require_unchanged(paths, pairs, inputs)
    output = paths.working_file(directory, Artifact.TEMPORAL_REFERENCE_COMPARISON)
    write_table(pl.DataFrame(rows, infer_schema_length=None), output)
    _require_unchanged(paths, pairs, inputs)
    return PartitionReportRecord(
        status=(
            PartitionEvidenceStatus.COMPLETE
            if all(
                any(
                    row.get(DiagnosticColumn.PARTITION_STATUS) is PartitionComparisonStatus.MATCHED
                    for row in group
                )
                for group in pair_rows
            )
            else PartitionEvidenceStatus.INCOMPLETE
        ),
        completed=completed,
        expected=len(states),
        states=states,
        inputs=inputs,
        output_digest=fingerprint_file(output),
        training_source_status=(
            PartitionSourceStatus.CLEAN_REVISIONS_RECORDED
            if all(
                item.execution is not None and item.execution.sources_clean for item in manifests
            )
            else PartitionSourceStatus.DIRTY_SOURCES_NOT_VERIFIED
        ),
    )


def run_provisional_report(
    paths: Paths, config: Config, evidence: Paths | None = None
) -> Directory:
    if evidence is not None:
        return run_evidence_report(paths, evidence)
    if not paths.working_source_complete(paths.working_source_files()):
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.WORKING_SOURCES_INCOMPLETE)
    with paths.workspace_lock():
        return _run_provisional_report_locked(paths, config)


def _run_provisional_report_locked(paths: Paths, config: Config) -> Directory:
    watch = Stopwatch()
    sources = paths.working_source_files()
    if not paths.working_source_complete(sources):
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.WORKING_SOURCES_INCOMPLETE)
    input_file = paths.analysis_file(
        ExecutionMode.CONFIRMATORY, Artifact.COLLABORATION_DECOMPOSITION
    )
    if not input_file.is_file():
        raise CtkError(
            FailureReason.NO_COMPLETED_RUNS,
            ErrorMessage.NO_EVIDENCE.format(mode=ExecutionMode.CONFIRMATORY),
        )
    directory = paths.working_directory(uuid4().hex)
    directory.mkdir(parents=True, exist_ok=False)
    inventory: list[WorkingSourceFile] = []
    for source in sources:
        digest = fingerprint_file(source)
        target = paths.working_source_file(directory, source)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        if fingerprint_file(source) != digest or fingerprint_file(target) != digest:
            raise CtkError(
                FailureReason.SOURCE_STATE,
                ErrorMessage.SOURCE_CHANGED_DURING_SNAPSHOT.format(path=source),
            )
        inventory.append(
            WorkingSourceFile(name=source.relative_to(paths.root).as_posix(), digest=digest)
        )
    if sources != paths.working_source_files() or any(
        fingerprint_file(source) != entry.digest
        for source, entry in zip(sources, inventory, strict=True)
    ):
        raise CtkError(
            FailureReason.SOURCE_STATE,
            ErrorMessage.SOURCE_CHANGED_DURING_SNAPSHOT.format(path=paths.root),
        )
    snapshot_root = paths.working_source_file(directory, paths.root)
    if load_config(Paths(snapshot_root)).fingerprint() != config.fingerprint():
        raise CtkError(
            FailureReason.SOURCE_STATE,
            ErrorMessage.SOURCE_CHANGED_DURING_SNAPSHOT.format(path=paths.root),
        )
    input_digest = fingerprint_file(input_file)
    decomposition = pl.read_parquet(input_file)
    if fingerprint_file(input_file) != input_digest:
        raise CtkError(
            FailureReason.SOURCE_STATE,
            ErrorMessage.SOURCE_CHANGED_DURING_SNAPSHOT.format(path=input_file),
        )
    output = paths.working_file(directory, Artifact.INFERENCE_SENSITIVITY)
    write_table(inference_sensitivity_table(decomposition, config), output)
    manifest = ProvisionalReportManifest(
        revision=git_revision(paths),
        sources_clean=sources_are_clean(paths),
        created_at=datetime.now(UTC),
        config=config.fingerprint(),
        source_files=tuple(inventory),
        input_digest=input_digest,
        output_digest=fingerprint_file(output),
        data=data_fingerprints(paths, False),
        environment=EnvironmentRecord(
            python=sys.version.split()[0],
            platform=platform.platform(),
            torch=torch.__version__,
            numpy=version(TrackedPackage.NUMPY),
            polars=version(TrackedPackage.POLARS),
            scikit_learn=version(TrackedPackage.SCIKIT_LEARN),
            device=Device.CPU,
        ),
        evidence_class=EvidenceClass.POST_HOC_DIAGNOSTIC,
        partition_sensitivity=partition_report(paths, config, directory),
        temporal_reference=temporal_provisional_report(paths, config, directory),
        matched_replacement=matched_provisional_report(paths, config, directory),
    )
    if sources != paths.working_source_files() or any(
        fingerprint_file(source) != entry.digest
        for source, entry in zip(sources, inventory, strict=True)
    ):
        raise CtkError(
            FailureReason.SOURCE_STATE,
            ErrorMessage.SOURCE_CHANGED_DURING_SNAPSHOT.format(path=paths.root),
        )
    write_record(paths.working_file(directory, Artifact.PROVISIONAL_MANIFEST), manifest)
    logs.info(LogEvent.PROVISIONAL_REPORT_WRITTEN, {LogField.SECONDS: watch.seconds()})
    return directory


@logs.stage
def run_evidence_report(paths: Paths, evidence: Paths) -> Directory:
    config = load_config(evidence)
    watch = Stopwatch()
    keys = saved_evidence.saved_run_keys(evidence, config)
    if not keys:
        raise CtkError(
            FailureReason.NO_COMPLETED_RUNS,
            ErrorMessage.NO_EVIDENCE.format(mode=ExecutionMode.CONFIRMATORY),
        )
    directory = paths.working_directory(uuid4().hex)
    directory.mkdir(parents=True, exist_ok=False)
    sources = tuple(
        WorkingSourceFile(
            name=file.relative_to(paths.root).as_posix(), digest=fingerprint_file(file)
        )
        for file in paths.working_source_files()
    )
    inputs = tuple(
        WorkingSourceFile(
            name=evidence.run_file(key, Artifact.MANIFEST).relative_to(evidence.root).as_posix(),
            digest=fingerprint_file(evidence.run_file(key, Artifact.MANIFEST)),
        )
        for key in keys
    )
    outputs = saved_evidence.evidence_tables(evidence, config, keys)
    for artifact, table in outputs.items():
        write_table(table, paths.working_file(directory, artifact))
    write_record(
        paths.working_file(directory, Artifact.EVIDENCE_MANIFEST),
        EvidenceManifest(
            revision=git_revision(paths),
            sources_clean=sources_are_clean(paths),
            created_at=datetime.now(UTC),
            source_files=sources,
            inputs=inputs,
            outputs=tuple(
                WorkingSourceFile(
                    name=artifact,
                    digest=fingerprint_file(paths.working_file(directory, artifact)),
                )
                for artifact in outputs
            ),
            evidence_class=EvidenceClass.POST_HOC_DIAGNOSTIC,
        ),
    )
    logs.info(LogEvent.PROVISIONAL_REPORT_WRITTEN, {LogField.SECONDS: watch.seconds()})
    return directory
