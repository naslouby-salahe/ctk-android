import polars as pl
from pydantic import ValidationError

from ctk_android import logs
from ctk_android.config import Config
from ctk_android.data import partitions, preparation
from ctk_android.data.cache import (
    fingerprint_file,
    fingerprint_model,
    fingerprint_table,
    is_one_of,
    read_record,
)
from ctk_android.enums import (
    Artifact,
    Column,
    CompletionState,
    ErrorMessage,
    ExecutionMode,
    ExperimentDesign,
    ExperimentName,
    ExposureCondition,
    ExposureMode,
    FailureReason,
    FamilyLabelSource,
    FamilySetName,
    Learner,
    LogEvent,
    LogField,
    RunStatus,
    Stage,
)
from ctk_android.paths import Paths, chronological_pair, is_chronological, is_temporal
from ctk_android.types import (
    ArmKey,
    CampaignStatus,
    CtkError,
    ExperimentSpec,
    ExperimentStatus,
    FamilyName,
    File,
    PairTables,
    PartitionKey,
    Passed,
    PlannedRun,
    PlannedTargets,
    PlanSummary,
    RandomSeed,
    RunKey,
    RunManifest,
    RunState,
    RunStatusDocument,
    Salt,
    StatusCounts,
    TargetPair,
    TemporalInputFingerprint,
    TemporalPreparedStudy,
    TemporalReferenceClientSupport,
    TemporalReferencePlan,
    TemporalReferenceReport,
    TemporalReferenceTargetSupport,
    TemporalRunProvenance,
)


def _inventory_intact(paths: Paths, key: RunKey, manifest: RunManifest) -> Passed:
    temporal = manifest.temporal
    inventory = manifest.outputs or (() if temporal is None else temporal.outputs)
    if not inventory:
        return not is_temporal(key.experiment)
    files = paths.run_artifact_files(key, manifest.arms)
    return len(inventory) == len(files) and all(
        item.name == file.relative_to(paths.root).as_posix()
        and file.is_file()
        and item.digest == fingerprint_file(file)
        for item, file in zip(inventory, files, strict=True)
    )


def _reference_record_intact(paths: Paths, key: RunKey, temporal: TemporalRunProvenance) -> Passed:
    return (
        temporal.reference is not None
        and temporal.reference.seed == key.seed
        and len(temporal.reference_validations) == len(partitions.temporal_reference_checks())
        and {record.check for record in temporal.reference_validations}
        == set(partitions.temporal_reference_checks())
        and all(record.passed for record in temporal.reference_validations)
        and len(temporal.validations) == len(partitions.temporal_protocol_checks())
        and {record.check for record in temporal.validations}
        == set(partitions.temporal_protocol_checks())
        and all(record.passed for record in temporal.validations)
        and temporal.reference_client_audit
        == fingerprint_file(paths.run_file(key, Artifact.TEMPORAL_REFERENCE_CLIENTS))
        and temporal.reference_target_audit
        == fingerprint_file(paths.run_file(key, Artifact.TEMPORAL_REFERENCE_TARGETS))
    )


def _required_run_files(paths: Paths, key: RunKey) -> tuple[File, ...]:
    required = (
        paths.run_file(key, Artifact.MANIFEST),
        paths.run_file(key, Artifact.VALIDATION),
        paths.provenance_file(paths.run_dir(key)),
        paths.run_metric_file(key, Artifact.SUMMARY),
    )
    if key.experiment in (
        ExperimentName.MATCHED_REPLACEMENT_PRIMARY,
        ExperimentName.MATCHED_REPLACEMENT_REPLICATION,
    ):
        required = (*required, paths.run_file(key, Artifact.REPLACEMENT_DIAGNOSTICS))
    if is_temporal(key.experiment):
        required = (
            *required,
            paths.run_file(key, Artifact.TEMPORAL_FAMILIES),
            paths.run_file(key, Artifact.TEMPORAL_FEATURES),
        )
        if chronological_pair(key.experiment) is not None:
            required = (
                *required,
                paths.run_file(key, Artifact.TEMPORAL_REFERENCE_CLIENTS),
                paths.run_file(key, Artifact.TEMPORAL_REFERENCE_TARGETS),
            )
    return required


def _temporal_run_intact(paths: Paths, key: RunKey, manifest: RunManifest) -> Passed:
    temporal = manifest.temporal
    expected_arms = {
        ArmKey(learner=learner, condition=condition, dose=None).label()
        for learner in (Learner.CENTRAL, Learner.FEDAVG)
        for condition in (
            ExposureCondition.PEER_PRESENT,
            ExposureCondition.FAMILY_ABSENT_EVERYWHERE,
            ExposureCondition.FULL_EXPOSURE,
        )
    }
    expected_arms.add(
        ArmKey(learner=Learner.LOCAL, condition=ExposureCondition.PEER_PRESENT, dose=None).label()
    )
    return (
        temporal is not None
        and len(manifest.arms) == len(expected_arms)
        and {arm.label() for arm in manifest.arms} == expected_arms
        and (not manifest.outputs or manifest.outputs == temporal.outputs)
        and temporal.family_audit
        == fingerprint_file(paths.run_file(key, Artifact.TEMPORAL_FAMILIES))
        and temporal.feature_audit
        == fingerprint_file(paths.run_file(key, Artifact.TEMPORAL_FEATURES))
        and (
            (is_chronological(key.experiment) and temporal.reference is None)
            or (
                chronological_pair(key.experiment) is not None
                and _reference_record_intact(paths, key, temporal)
            )
        )
    )


def _completed_run_intact(paths: Paths, key: RunKey) -> Passed:
    try:
        manifest = read_record(paths.run_file(key, Artifact.MANIFEST), RunManifest)
        intact = (
            manifest.key == key
            and manifest.status is RunStatus.COMPLETED
            and _inventory_intact(paths, key, manifest)
        )
        if intact and is_temporal(key.experiment):
            return _temporal_run_intact(paths, key, manifest)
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
    return intact


def run_state(paths: Paths, key: RunKey) -> RunState:
    status_file = paths.run_file(key, Artifact.STATUS)
    if not status_file.is_file():
        return RunState(key=key, status=RunStatus.INCOMPLETE, intact=True)
    try:
        status = read_record(status_file, RunStatusDocument).status
    except ValidationError as error:
        logs.warning(
            LogEvent.CHECK_REJECTED,
            {
                LogField.PATH: f"{status_file}",
                LogField.ERROR: f"{error}",
            },
        )
        return RunState(key=key, status=RunStatus.INCOMPLETE, intact=False)
    intact = status is not RunStatus.COMPLETED or all(
        file.is_file() for file in _required_run_files(paths, key)
    )
    if intact and status is RunStatus.COMPLETED:
        intact = _completed_run_intact(paths, key)
    return RunState(key=key, status=status, intact=intact)


def campaign_states(paths: Paths, config: Config) -> list[RunState]:
    return [
        run_state(paths, key)
        for experiment in config.experiments.experiments
        for key in config.campaign_keys(experiment)
    ]


def _counts(states: list[RunState]) -> StatusCounts:
    sound = [state.status for state in states if state.intact]
    missing = sound.count(RunStatus.INCOMPLETE)
    failed = sound.count(RunStatus.FAILED_VALIDATION)
    infeasible = sound.count(RunStatus.INFEASIBLE)
    invalid = sum(not state.intact for state in states)
    if failed or infeasible or invalid:
        state = CompletionState.ATTENTION
    else:
        state = CompletionState.INCOMPLETE if missing else CompletionState.COMPLETE
    return StatusCounts(
        expected=len(states),
        completed=sound.count(RunStatus.COMPLETED),
        missing=missing,
        failed=failed,
        infeasible=infeasible,
        invalid=invalid,
        state=state,
    )


@logs.step
def campaign_status(paths: Paths, config: Config) -> CampaignStatus:
    states = campaign_states(paths, config)
    experiments = [
        ExperimentStatus(
            experiment=experiment,
            modes=config.experiments.campaign_modes(experiment),
            counts=_counts([state for state in states if state.key.experiment == experiment]),
        )
        for experiment in config.experiments.experiments
        if config.experiments.campaign_modes(experiment)
    ]
    return CampaignStatus(experiments=tuple(experiments), total=_counts(states))


def set_members(
    paths: Paths, config: Config, spec: ExperimentSpec, mode: ExecutionMode
) -> tuple[FamilyName, ...]:
    members = preparation.read_family_set(paths, spec.family_set)
    if mode is ExecutionMode.SMOKE:
        return members[: config.data.smoke_family_set_size]
    return members


def plan_input_files(paths: Paths, config: Config, key: RunKey) -> tuple[File, ...]:
    spec = config.experiments.experiments[key.experiment]
    if spec.design in (ExperimentDesign.TEMPORAL_PERMISSIONS, ExperimentDesign.TEMPORAL_REFERENCE):
        return ()
    partition = PartitionKey(
        seed=key.seed,
        salt=key.salt,
        grouping=spec.grouping,
        profile=spec.eligibility,
        selection=spec.partition_selection,
    )
    files: list[File] = [paths.family_set_file(spec.family_set)]
    if spec.representation is not None:
        files += [
            paths.representation_partition_file(partition, Artifact.CONTROLLED_PAIRS),
            paths.representation_partition_file(partition, Artifact.NATURAL_PAIRS),
        ]
    elif spec.family_set in preparation.large_family_sets():
        files += [
            paths.partition_file(partition, Artifact.LARGE_CONTROLLED_PAIRS),
            paths.partition_file(partition, Artifact.LARGE_NATURAL_PAIRS),
        ]
    elif spec.family_labels is FamilyLabelSource.OBSERVED:
        files += [
            paths.partition_file(partition, Artifact.CONTROLLED_PAIRS),
            paths.partition_file(partition, Artifact.NATURAL_PAIRS),
        ]
    else:
        files += [
            paths.family_set_file(FamilySetName.PRIMARY),
            paths.family_set_file(FamilySetName.REPLICATION),
            paths.stage_file(Stage.CLIENTS, Artifact.ASSIGNMENTS),
            paths.stage_file(Stage.IDENTITY, Artifact.COMPONENTS),
            paths.partition_file(partition, Artifact.ASSIGNMENTS),
            paths.cache_file(Artifact.FEATURES),
        ]
    return tuple(files)


def _pair_tables(
    paths: Paths, config: Config, spec: ExperimentSpec, key: PartitionKey
) -> PairTables:
    if spec.representation is not None:
        return PairTables(
            controlled=pl.read_parquet(
                paths.representation_partition_file(key, Artifact.CONTROLLED_PAIRS)
            ),
            natural=pl.read_parquet(
                paths.representation_partition_file(key, Artifact.NATURAL_PAIRS)
            ),
        )
    if spec.family_set in preparation.large_family_sets():
        return PairTables(
            controlled=pl.read_parquet(paths.partition_file(key, Artifact.LARGE_CONTROLLED_PAIRS)),
            natural=pl.read_parquet(paths.partition_file(key, Artifact.LARGE_NATURAL_PAIRS)),
        )
    if spec.family_labels is FamilyLabelSource.OBSERVED:
        return PairTables(
            controlled=pl.read_parquet(paths.partition_file(key, Artifact.CONTROLLED_PAIRS)),
            natural=pl.read_parquet(paths.partition_file(key, Artifact.NATURAL_PAIRS)),
        )
    study = partitions.load_lamda_study(
        paths, key, config.data, spec.family_labels, config.experiments.permutation_seed_offset
    )
    universe = (
        *preparation.read_family_set(paths, FamilySetName.PRIMARY),
        *preparation.read_family_set(paths, FamilySetName.REPLICATION),
    )
    return partitions.evaluate_partition(
        study.table, study.table[Column.ROLE], universe, config.data, key
    )


def _planned_temporal_reference(
    config: Config,
    run_key: RunKey,
    partition: PartitionKey,
    temporal: TemporalPreparedStudy | None,
    reference: TemporalReferenceReport | None,
) -> PlannedRun:
    if (
        temporal is None
        or reference is None
        or reference.identity.seed != run_key.seed
        or reference.identity.protocol != temporal.protocol
        or reference.identity.targets != temporal.targets
        or reference.identity.reference_config != config.fingerprint()
    ):
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.TEMPORAL_PREPARATION_MISSING)
    return PlannedRun(
        key=run_key,
        partition=partition,
        targets=temporal.targets,
        status=RunStatus.COMPLETED if reference.audit.ready else RunStatus.INFEASIBLE,
        reason=None if reference.audit.ready else FailureReason.NO_ELIGIBLE_TARGETS,
    )


def _eligible_targets(
    paths: Paths,
    config: Config,
    spec: ExperimentSpec,
    key: PartitionKey,
    mode: ExecutionMode,
) -> tuple[TargetPair, ...]:
    members = set_members(paths, config, spec, mode)
    pair_tables = _pair_tables(paths, config, spec, key)
    if spec.exposure_mode is ExposureMode.HIDE_FROM_TARGET:
        chosen = preparation.assign_targets(
            pair_tables.controlled.filter(is_one_of(Column.FAMILY, members)),
            key.seed,
            members,
            config.data.eligibility[spec.eligibility],
        )
        return tuple(chosen)
    eligible = pair_tables.natural.filter(
        pl.col(Column.ELIGIBLE) & is_one_of(Column.FAMILY, members)
    )
    return tuple(
        TargetPair(client=row[Column.CLIENT], family=row[Column.FAMILY])
        for row in eligible.iter_rows(named=True)
    )


def plan_run(
    paths: Paths,
    config: Config,
    name: ExperimentName,
    mode: ExecutionMode,
    seed: RandomSeed,
    salt: Salt,
    temporal: TemporalPreparedStudy | None = None,
    reference: TemporalReferenceReport | None = None,
) -> PlannedRun:
    spec = config.experiments.experiments[name]
    key = PartitionKey(
        seed=seed,
        salt=salt,
        grouping=spec.grouping,
        profile=spec.eligibility,
        selection=spec.partition_selection,
    )
    run_key = RunKey(mode=mode, experiment=name, seed=seed, salt=salt)
    if spec.design is ExperimentDesign.TEMPORAL_REFERENCE:
        return _planned_temporal_reference(config, run_key, key, temporal, reference)
    if spec.design is ExperimentDesign.TEMPORAL_PERMISSIONS:
        if temporal is None:
            raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.TEMPORAL_PREPARATION_MISSING)
        return PlannedRun(
            key=run_key,
            partition=key,
            targets=temporal.targets,
            status=RunStatus.COMPLETED if temporal.targets else RunStatus.INFEASIBLE,
            reason=None if temporal.targets else FailureReason.NO_ELIGIBLE_TARGETS,
        )
    targets = _eligible_targets(paths, config, spec, key, mode)
    return PlannedRun(
        key=run_key,
        partition=key,
        targets=targets,
        status=RunStatus.COMPLETED if targets else RunStatus.INFEASIBLE,
        reason=None if targets else FailureReason.NO_ELIGIBLE_TARGETS,
    )


def temporal_reference_plan(reference: TemporalReferenceReport) -> TemporalReferencePlan:
    return TemporalReferencePlan(
        identity=reference.identity,
        feasible=reference.audit.ready,
        validations=reference.audit.validations,
        clients=tuple(
            TemporalReferenceClientSupport.model_validate(row)
            for row in reference.audit.clients.to_dicts()
        ),
        targets=tuple(
            TemporalReferenceTargetSupport.model_validate(row)
            for row in reference.audit.targets.select(
                Column.CLIENT,
                Column.FAMILY,
                Column.TARGET_FIT_ROWS,
                Column.PEER_FIT_ROWS,
                Column.FEDERATION_TEST_ROWS,
                Column.TARGET_TEST_ROWS,
                Column.ELIGIBLE,
                Column.TEMPORAL_OWN_EVALUABLE,
            ).to_dicts()
        ),
    )


@logs.step
def reference_manifest_matches_plan(paths: Paths, key: RunKey, manifest: RunManifest) -> Passed:
    temporal = manifest.temporal
    if (
        chronological_pair(key.experiment) is None
        or key.salt != 0
        or manifest.key != key
        or temporal is None
    ):
        return False
    try:
        plan = read_record(paths.plan_file(key.mode, Artifact.PLAN), PlanSummary)
        selected = [item for item in plan.temporal_references if item.identity.seed == key.seed]
        if len(selected) != 1:
            return False
        expected = selected[0]
        clients = pl.read_parquet(paths.run_file(key, Artifact.TEMPORAL_REFERENCE_CLIENTS))
        targets = pl.read_parquet(paths.run_file(key, Artifact.TEMPORAL_REFERENCE_TARGETS))
        source_roles = pl.read_parquet(paths.run_file(key, Artifact.TEMPORAL_SOURCE_ROLES))
        reference_roles = pl.read_parquet(paths.run_file(key, Artifact.TEMPORAL_REFERENCE_ROLES))
        return (
            expected.feasible
            and plan.mode is key.mode
            and expected.identity == temporal.reference
            and expected.identity.targets == manifest.targets
            and expected.identity.protocol == temporal.protocol
            and expected.identity.preparation_config == temporal.preparation_config
            and expected.identity.input_digest
            == fingerprint_model(
                TemporalInputFingerprint(config=temporal.preparation_config, inputs=temporal.inputs)
            )
            and len({item.name for item in manifest.inputs}) == len(manifest.inputs)
            and all(item in manifest.inputs for item in temporal.inputs)
            and fingerprint_table(source_roles) == expected.identity.chronological_assignment_digest
            and fingerprint_table(reference_roles) == expected.identity.randomized_assignment_digest
            and expected.validations == temporal.reference_validations
            and expected.clients
            == tuple(
                TemporalReferenceClientSupport.model_validate(row) for row in clients.to_dicts()
            )
            and expected.targets
            == tuple(
                TemporalReferenceTargetSupport.model_validate(row)
                for row in targets.select(
                    Column.CLIENT,
                    Column.FAMILY,
                    Column.TARGET_FIT_ROWS,
                    Column.PEER_FIT_ROWS,
                    Column.FEDERATION_TEST_ROWS,
                    Column.TARGET_TEST_ROWS,
                    Column.ELIGIBLE,
                    Column.TEMPORAL_OWN_EVALUABLE,
                ).to_dicts()
            )
        )
    except (OSError, ValidationError, pl.exceptions.PolarsError) as error:
        logs.warning(
            LogEvent.CHECK_REJECTED,
            {
                LogField.EXPERIMENT: key.experiment,
                LogField.ERROR: f"{error}",
            },
        )
        return False


@logs.step
def require_temporal_reference_plan(
    paths: Paths, key: RunKey, reference: TemporalReferenceReport
) -> None:
    plan = read_record(paths.plan_file(key.mode, Artifact.PLAN), PlanSummary)
    selected = [item for item in plan.temporal_references if item.identity.seed == key.seed]
    planned = planned_targets(paths, key)
    if (
        chronological_pair(key.experiment) is None
        or key.salt != 0
        or len(selected) != 1
        or selected[0] != temporal_reference_plan(reference)
        or not reference.audit.ready
        or planned.status is not RunStatus.COMPLETED
        or planned.targets != reference.identity.targets
    ):
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.PLAN_STALE.format(mode=key.mode))


def planned_targets(paths: Paths, key: RunKey) -> PlannedTargets:
    matrix_path = paths.plan_file(key.mode, Artifact.RUN_MATRIX)
    if not matrix_path.is_file():
        raise CtkError(
            FailureReason.NO_ELIGIBLE_TARGETS, ErrorMessage.PLAN_MISSING.format(mode=key.mode)
        )
    matrix = pl.read_parquet(matrix_path).filter(
        (pl.col(Column.EXPERIMENT) == key.experiment)
        & (pl.col(Column.SEED) == key.seed)
        & (pl.col(Column.SALT) == key.salt)
    )
    if matrix.height != 1:
        raise CtkError(
            FailureReason.NO_ELIGIBLE_TARGETS,
            ErrorMessage.RUN_NOT_PLANNED.format(
                experiment=key.experiment, seed=key.seed, mode=key.mode
            ),
        )
    assignments = pl.read_parquet(paths.plan_file(key.mode, Artifact.FAMILY_ASSIGNMENTS)).filter(
        (pl.col(Column.EXPERIMENT) == key.experiment)
        & (pl.col(Column.SEED) == key.seed)
        & (pl.col(Column.SALT) == key.salt)
    )
    targets = tuple(
        TargetPair(client=row[Column.CLIENT], family=row[Column.FAMILY])
        for row in assignments.iter_rows(named=True)
    )
    return PlannedTargets(status=RunStatus(matrix[Column.STATUS][0]), targets=targets)
