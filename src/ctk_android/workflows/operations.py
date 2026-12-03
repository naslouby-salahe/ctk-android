import hashlib
import sys

import numpy as np
import polars as pl
import torch

from ctk_android import logs
from ctk_android.config import Config
from ctk_android.data import partitions, preparation, representations
from ctk_android.data.cache import (
    fingerprint_file,
    fingerprint_model,
    fingerprint_table,
    temporal_input_inventory,
    write_record,
    write_table,
)
from ctk_android.enums import (
    Artifact,
    Column,
    DatasetName,
    DetailMessage,
    Device,
    Display,
    DoctorCheck,
    EligibilityProfile,
    ErrorMessage,
    ExecutionMode,
    ExperimentDesign,
    FailureReason,
    Grouping,
    LogEvent,
    LogField,
    PythonRequirement,
    Representation,
    RunStatus,
    Separator,
    Stage,
    TemporalPermission,
    TemporalReferenceMethod,
    ValidationCheck,
)
from ctk_android.experiment import planning
from ctk_android.logs import Stopwatch
from ctk_android.paths import Paths
from ctk_android.provenance import (
    executing_snapshot_digest,
    sources_are_clean,
    verify_snapshot_environment,
    working_source_digest,
)
from ctk_android.provenance import git_revision as repository_revision
from ctk_android.types import (
    CampaignStatus,
    CtkError,
    DoctorResult,
    File,
    Fingerprint,
    FixedPermissionsAudit,
    LogFields,
    PartitionKey,
    PlannedMatrix,
    PlannedRun,
    PlanSummary,
    PreprocessingSnapshot,
    RandomSeed,
    RunPlan,
    Stale,
    TargetPair,
    TemporalAudit,
    TemporalInputFingerprint,
    TemporalPreparedStudy,
    TemporalReferenceAudit,
    TemporalReferenceIdentity,
    TemporalReferencePlan,
    TemporalReferenceReport,
    ValidationRecord,
    WorkingSourceFile,
)
from ctk_android.workflows.preprocess import read_preprocessing_snapshot


def check_git_revision(paths: Paths) -> DoctorResult:
    revision = repository_revision(paths)
    return DoctorResult(
        check=DoctorCheck.GIT_REVISION,
        passed=revision != DetailMessage.NOT_A_CHECKOUT,
        detail=revision,
    )


def _raw_lamda(paths: Paths, config: Config) -> DoctorResult:
    files = paths.lamda_release_files(config.data.lamda_release)
    missing = [path for path in files if not path.is_file()]
    return DoctorResult(
        check=DoctorCheck.RAW_LAMDA,
        passed=not missing,
        detail=DetailMessage.FILE_COUNT.format(count=len(files), missing=len(missing)),
    )


def _clean_sources(paths: Paths) -> DoctorResult:
    clean = sources_are_clean(paths)
    return DoctorResult(
        check=DoctorCheck.GIT_SOURCES_CLEAN,
        passed=clean,
        detail=DetailMessage.SOURCES_CLEAN if clean else DetailMessage.SOURCES_DIRTY,
    )


def _raw_mcndroid(paths: Paths, config: Config) -> DoctorResult:
    if not config.experiments.needs_representations():
        return DoctorResult(
            check=DoctorCheck.RAW_MCNDROID,
            passed=True,
            detail=DetailMessage.MCNDROID_NOT_REQUIRED,
        )
    for kind in representations.kinds():
        try:
            representations.shards(paths, kind)
        except (CtkError, FileNotFoundError) as error:
            logs.warning(
                LogEvent.CHECK_REJECTED,
                {
                    LogField.DATASET: DatasetName.MCNDROID,
                    LogField.ERROR: f"{error}",
                },
            )
            return DoctorResult(
                check=DoctorCheck.RAW_MCNDROID,
                passed=False,
                detail=DetailMessage.MCNDROID_MISSING.format(
                    kind=kind, path=paths.raw_data(DatasetName.MCNDROID)
                ),
            )
    return DoctorResult(
        check=DoctorCheck.RAW_MCNDROID,
        passed=True,
        detail=DetailMessage.MCNDROID_FILES.format(kind=len(representations.kinds())),
    )


@logs.stage
def run_doctor(paths: Paths, config: Config) -> list[DoctorResult]:
    results = _checks(paths, config)
    for result in results:
        report = logs.info if result.passed else logs.warning
        report(
            LogEvent.DOCTOR_CHECKED,
            {
                LogField.CHECK: result.check,
                LogField.PASSED: result.passed,
                LogField.DETAIL: result.detail,
            },
        )
    return results


def _checks(paths: Paths, config: Config) -> list[DoctorResult]:
    archive = paths.androzoo_archive()
    device = Device.CUDA if torch.cuda.is_available() else Device.CPU
    return [
        DoctorResult(
            check=DoctorCheck.PYTHON_VERSION,
            passed=sys.version_info[:2] >= (PythonRequirement.MAJOR, PythonRequirement.MINOR),
            detail=sys.version.split()[0],
        ),
        DoctorResult(
            check=DoctorCheck.CONFIG_VALID,
            passed=True,
            detail=DetailMessage.CONFIG_FINGERPRINT.format(
                prefix=config.fingerprint()[: Display.FINGERPRINT_PREFIX]
            ),
        ),
        _raw_lamda(paths, config),
        DoctorResult(
            check=DoctorCheck.RAW_ANDROZOO,
            passed=archive.is_file(),
            detail=f"{archive}",
        ),
        _raw_mcndroid(paths, config),
        DoctorResult(
            check=DoctorCheck.COMPUTE_DEVICE,
            passed=device is config.project.device or device is Device.CPU,
            detail=DetailMessage.DEVICE.format(available=device, configured=config.project.device),
        ),
        check_git_revision(paths),
        _clean_sources(paths),
    ]


def run_status(paths: Paths, config: Config) -> CampaignStatus:
    status = planning.campaign_status(paths, config)
    logs.info(
        LogEvent.STATUS_SUMMARIZED,
        {LogField.RUNS: status.total.expected, LogField.COMPLETED: status.total.completed},
    )
    return status


def run_plan(paths: Paths, config: Config, mode: ExecutionMode) -> list[PlannedRun]:
    with paths.workspace_lock():
        return _run_plan_locked(paths, config, mode)


def _verify_plan_inputs(
    paths: Paths,
    config: Config,
    keys: RunPlan,
    recorded: PreprocessingSnapshot,
    temporal: TemporalPreparedStudy | None,
) -> None:
    expected = {item.name: item.digest for item in recorded.files}
    files = sorted({file for key in keys for file in planning.plan_input_files(paths, config, key)})
    if len(expected) != len(recorded.files):
        raise CtkError(
            FailureReason.SOURCE_STATE,
            ErrorMessage.STALE_PREPROCESSING.format(path=paths.preprocessing),
        )
    for file in files:
        if (
            not file.is_relative_to(paths.preprocessing)
            or not file.is_file()
            or expected.get(file.relative_to(paths.root).as_posix()) != fingerprint_file(file)
        ):
            raise CtkError(
                FailureReason.SOURCE_STATE, ErrorMessage.STALE_PREPROCESSING.format(path=file)
            )
    if temporal is not None:
        _verify_temporal_inputs(paths, recorded, temporal.inputs)


def _verify_temporal_inputs(
    paths: Paths, recorded: PreprocessingSnapshot, inputs: tuple[WorkingSourceFile, ...]
) -> None:
    expected = {item.name: item.digest for item in recorded.files}
    for item in inputs:
        file = paths.root / File(item.name)
        if file.is_relative_to(paths.preprocessing) and expected.get(item.name) != item.digest:
            raise CtkError(
                FailureReason.SOURCE_STATE, ErrorMessage.STALE_PREPROCESSING.format(path=file)
            )


def _plan_keys(
    paths: Paths,
    config: Config,
    mode: ExecutionMode,
    keys: RunPlan,
    temporal: TemporalPreparedStudy | None,
) -> PlannedMatrix:
    references: list[TemporalReferencePlan] = []
    planned: list[PlannedRun] = []
    for key in keys:
        spec = config.experiments.experiments[key.experiment]
        reference = (
            audit_matched_reference(temporal, config, key.seed)
            if temporal is not None and spec.design is ExperimentDesign.TEMPORAL_REFERENCE
            else None
        )
        if reference is not None:
            matched = planning.temporal_reference_plan(reference)
            if matched not in references:
                references.append(matched)
        planned.append(
            planning.plan_run(
                paths, config, key.experiment, mode, key.seed, key.salt, temporal, reference
            )
        )
    return PlannedMatrix(planned, references)


def _log_planned(planned: list[PlannedRun]) -> None:
    for run in planned:
        fields: LogFields = {
            LogField.EXPERIMENT: run.key.experiment,
            LogField.SEED: run.key.seed,
            LogField.SALT: run.key.salt,
            LogField.TARGETS: len(run.targets),
        }
        if run.status is RunStatus.INFEASIBLE:
            logs.warning(LogEvent.RUN_PLANNED_INFEASIBLE, {**fields, LogField.REASON: run.reason})
        else:
            logs.debug(LogEvent.RUN_PLANNED, fields)


def _write_plan_tables(paths: Paths, mode: ExecutionMode, planned: list[PlannedRun]) -> None:
    write_table(
        pl.DataFrame(
            [
                {
                    Column.EXPERIMENT: run.key.experiment,
                    Column.SEED: run.key.seed,
                    Column.SALT: run.key.salt,
                    Column.TARGET_CLIENT: len(run.targets),
                    Column.STATUS: run.status,
                    Column.REASON: run.reason,
                }
                for run in planned
            ]
        ),
        paths.plan_file(mode, Artifact.RUN_MATRIX),
    )
    write_table(
        pl.DataFrame(
            [
                {
                    Column.EXPERIMENT: run.key.experiment,
                    Column.SEED: run.key.seed,
                    Column.SALT: run.key.salt,
                    Column.CLIENT: pair.client,
                    Column.FAMILY: pair.family,
                }
                for run in planned
                for pair in run.targets
            ],
            schema={
                Column.EXPERIMENT: pl.String,
                Column.SEED: pl.Int64,
                Column.SALT: pl.Int64,
                Column.CLIENT: pl.String,
                Column.FAMILY: pl.String,
            },
        ),
        paths.plan_file(mode, Artifact.FAMILY_ASSIGNMENTS),
    )


def _recorded_preprocessing(
    paths: Paths,
    config: Config,
    snapshot_digest: Fingerprint | None,
    marker: File,
) -> PreprocessingSnapshot | None:
    if snapshot_digest is None:
        return None
    if not marker.is_file():
        raise CtkError(
            FailureReason.SOURCE_STATE, ErrorMessage.STALE_PREPROCESSING.format(path=marker)
        )
    return read_preprocessing_snapshot(paths, config)


def _snapshot_moved(
    paths: Paths,
    snapshot_digest: Fingerprint | None,
    marker: File,
    preprocessing_digest: Fingerprint | None,
) -> Stale:
    return snapshot_digest is not None and (
        executing_snapshot_digest(paths) != snapshot_digest
        or not marker.is_file()
        or fingerprint_file(marker) != preprocessing_digest
    )


def _plan_temporal_study(
    paths: Paths,
    config: Config,
    keys: RunPlan,
    recorded: PreprocessingSnapshot | None,
) -> TemporalPreparedStudy | None:
    if not any(
        config.experiments.experiments[key.experiment].design
        in (ExperimentDesign.TEMPORAL_PERMISSIONS, ExperimentDesign.TEMPORAL_REFERENCE)
        for key in keys
    ):
        return None
    verified = temporal_input_inventory(paths, config) if recorded is not None else None
    if recorded is not None and verified is not None:
        _verify_temporal_inputs(paths, recorded, verified)
    return prepare_temporal_permissions_locked(paths, config.temporal_permissions(), verified)


def _run_plan_locked(paths: Paths, config: Config, mode: ExecutionMode) -> list[PlannedRun]:
    watch = Stopwatch()
    workspace_snapshot_digest = executing_snapshot_digest(paths)
    if workspace_snapshot_digest is not None:
        verify_snapshot_environment(paths)
    preprocessing_marker = paths.outputs / Artifact.PREPROCESSING_SNAPSHOT
    recorded = _recorded_preprocessing(
        paths, config, workspace_snapshot_digest, preprocessing_marker
    )
    preprocessing_digest = (
        fingerprint_file(preprocessing_marker) if workspace_snapshot_digest is not None else None
    )
    source_digest = working_source_digest(paths)
    keys = config.mode_keys(mode)
    if recorded is not None:
        _verify_plan_inputs(paths, config, keys, recorded, None)
    temporal = _plan_temporal_study(paths, config, keys, recorded)
    planned, references = _plan_keys(paths, config, mode, keys, temporal)
    if temporal is not None and temporal_input_inventory(paths, config) != temporal.inputs:
        raise CtkError(
            FailureReason.SOURCE_STATE,
            ErrorMessage.SOURCE_CHANGED_DURING_SNAPSHOT.format(path=paths.root),
        )
    _log_planned(planned)
    _write_plan_tables(paths, mode, planned)
    if workspace_snapshot_digest is not None:
        verify_snapshot_environment(paths)
    if recorded is not None:
        _verify_plan_inputs(paths, config, keys, recorded, temporal)
    if working_source_digest(paths) != source_digest or _snapshot_moved(
        paths, workspace_snapshot_digest, preprocessing_marker, preprocessing_digest
    ):
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.CAMPAIGN_SOURCE_CHANGED)
    write_record(
        paths.plan_file(mode, Artifact.PLAN),
        PlanSummary(
            mode=mode,
            config_fingerprint=config.fingerprint(),
            runs=len(planned),
            infeasible=sum(run.status is RunStatus.INFEASIBLE for run in planned),
            seeds=tuple(sorted({run.key.seed for run in planned})),
            source_digest=source_digest,
            workspace_snapshot_digest=workspace_snapshot_digest,
            preprocessing_digest=preprocessing_digest,
            matrix_digest=fingerprint_file(paths.plan_file(mode, Artifact.RUN_MATRIX)),
            assignments_digest=fingerprint_file(paths.plan_file(mode, Artifact.FAMILY_ASSIGNMENTS)),
            temporal_inputs=(
                fingerprint_model(
                    TemporalInputFingerprint(config=config.fingerprint(), inputs=temporal.inputs)
                )
                if temporal is not None
                else None
            ),
            temporal_protocol=temporal.protocol if temporal is not None else None,
            temporal_references=tuple(references),
        ),
    )
    logs.info(
        LogEvent.PLAN_WRITTEN,
        {
            LogField.MODE: mode,
            LogField.RUNS: len(planned),
            LogField.INFEASIBLE: sum(run.status is RunStatus.INFEASIBLE for run in planned),
            LogField.SECONDS: watch.seconds(),
        },
    )
    return planned


def run_temporal_audit(
    paths: Paths, config: Config, fixed_permissions: FixedPermissionsAudit = False
) -> TemporalAudit:
    with paths.workspace_lock():
        return _run_temporal_audit_locked(paths, config, fixed_permissions)


def prepare_temporal_permissions(paths: Paths, config: Config) -> TemporalPreparedStudy:
    with paths.workspace_lock():
        return prepare_temporal_permissions_locked(paths, config)


def audit_matched_reference(
    prepared: TemporalPreparedStudy, config: Config, seed: RandomSeed
) -> TemporalReferenceReport:
    features = prepared.study.features
    checks = partitions.temporal_protocol_checks()
    if (
        prepared.config != config.temporal_permissions().fingerprint()
        or len(prepared.validations) != len(checks)
        or {record.check for record in prepared.validations} != set(checks)
        or not all(record.passed for record in prepared.validations)
        or not prepared.inputs
        or len({item.name for item in prepared.inputs}) != len(prepared.inputs)
        or not {Column.CLIENT, Column.FAMILY} <= set(prepared.families.columns)
        or not {Column.FEATURE_NAME} <= set(prepared.features.columns)
        or prepared.features.height != len(TemporalPermission)
        or set(prepared.features[Column.FEATURE_NAME].to_list()) != set(TemporalPermission)
        or not isinstance(features, np.ndarray)
        or features.ndim != 2
        or features.dtype != np.dtype(np.uint8)
        or features.shape[1] != len(TemporalPermission)
        or (features > 1).any()
    ):
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.INVALID_TEMPORAL_REFERENCE_FEATURES)
    selected = tuple(
        TargetPair(client=row[Column.CLIENT], family=row[Column.FAMILY])
        for row in prepared.families.iter_rows(named=True)
    )
    if not selected or selected != prepared.targets:
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.INVALID_TEMPORAL_REFERENCE_FEATURES)
    key = PartitionKey(
        seed=seed, salt=0, grouping=Grouping.COMPONENT, profile=EligibilityProfile.PRIMARY
    )
    study = partitions.matched_temporal_reference(prepared.study, key, config.data)
    audit = partitions.audit_temporal_reference(study, prepared.targets, config)
    population_matches = study.table.drop(Column.ROLE).equals(
        prepared.study.table.drop(Column.ROLE)
    )
    group_isolated = (
        study.table.group_by(Column.COMPONENT)
        .agg(pl.col(Column.ROLE).n_unique().alias(Column.TEMPORAL_GROUP_ROLES))
        .filter(pl.col(Column.TEMPORAL_GROUP_ROLES) != 1)
        .is_empty()
    )
    features_match = study.features is features
    validations = (
        ValidationRecord(
            check=ValidationCheck.REFERENCE_POPULATION,
            passed=population_matches,
            detail=DetailMessage.REFERENCE_POPULATION.format(valid=population_matches),
        ),
        ValidationRecord(
            check=ValidationCheck.REFERENCE_GROUP_ISOLATION,
            passed=group_isolated,
            detail=DetailMessage.REFERENCE_GROUP_ISOLATION.format(valid=group_isolated),
        ),
        ValidationRecord(
            check=ValidationCheck.REFERENCE_FEATURES,
            passed=features_match,
            detail=DetailMessage.REFERENCE_FEATURES.format(valid=features_match),
        ),
        ValidationRecord(
            check=ValidationCheck.REFERENCE_SUPPORT,
            passed=audit.ready,
            detail=DetailMessage.REFERENCE_SUPPORT.format(valid=audit.ready),
        ),
    )
    audit = TemporalReferenceAudit(
        study=audit.study,
        clients=audit.clients,
        targets=audit.targets,
        validations=validations,
        ready=all(record.passed for record in validations),
    )
    population = (Column.ROW, Column.REPRESENTATION_ROW, Column.CLIENT, Column.COMPONENT)
    identity = TemporalReferenceIdentity(
        method=TemporalReferenceMethod.GROUP_RANDOMIZED_CONFIGURED_PROPORTIONS,
        seed=seed,
        protocol=prepared.protocol,
        preparation_config=prepared.config,
        reference_config=config.fingerprint(),
        input_digest=fingerprint_model(
            TemporalInputFingerprint(config=prepared.config, inputs=prepared.inputs)
        ),
        targets=prepared.targets,
        population_digest=fingerprint_table(study.table.select(*population)),
        feature_digest=hashlib.sha256(features.tobytes()).hexdigest(),
        feature_rows=features.shape[0],
        feature_columns=features.shape[1],
        chronological_assignment_digest=fingerprint_table(
            prepared.study.table.select(Column.ROW, Column.ROLE)
        ),
        randomized_assignment_digest=fingerprint_table(study.table.select(Column.ROW, Column.ROLE)),
    )
    logs.info(
        LogEvent.PARTITION_BUILT,
        {LogField.SEED: seed, LogField.ROWS: study.table.height, LogField.PASSED: audit.ready},
    )
    return TemporalReferenceReport(audit=audit, identity=identity)


@logs.stage
def prepare_temporal_permissions_locked(
    paths: Paths, config: Config, verified_inputs: tuple[WorkingSourceFile, ...] | None = None
) -> TemporalPreparedStudy:
    if config.project.temporal_representation is not Representation.LAMDA_STATIC:
        raise CtkError(FailureReason.SCHEMA_MISMATCH, ErrorMessage.TEMPORAL_REPRESENTATION)
    inputs = (
        verified_inputs if verified_inputs is not None else temporal_input_inventory(paths, config)
    )
    audit = _run_temporal_audit_locked(paths, config, False, True)
    checks = tuple(
        record
        for record in audit.validations
        if record.check is not ValidationCheck.TEMPORAL_FEATURE_PROVENANCE
    )
    required = set(partitions.temporal_protocol_checks()) - {
        ValidationCheck.TEMPORAL_FIXED_FEATURES
    }
    if len(checks) != len(required) or {record.check for record in checks} != required:
        raise CtkError(FailureReason.EVIDENCE_BLOCKED, ErrorMessage.TEMPORAL_CHECKS_INVALID)
    failed = [record.check for record in checks if not record.passed]
    selected = [candidate.specification for candidate in audit.candidates if candidate.selected]
    if failed:
        raise CtkError(
            FailureReason.EVIDENCE_BLOCKED,
            ErrorMessage.TEMPORAL_PREPARATION_FAILED.format(checks=Separator.COMMA.join(failed)),
        )
    if len(selected) != 1:
        raise CtkError(
            FailureReason.EVIDENCE_BLOCKED,
            ErrorMessage.TEMPORAL_SELECTION_INVALID.format(count=len(selected)),
        )
    projected = representations.temporal_permission_features(
        paths, config, preparation.classify_labels(audit.study, config.data)
    )
    count = projected.audit.height
    feature_check = ValidationRecord(
        check=ValidationCheck.TEMPORAL_FIXED_FEATURES,
        passed=count == len(TemporalPermission),
        detail=DetailMessage.TEMPORAL_FIXED_PERMISSIONS.format(count=count),
    )
    if not feature_check.passed:
        raise CtkError(
            FailureReason.EVIDENCE_BLOCKED,
            ErrorMessage.TEMPORAL_PREPARATION_FAILED.format(checks=feature_check.check),
        )
    if temporal_input_inventory(paths, config) != inputs:
        raise CtkError(
            FailureReason.SOURCE_STATE,
            ErrorMessage.SOURCE_CHANGED_DURING_SNAPSHOT.format(path=paths.root),
        )
    return TemporalPreparedStudy(
        study=projected.study,
        targets=tuple(
            TargetPair(client=row[Column.CLIENT], family=row[Column.FAMILY])
            for row in audit.families.iter_rows(named=True)
        ),
        protocol=selected[0],
        families=audit.families,
        features=projected.audit,
        validations=(*checks, feature_check),
        config=config.fingerprint(),
        inputs=inputs,
    )


def _run_temporal_audit_locked(
    paths: Paths,
    config: Config,
    fixed_permissions: FixedPermissionsAudit,
    fixed_permission_selection: FixedPermissionsAudit = False,
) -> TemporalAudit:
    watch = Stopwatch()
    representation = config.project.temporal_representation
    if fixed_permissions and representation is not Representation.LAMDA_STATIC:
        raise CtkError(FailureReason.SCHEMA_MISMATCH, ErrorMessage.TEMPORAL_REPRESENTATION)
    if representation is Representation.CALL_GRAPH:
        assignments_file = paths.representation_file(Artifact.OVERLAP)
        identities_file = paths.representation_file(Artifact.COMPONENTS)
    elif representation is Representation.LAMDA_STATIC:
        assignments_file = paths.stage_file(Stage.CLIENTS, Artifact.ASSIGNMENTS)
        identities_file = paths.stage_file(Stage.IDENTITY, Artifact.COMPONENTS)
    else:
        raise CtkError(FailureReason.SCHEMA_MISMATCH, ErrorMessage.TEMPORAL_REPRESENTATION)
    if not all(path.is_file() for path in (assignments_file, identities_file)):
        raise CtkError(
            FailureReason.SCHEMA_MISMATCH,
            ErrorMessage.REPRESENTATION_MISSING.format(path=assignments_file.parent),
        )
    assignments = pl.read_parquet(assignments_file)
    identities = pl.read_parquet(identities_file)
    support = partitions.temporal_layout_audit(assignments, identities, config)
    search = partitions.temporal_protocol_search(
        assignments, identities, support, config, fixed_permissions or fixed_permission_selection
    )
    audit = search.clients
    families = partitions.temporal_family_audit(assignments, identities, audit, config)
    study = partitions.temporal_study_table(assignments, identities, audit)
    permission_features = None
    validations = (
        *partitions.temporal_readiness(audit, families, config),
        *partitions.temporal_invariants(study, audit),
    )
    if fixed_permissions:
        if study.height:
            permission_features = representations.temporal_permission_features(
                paths, config, study
            ).audit
        count = 0 if permission_features is None else permission_features.height
        validations += (
            ValidationRecord(
                check=ValidationCheck.TEMPORAL_FIXED_FEATURES,
                passed=count == len(TemporalPermission),
                detail=DetailMessage.TEMPORAL_FIXED_PERMISSIONS.format(count=count),
            ),
        )
    logs.info(
        LogEvent.TEMPORAL_AUDITED,
        {LogField.ROWS: assignments.height, LogField.SECONDS: watch.seconds()},
    )
    return TemporalAudit(
        clients=audit,
        families=families,
        study=study,
        candidates=search.candidates,
        validations=validations,
        permission_features=permission_features,
    )
