import os
import shutil
import time
from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4

from pydantic import ValidationError

from ctk_android import logs
from ctk_android.config import Config
from ctk_android.data import partitions, preparation, representations
from ctk_android.data.cache import (
    data_fingerprints,
    fingerprint_file,
    fingerprint_model,
    is_reusable,
    read_record,
    run_provenance,
    temporal_input_files,
    write_record,
)
from ctk_android.data.representations import run_inputs_match
from ctk_android.enums import (
    Artifact,
    CampaignEventField,
    CampaignOrdering,
    CampaignRunStatus,
    DoctorCheck,
    EnvironmentVariable,
    ErrorMessage,
    EvidenceClass,
    ExperimentDesign,
    FailureReason,
    Learner,
    LibraryOption,
    LogEvent,
    LogField,
    NameFragment,
    RunStatus,
    Separator,
    SourceFile,
    TextEncoding,
    ValidationCheck,
    WorkspaceDirectory,
)
from ctk_android.experiment import planning
from ctk_android.paths import Paths
from ctk_android.provenance import (
    create_workspace_snapshot,
    git_revision,
    run_sources_match,
    sources_are_clean,
    verify_executing_snapshot,
    verify_snapshot_environment,
    verify_workspace_snapshot,
)
from ctk_android.reporting.artifacts import temporal_manifest_valid
from ctk_android.types import (
    CampaignAttempt,
    CampaignCost,
    CampaignEvent,
    CampaignExecution,
    CampaignFiles,
    CampaignResume,
    CampaignSchedule,
    CampaignStatusExisted,
    CtkError,
    Directory,
    File,
    Fingerprint,
    LaunchState,
    Message,
    PartitionKey,
    Passed,
    PlannedTargets,
    PlanSummary,
    ProvisionalCampaign,
    RecoveryRecord,
    RowCount,
    RunKey,
    RunManifest,
    RunPlan,
    RunReport,
    RunState,
    SnapshotVerify,
    SourceHashes,
    SourceInventory,
    ValidationDocument,
    WorkingSourceFile,
)
from ctk_android.workflows import operations, preprocess, run


def source_snapshot(paths: Paths, verify: SnapshotVerify) -> Directory:
    if verify:
        verify_workspace_snapshot(paths)
        directory = paths.root
    else:
        directory = create_workspace_snapshot(paths)
    logs.info(LogEvent.SNAPSHOT_VERIFIED, {LogField.PATH: f"{directory}"})
    return directory


def _keys(config: Config) -> tuple[RunKey, ...]:
    keys = [
        key
        for experiment in config.experiments.experiments
        for key in config.campaign_keys(experiment)
    ]

    def cost(key: RunKey) -> CampaignCost:
        spec = config.experiments.experiments[key.experiment]
        training = config.training_for(key.mode)
        iterations = (
            training.local_epochs
            + training.central_epochs
            + training.federated_rounds * training.federated_local_epochs
        )
        arms = run.planned_arm_count(spec, config, config.data.family_selection.set_size)
        estimate = arms * config.experiments.budgets[spec.budget]
        return CampaignCost(
            work=estimate * iterations,
            experiment=key.experiment,
            mode=key.mode,
            seed=key.seed,
            salt=key.salt,
        )

    return tuple(sorted(keys, key=cost))


def _sources(paths: Paths) -> SourceHashes:
    files = paths.working_source_files()
    if not paths.working_source_complete(files):
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.CAMPAIGN_SOURCE_INCOMPLETE)
    return {file.relative_to(paths.root).as_posix(): fingerprint_file(file) for file in files}


def _validations_intact(validations: ValidationDocument) -> Passed:
    required = {
        ValidationCheck.HIDDEN_FAMILY_ABSENT_FROM_TARGET,
        ValidationCheck.PEER_FAMILY_PRESENT,
        ValidationCheck.FAMILY_ABSENT_EVERYWHERE,
        ValidationCheck.SAMPLE_SIZE_MATCHED,
        ValidationCheck.TRAINING_EXCLUDES_TEST,
        ValidationCheck.THRESHOLD_FROM_BENIGN_CALIBRATION,
        ValidationCheck.HIDDEN_ROWS_IN_TEST_ONLY,
        ValidationCheck.OPERATING_POINT_REALISED,
    }
    return required <= {check.check for check in validations.validations} and all(
        check.passed or check.check is ValidationCheck.OPERATING_POINT_REALISED
        for check in validations.validations
    )


@logs.stage
def temporal_run_intact(
    paths: Paths,
    config: Config,
    key: RunKey,
    manifest: RunManifest,
    validations: ValidationDocument,
) -> Passed:
    temporal = manifest.temporal
    if temporal is None or manifest.evidence_class is not EvidenceClass.POST_HOC_DIAGNOSTIC:
        return False
    if temporal.reference is not None:
        return False
    plan = read_record(paths.plan_file(key.mode, Artifact.PLAN), PlanSummary)
    inputs = {item.name: item for item in manifest.inputs}
    names = tuple(
        file.relative_to(paths.root).as_posix() for file in temporal_input_files(paths, config)
    )
    checks = partitions.temporal_protocol_checks()
    return (
        len(inputs) == len(manifest.inputs)
        and all(name in inputs for name in names)
        and temporal.inputs == tuple(inputs[name] for name in names)
        and plan.mode is key.mode
        and plan.config_fingerprint == config.fingerprint()
        and temporal.protocol == plan.temporal_protocol
        and temporal.preparation_config == config.temporal_permissions().fingerprint()
        and len(temporal.validations) == len(checks)
        and {record.check for record in temporal.validations} == set(checks)
        and all(
            record.passed and record in validations.validations for record in temporal.validations
        )
    )


def _existing_run_valid(
    paths: Paths,
    config: Config,
    key: RunKey,
    planned: PlannedTargets,
    revision: Message,
    snapshot_digest: Fingerprint | None = None,
) -> Passed:
    try:
        manifest = read_record(paths.run_file(key, Artifact.MANIFEST), RunManifest)
        validations = read_record(paths.run_file(key, Artifact.VALIDATION), ValidationDocument)
        current = run_provenance(paths, config, key, planned.targets)
        spec = config.experiments.experiments[key.experiment]
        partition = PartitionKey(
            seed=key.seed,
            salt=key.salt,
            grouping=spec.grouping,
            profile=spec.eligibility,
            selection=spec.partition_selection,
        )
        execution = manifest.execution
        return (
            manifest.key == key
            and manifest.status is RunStatus.COMPLETED
            and manifest.partition == partition
            and manifest.targets == planned.targets
            and len(manifest.arms) == run.planned_arm_count(spec, config, len(planned.targets))
            and len({arm.label() for arm in manifest.arms}) == len(manifest.arms)
            and execution is not None
            and execution.sources_clean == (snapshot_digest is None)
            and execution.revision == revision
            and execution.workspace_snapshot_digest == snapshot_digest
            and execution.protocol == config.fingerprint()
            and execution.resolved_configuration == config.resolved_configuration(spec, key.mode)
            and execution.data == data_fingerprints(paths, spec.representation is not None)
            and manifest.config == config.run_fingerprint(spec, key.mode)
            and manifest.training == fingerprint_model(config.training_for(key.mode))
            and run_inputs_match(paths, config, key, manifest)
            and manifest.provenance == current
            and is_reusable(paths.provenance_file(paths.run_dir(key)), current)
            and run_sources_match(paths, key)
            and _validations_intact(validations)
            and (
                spec.design is not ExperimentDesign.TEMPORAL_PERMISSIONS
                or temporal_run_intact(paths, config, key, manifest, validations)
            )
            and (
                spec.design is not ExperimentDesign.TEMPORAL_REFERENCE
                or temporal_manifest_valid(paths, config, key, manifest, validations)
            )
            and (
                not {Learner.BLEND, Learner.LOCAL_HEAVY_BLEND} & set(spec.learners)
                or any(
                    check.check is ValidationCheck.BLEND_COMPONENT_ROWS
                    for check in validations.validations
                )
            )
        )
    except (OSError, ValidationError, CtkError) as error:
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
def disk_budget(paths: Paths) -> Message:
    budget = os.environ.get(EnvironmentVariable.CAMPAIGN_DISK_BUDGET)
    if budget is None or not budget.isascii() or not budget.isdecimal() or Decimal(budget) <= 0:
        raise CtkError(FailureReason.EVIDENCE_BLOCKED, ErrorMessage.CAMPAIGN_DISK_BUDGET)
    disk_path = paths.outputs
    try:
        if not disk_path.exists() and not disk_path.is_symlink():
            disk_path = paths.root
        available = shutil.disk_usage(disk_path).free
    except OSError as error:
        raise CtkError(
            FailureReason.EVIDENCE_BLOCKED,
            ErrorMessage.CAMPAIGN_DISK_UNAVAILABLE.format(path=disk_path),
        ) from error
    if Decimal(available) < Decimal(budget):
        raise CtkError(
            FailureReason.EVIDENCE_BLOCKED,
            ErrorMessage.CAMPAIGN_DISK_INSUFFICIENT.format(required=budget, available=available),
        )
    logs.info(
        LogEvent.DOCTOR_CHECKED,
        {
            LogField.CHECK: EnvironmentVariable.CAMPAIGN_DISK_BUDGET,
            LogField.BYTES: available,
            LogField.DETAIL: budget,
            LogField.PASSED: True,
        },
    )
    return budget


def _require_launch_state(
    paths: Paths,
    keys: RunPlan,
    snapshot_digest: Fingerprint | None,
    resume: CampaignResume,
) -> None:
    if resume and snapshot_digest is None:
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.RESUME_PROVISIONAL_ONLY)
    if snapshot_digest is None and not sources_are_clean(paths):
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.CAMPAIGN_SOURCES_DIRTY)
    if snapshot_digest is not None:
        if verify_executing_snapshot(paths).digest != snapshot_digest:
            raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.CAMPAIGN_SOURCE_CHANGED)
        paths.validate_snapshot_output_isolation()
    if not keys:
        raise CtkError(FailureReason.NO_COMPLETED_RUNS, ErrorMessage.CAMPAIGN_EMPTY)


def _require_distinct_runs(paths: Paths, keys: RunPlan) -> None:
    directories: set[Directory] = set()
    seen: set[RunKey] = set()
    for key in keys:
        directory = paths.run_dir(key).resolve()
        if key in seen or directory in directories:
            raise CtkError(
                FailureReason.SOURCE_STATE, ErrorMessage.CAMPAIGN_COLLISION.format(path=directory)
            )
        seen.add(key)
        directories.add(directory)


def _require_launchable_run(
    paths: Paths,
    config: Config,
    key: RunKey,
    revision: Message,
    snapshot_digest: Fingerprint | None,
    resume: CampaignResume,
) -> None:
    planned = planning.planned_targets(paths, key)
    if planned.status is not RunStatus.COMPLETED or not planned.targets:
        raise CtkError(
            FailureReason.NO_ELIGIBLE_TARGETS,
            ErrorMessage.CAMPAIGN_PLANNED_INFEASIBLE.format(path=paths.run_dir(key)),
        )
    if snapshot_digest is not None:
        representations.run_input_files(paths, config, key)
        run_provenance(paths, config, key, planned.targets)
    status_file = paths.run_file(key, Artifact.STATUS)
    if not status_file.is_file():
        if not resume:
            run.guard_orphaned_outputs(paths, key, False)
        return
    state = planning.run_state(paths, key)
    if resume and state.status is RunStatus.INCOMPLETE and state.intact:
        return
    if state.status is not RunStatus.COMPLETED or not state.intact:
        raise CtkError(
            FailureReason.SOURCE_STATE,
            ErrorMessage.CAMPAIGN_EXISTING_INVALID.format(path=paths.run_dir(key)),
        )
    if not _existing_run_valid(paths, config, key, planned, revision, snapshot_digest):
        raise CtkError(
            FailureReason.SOURCE_STATE,
            ErrorMessage.CAMPAIGN_EXISTING_INVALID.format(path=paths.run_dir(key)),
        )


@logs.stage
def preflight(
    paths: Paths,
    config: Config,
    keys: RunPlan,
    snapshot_digest: Fingerprint | None = None,
    resume: CampaignResume = False,
) -> Message:
    _require_launch_state(paths, keys, snapshot_digest, resume)
    _require_distinct_runs(paths, keys)
    budget = disk_budget(paths)
    run.require_plans(paths, config, tuple(dict.fromkeys(key.mode for key in keys)))
    if snapshot_digest is not None:
        _snapshot_prerequisites(paths, config)
    revision = git_revision(paths)
    for key in keys:
        _require_launchable_run(paths, config, key, revision, snapshot_digest, resume)
    if disk_budget(paths) != budget:
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.CAMPAIGN_DISK_CHANGED)
    return revision


def _snapshot_prerequisites(paths: Paths, config: Config) -> None:
    verify_snapshot_environment(paths)
    checks = operations.run_doctor(paths, config)
    failed = [
        result
        for result in checks
        if not result.passed
        and result.check not in (DoctorCheck.GIT_REVISION, DoctorCheck.GIT_SOURCES_CLEAN)
    ]
    if failed:
        raise CtkError(FailureReason.SOURCE_STATE, failed[0].detail)
    preprocess.verify_preprocessing_snapshot(paths, config)
    try:
        expected = data_fingerprints(paths, config.experiments.needs_representations())
        empty = SourceInventory(entries=())
        lamda = preparation.fingerprint_lamda(paths, config.data, empty).fingerprint.fingerprint
        androzoo = preparation.fingerprint_androzoo(paths, empty).fingerprint.fingerprint
        mcndroid = (
            representations.fingerprint_sources(paths, empty).fingerprint.fingerprint
            if config.experiments.needs_representations()
            else None
        )
    except (OSError, ValidationError) as error:
        raise CtkError(
            FailureReason.SOURCE_STATE, ErrorMessage.STALE_PREPROCESSING.format(path=paths.outputs)
        ) from error
    if (lamda, androzoo, mcndroid) != (
        expected.lamda,
        expected.androzoo,
        expected.mcndroid_inventory,
    ):
        raise CtkError(
            FailureReason.SOURCE_STATE, ErrorMessage.STALE_PREPROCESSING.format(path=paths.outputs)
        )


@logs.stage
def check_campaign(
    paths: Paths, config: Config, provisional: ProvisionalCampaign, resume: CampaignResume = False
) -> RowCount:
    keys = _keys(config)
    snapshot_digest = verify_executing_snapshot(paths).digest if provisional else None
    hashes = _sources(paths)
    budget = os.environ.get(EnvironmentVariable.CAMPAIGN_DISK_BUDGET)
    revision = preflight(paths, config, keys, snapshot_digest, resume)
    if not _unchanged(paths, hashes, revision, snapshot_digest):
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.CAMPAIGN_SOURCE_CHANGED)
    if disk_budget(paths) != budget:
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.CAMPAIGN_DISK_CHANGED)
    return len(keys)


def _unchanged(
    paths: Paths, hashes: SourceHashes, revision: Message, snapshot_digest: Fingerprint | None
) -> Passed:
    try:
        if _sources(paths) != hashes or git_revision(paths) != revision:
            return False
        if snapshot_digest is not None:
            paths.validate_snapshot_output_isolation()
            return verify_executing_snapshot(paths).digest == snapshot_digest
        return sources_are_clean(paths)
    except (OSError, CtkError) as error:
        logs.warning(
            LogEvent.CHECK_REJECTED,
            {LogField.ERROR: f"{error}"},
        )
        return False


def _append(journal: File, event: CampaignEvent) -> None:
    with journal.open(LibraryOption.APPEND_TEXT, encoding=TextEncoding.UTF8) as handle:
        handle.write(event.model_dump_json() + Separator.NEWLINE)
        handle.flush()
        os.fsync(handle.fileno())
    logs.info(
        LogEvent.CAMPAIGN_RUN_RECORDED,
        {
            LogField.EXPERIMENT: event.key.experiment,
            LogField.SEED: event.key.seed,
            LogField.STATUS: event.status,
            LogField.DETAIL: event.detail,
        },
    )


def _quarantine_incomplete(
    paths: Paths, key: RunKey, snapshot_digest: Fingerprint
) -> Directory | None:
    directory = paths.run_dir(key)
    if not directory.is_dir():
        return None
    with paths.run_lock(key):
        state = planning.run_state(paths, key)
        if state.status is RunStatus.COMPLETED and state.intact:
            return None
        if state.status is not RunStatus.INCOMPLETE or not state.intact:
            raise CtkError(
                FailureReason.SOURCE_STATE,
                ErrorMessage.CAMPAIGN_EXISTING_INVALID.format(path=directory),
            )
        entries = tuple(item for item in directory.iterdir() if item.name != Artifact.RUN_LOCK)
        if not entries:
            return None
        files = tuple(
            file
            for file in sorted(directory.rglob(SourceFile.EVERY_FILE))
            if file.is_file() and file.name != Artifact.RUN_LOCK
        )
        recovery = paths.working_directory(f"{NameFragment.RECOVERY}{uuid4().hex}")
        recovery.mkdir(parents=True, exist_ok=False)
        inventory = tuple(
            WorkingSourceFile(
                name=file.relative_to(directory).as_posix(), digest=fingerprint_file(file)
            )
            for file in files
        )
        write_record(
            paths.working_file(recovery, Artifact.RECOVERY_RECORD),
            RecoveryRecord(
                key=key,
                recovered_at=datetime.now(UTC),
                recovered_by_snapshot_digest=snapshot_digest,
                original_directory=directory.relative_to(paths.root).as_posix(),
                files=inventory,
            ),
        )
        saved = recovery / WorkspaceDirectory.RECOVERED_RUN
        directory.rename(saved)
        if any(fingerprint_file(saved / item.name) != item.digest for item in inventory):
            raise CtkError(
                FailureReason.SOURCE_STATE,
                ErrorMessage.CAMPAIGN_EXISTING_INVALID.format(path=saved),
            )
        return recovery


def _failure(
    error: Exception, prior: RunState, existed: CampaignStatusExisted
) -> CampaignRunStatus:
    if isinstance(error, CtkError) and error.reason is FailureReason.RUN_BUSY:
        return CampaignRunStatus.BUSY
    if not (isinstance(error, CtkError) and error.reason is FailureReason.SOURCE_STATE):
        return CampaignRunStatus.FAILED
    if not existed or not prior.intact or prior.status is RunStatus.COMPLETED:
        return CampaignRunStatus.STALE
    if prior.status is RunStatus.INCOMPLETE:
        return CampaignRunStatus.INCOMPLETE
    if prior.status is RunStatus.INFEASIBLE:
        return CampaignRunStatus.INFEASIBLE
    return CampaignRunStatus.FAILED


def _outcome(status: RunStatus) -> CampaignRunStatus:
    if status is RunStatus.COMPLETED:
        return CampaignRunStatus.COMPLETED
    if status is RunStatus.INFEASIBLE:
        return CampaignRunStatus.INFEASIBLE
    return CampaignRunStatus.FAILED


def _error_detail(error: Exception) -> Message:
    return f"{type(error).__name__}{Separator.COLON_SPACE}{error}"


def _execute_with_retry(
    paths: Paths,
    config: Config,
    key: RunKey,
    hashes: SourceHashes,
    revision: Message,
    journal: File,
    start: CampaignEvent,
    snapshot_digest: Fingerprint | None,
) -> RunReport:
    retries = config.project.campaign.busy_retries
    for attempt in range(retries + 1):
        if not _unchanged(paths, hashes, revision, snapshot_digest):
            raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.CAMPAIGN_SOURCE_CHANGED)
        try:
            return run.execute_campaign_run(paths, config, key)
        except CtkError as error:
            if error.reason is not FailureReason.RUN_BUSY or attempt == retries:
                raise
            _append(
                journal,
                start.model_copy(
                    update={
                        CampaignEventField.STATUS: CampaignRunStatus.BUSY,
                        CampaignEventField.OCCURRED_AT: datetime.now(UTC),
                        CampaignEventField.DETAIL: _error_detail(error),
                    }
                ),
            )
            time.sleep(config.project.campaign.retry_delay_seconds)
    raise CtkError(FailureReason.RUN_BUSY, ErrorMessage.CAMPAIGN_RETRY_EXHAUSTED)


def _require_preflight_stable(
    paths: Paths,
    source_hashes: SourceHashes,
    revision: Message,
    snapshot_digest: Fingerprint | None,
    initial_budget: Message | None,
) -> None:
    if os.environ.get(EnvironmentVariable.CAMPAIGN_DISK_BUDGET) != initial_budget:
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.CAMPAIGN_DISK_CHANGED)
    if not _unchanged(paths, source_hashes, revision, snapshot_digest):
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.CAMPAIGN_SOURCE_CHANGED)
    if disk_budget(paths) != initial_budget:
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.CAMPAIGN_DISK_CHANGED)


def _open_campaign(paths: Paths, record: CampaignSchedule) -> CampaignFiles:
    directory = paths.working_directory(f"{NameFragment.CAMPAIGN}{uuid4().hex}")
    directory.mkdir(parents=True, exist_ok=False)
    files = CampaignFiles(
        journal=paths.working_file(directory, Artifact.CAMPAIGN_JOURNAL),
        schedule=paths.working_file(directory, Artifact.CAMPAIGN_SCHEDULE),
    )
    write_record(files.schedule, record)
    return files


def _quarantine_for_resume(
    paths: Paths, key: RunKey, snapshot_digest: Fingerprint, journal: File, start: CampaignEvent
) -> None:
    recovered = _quarantine_incomplete(paths, key, snapshot_digest)
    if recovered is not None:
        _append(
            journal,
            start.model_copy(
                update={
                    CampaignEventField.STATUS: CampaignRunStatus.QUARANTINED,
                    CampaignEventField.OCCURRED_AT: datetime.now(UTC),
                    CampaignEventField.DETAIL: f"{recovered}",
                }
            ),
        )


def _event(
    start: CampaignEvent, status: CampaignRunStatus, detail: Message | None = None
) -> CampaignEvent:
    return start.model_copy(
        update={
            CampaignEventField.STATUS: status,
            CampaignEventField.OCCURRED_AT: datetime.now(UTC),
            CampaignEventField.DETAIL: detail,
        }
    )


def _attempt_run(
    paths: Paths,
    config: Config,
    key: RunKey,
    launch: LaunchState,
    journal: File,
    start: CampaignEvent,
) -> CampaignAttempt:
    source_hashes, revision = launch.source_hashes, launch.revision
    snapshot_digest = launch.snapshot_digest
    source_stable = True
    try:
        source_stable = _unchanged(paths, source_hashes, revision, snapshot_digest)
        if not source_stable:
            raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.CAMPAIGN_SOURCE_CHANGED)
        existed = paths.run_file(key, Artifact.STATUS).is_file()
        prior = planning.run_state(paths, key)
        try:
            if launch.resume and snapshot_digest is not None:
                _quarantine_for_resume(paths, key, snapshot_digest, journal, start)
            report = _execute_with_retry(
                paths, config, key, source_hashes, revision, journal, start, snapshot_digest
            )
            source_stable = _unchanged(paths, source_hashes, revision, snapshot_digest)
            if not source_stable:
                raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.CAMPAIGN_SOURCE_CHANGED)
        except MemoryError:
            raise
        except Exception as error:
            source_stable = _unchanged(paths, source_hashes, revision, snapshot_digest)
            outcome = _event(start, _failure(error, prior, existed), _error_detail(error))
        else:
            outcome = start.model_copy(
                update={
                    CampaignEventField.STATUS: _outcome(report.status),
                    CampaignEventField.OCCURRED_AT: datetime.now(UTC),
                    CampaignEventField.REUSED: report.reused,
                }
            )
    except KeyboardInterrupt:
        _append(journal, _event(start, CampaignRunStatus.INTERRUPTED))
        raise
    except MemoryError as error:
        _append(journal, _event(start, CampaignRunStatus.FAILED, _error_detail(error)))
        raise
    except Exception as error:
        status = (
            CampaignRunStatus.STALE
            if isinstance(error, CtkError) and error.reason is FailureReason.SOURCE_STATE
            else CampaignRunStatus.FAILED
        )
        outcome = _event(start, status, _error_detail(error))
    return CampaignAttempt(outcome=outcome, source_stable=source_stable)


@logs.stage
def run_campaign(
    paths: Paths,
    config: Config,
    provisional: ProvisionalCampaign = False,
    resume: CampaignResume = False,
) -> CampaignExecution:
    source_hashes = _sources(paths)
    keys = _keys(config)
    snapshot_digest = verify_executing_snapshot(paths).digest if provisional else None
    initial_budget = os.environ.get(EnvironmentVariable.CAMPAIGN_DISK_BUDGET)
    revision = preflight(paths, config, keys, snapshot_digest, resume)
    _require_preflight_stable(paths, source_hashes, revision, snapshot_digest, initial_budget)
    fingerprint = config.fingerprint()
    files = _open_campaign(
        paths,
        CampaignSchedule(
            generated_at=datetime.now(UTC),
            configuration_fingerprint=fingerprint,
            source_sha256=source_hashes,
            ordering=CampaignOrdering.WORK_HEURISTIC,
            keys=keys,
            revision=revision,
            workspace_snapshot_digest=snapshot_digest,
            resume=resume,
            disk_budget_bytes=initial_budget,
        ),
    )
    journal, schedule = files.journal, files.schedule
    outcomes: list[CampaignEvent] = []
    for key in keys:
        start = CampaignEvent(
            key=key,
            status=CampaignRunStatus.STARTED,
            occurred_at=datetime.now(UTC),
            configuration_fingerprint=fingerprint,
            source_sha256=source_hashes,
            detail=None,
            reused=None,
        )
        _append(journal, start)
        attempt = _attempt_run(
            paths,
            config,
            key,
            LaunchState(source_hashes, revision, snapshot_digest, resume),
            journal,
            start,
        )
        _append(journal, attempt.outcome)
        outcomes.append(attempt.outcome)
        if not attempt.source_stable:
            break
    return CampaignExecution(journal=journal, schedule=schedule, outcomes=tuple(outcomes))
