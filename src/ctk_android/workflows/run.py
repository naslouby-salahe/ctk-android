import platform
import sys
from dataclasses import dataclass
from datetime import UTC, datetime
from importlib.metadata import version

import numpy as np
import polars as pl
import torch
from pydantic import ValidationError

from ctk_android import logs
from ctk_android.analysis.design_effects import family_descriptors
from ctk_android.config import Config, FairnessGrids
from ctk_android.data import representations
from ctk_android.data.cache import (
    data_fingerprints,
    fingerprint_file,
    fingerprint_model,
    is_reusable,
    read_record,
    records_to_frame,
    run_provenance,
    temporal_input_fingerprint,
    write_provenance,
    write_record,
    write_table,
)
from ctk_android.enums import (
    Aggregation,
    Artifact,
    ClientId,
    Column,
    DetailMessage,
    Device,
    ErrorMessage,
    EvaluationPopulation,
    EvidenceClass,
    ExecutionMode,
    ExperimentDesign,
    ExperimentName,
    ExposureCondition,
    FailureReason,
    Learner,
    LogEvent,
    LogField,
    Metric,
    ModelCheckpointField,
    ModelCheckpointFormat,
    OperatingPointStatus,
    RunStatus,
    SplitRole,
    TemporalClientId,
    TemporalFeatureSet,
    TrackedPackage,
    TunedParameter,
    ValidationCheck,
)
from ctk_android.experiment import design, evaluation, planning, training
from ctk_android.experiment.design import DesignInputs, run_fields, train_design_arms
from ctk_android.experiment.training import configure_determinism, learner_stream, resolve_device
from ctk_android.logs import Stopwatch
from ctk_android.paths import Paths, chronological_pair
from ctk_android.provenance import (
    capture_run_sources,
    executing_snapshot_digest,
    git_revision,
    run_sources_match,
    sources_are_clean,
    validate_run_sources,
    verify_snapshot_environment,
    working_source_digest,
)
from ctk_android.types import (
    ArmKey,
    ArmResult,
    BlendComponents,
    BlendWeight,
    ClientCountsTable,
    ClientPools,
    ClientScorers,
    CtkError,
    DiscriminationTable,
    DoseRequest,
    EnvironmentRecord,
    Epochs,
    ExecutionRecord,
    ExperimentSpec,
    ExposureSetting,
    ExposureTable,
    FamilyCountsTable,
    FamilyMasks,
    File,
    Fingerprint,
    ModeSelection,
    OperatingTable,
    Overwrite,
    PartitionKey,
    Passed,
    PlanSummary,
    Priorities,
    Provenance,
    ProximalStrength,
    ResultsByArm,
    RowCount,
    RunKey,
    RunManifest,
    RunPlan,
    RunReport,
    RunSourceSnapshot,
    RunState,
    RunStatusDocument,
    StudyData,
    SummaryTable,
    Table,
    TargetPair,
    TemporalPreparedStudy,
    TemporalReferenceReport,
    TemporalRunInputs,
    TemporalRunProvenance,
    TrainingByArm,
    TrainingRows,
    TuningPoint,
    ValidationDocument,
    ValidationRecord,
    WorkingSourceFile,
)
from ctk_android.workflows.operations import (
    audit_matched_reference,
    prepare_temporal_permissions_locked,
    run_plan,
)
from ctk_android.workflows.preprocess import verify_run_preprocessing_inputs
from ctk_android.workflows.report import run_mode_report


def local_arm() -> ArmKey:
    return ArmKey(learner=Learner.LOCAL, condition=ExposureCondition.PEER_PRESENT, dose=None)


def global_learners() -> list[Learner]:
    return [learner for learner in Learner if learner is not Learner.LOCAL]


@logs.stage
def planned_arm_count(spec: ExperimentSpec, config: Config, targets: RowCount) -> RowCount:
    if spec.design is ExperimentDesign.EXACT_DOSE:
        return len(spec.learners) * (2 + len(config.experiments.exact_dose_levels))
    if spec.design is ExperimentDesign.PLACEBO_ROBUST:
        return len(spec.learners) * (len(spec.conditions) + 2 * len(Aggregation))
    if spec.design is ExperimentDesign.FOCAL_ABSENCE:
        return len(spec.learners) * (len(spec.conditions) + targets)
    if spec.fairness_grid:
        grids = config.experiments.fairness_grids
        return 1 + len(grids.local_epochs) + len(grids.fedprox_mu) + len(grids.finetune_epochs)
    local = 1 if Learner.LOCAL in spec.learners else 0
    shared = sum(learner is not Learner.LOCAL for learner in spec.learners)
    return local + shared * len(settings_for(spec, config))


@logs.stage
def settings_for(spec: ExperimentSpec, config: Config) -> list[ExposureSetting]:
    if spec.fairness_grid:
        return []
    if spec.dose_sweep:
        doses: list[DoseRequest] = list(config.experiments.dose_levels)
        if config.experiments.dose_include_all_available:
            doses.append(None)
        return [
            ExposureSetting(condition=ExposureCondition.PEER_PRESENT, dose=dose) for dose in doses
        ]
    return [ExposureSetting(condition=condition, dose=None) for condition in spec.conditions]


def _federated_arm(
    context: training.TrainingContext,
    rows: TrainingRows,
    learner: Learner,
    strength: ProximalStrength,
    study: StudyData,
    pools: ClientPools,
) -> ArmResult:
    scorer = training.train_federated(context, rows, learner, strength, learner_stream(learner))
    return ArmResult(
        scores=evaluation.score_shared(scorer, study, pools),
        scorers=dict.fromkeys(pools, scorer),
    )


def _finetune_arm(
    context: training.TrainingContext,
    federated: ArmResult,
    rows: TrainingRows,
    epochs: Epochs,
    study: StudyData,
    pools: ClientPools,
) -> ArmResult:
    stream = learner_stream(Learner.FEDAVG_FINETUNE)
    tuned = {
        client: training.finetune(
            context,
            federated.scorers[client],
            rows[client],
            epochs,
            training.derive_seed(stream, training.SeedComponent(index)),
            client,
        )
        for index, client in enumerate((*ClientId, *TemporalClientId))
        if client in rows
    }
    return ArmResult(scores=evaluation.score_per_client(tuned, study, pools), scorers=tuned)


def _train_learner(
    learner: Learner,
    context: training.TrainingContext,
    rows: TrainingRows,
    study: StudyData,
    pools: ClientPools,
    local: ArmResult | None,
    federated: ArmResult | None,
    blend_weight: BlendWeight,
) -> ArmResult:
    config = context.config
    stream = learner_stream(learner)
    if learner is Learner.CENTRAL:
        scorer = training.train_scorer(
            context, training.pooled_rows(rows), config.central_epochs, stream
        )
        return ArmResult(
            scores=evaluation.score_shared(scorer, study, pools),
            scorers=dict.fromkeys(pools, scorer),
        )
    if learner in (Learner.FEDAVG, Learner.FEDPROX):
        return _federated_arm(context, rows, learner, config.fedprox_mu, study, pools)
    if federated is None:
        raise CtkError(
            FailureReason.NOT_APPLICABLE_MODEL_FAMILY,
            ErrorMessage.NEEDS_FEDERATED.format(learner=learner),
        )
    if learner is Learner.FEDAVG_FINETUNE:
        return _finetune_arm(context, federated, rows, config.finetune_epochs, study, pools)
    if local is None:
        raise CtkError(FailureReason.NOT_APPLICABLE_MODEL_FAMILY, ErrorMessage.NEEDS_LOCAL)
    return ArmResult(
        scores=evaluation.blend_scores(local.scores, federated.scores, blend_weight),
        scorers={},
        blend_components=BlendComponents(
            local=local.scorers, shared=federated.scorers, weight=blend_weight
        ),
    )


def _train_local(
    context: training.TrainingContext,
    rows: TrainingRows,
    study: StudyData,
    pools: ClientPools,
    epochs: Epochs,
) -> ArmResult:
    scorers = {
        client: training.train_scorer(
            context,
            rows[client],
            epochs,
            training.derive_seed(learner_stream(Learner.LOCAL), training.SeedComponent(index)),
            client,
        )
        for index, client in enumerate((*ClientId, *TemporalClientId))
        if client in rows
    }
    return ArmResult(scores=evaluation.score_per_client(scorers, study, pools), scorers=scorers)


def _log_arm(
    context: training.TrainingContext,
    key: RunKey,
    arm: ArmKey,
    rows: TrainingRows,
    watch: Stopwatch,
) -> None:
    context.trace.commit_arm(arm)
    logs.info(
        LogEvent.ARM_TRAINED,
        {
            **run_fields(key),
            LogField.ARM: arm.label(),
            LogField.TRAIN_ROWS: sum(chosen.size for chosen in rows.values()),
            LogField.SECONDS: watch.seconds(),
        },
    )


def _train_grid(
    context: training.TrainingContext,
    rows: TrainingRows,
    study: StudyData,
    pools: ClientPools,
    grids: FairnessGrids,
    key: RunKey,
) -> ResultsByArm:
    condition = ExposureCondition.PEER_PRESENT
    results: ResultsByArm = {}
    watch = Stopwatch()
    baseline = ArmKey(learner=Learner.FEDAVG, condition=condition, dose=None)
    federated = _federated_arm(context, rows, Learner.FEDAVG, 0.0, study, pools)
    results[baseline] = federated
    _log_arm(context, key, baseline, rows, watch)
    for epochs in grids.local_epochs:
        watch = Stopwatch()
        point = TuningPoint(parameter=TunedParameter.LOCAL_EPOCHS, level=epochs)
        arm = ArmKey(learner=Learner.LOCAL, condition=condition, dose=None, tuning=point)
        results[arm] = _train_local(context, rows, study, pools, epochs)
        _log_arm(context, key, arm, rows, watch)
    for strength in grids.fedprox_mu:
        watch = Stopwatch()
        point = TuningPoint(parameter=TunedParameter.FEDPROX_STRENGTH, level=strength)
        arm = ArmKey(learner=Learner.FEDPROX, condition=condition, dose=None, tuning=point)
        results[arm] = _federated_arm(context, rows, Learner.FEDPROX, strength, study, pools)
        _log_arm(context, key, arm, rows, watch)
    for epochs in grids.finetune_epochs:
        watch = Stopwatch()
        point = TuningPoint(parameter=TunedParameter.FINETUNE_EPOCHS, level=epochs)
        arm = ArmKey(learner=Learner.FEDAVG_FINETUNE, condition=condition, dose=None, tuning=point)
        results[arm] = _finetune_arm(context, federated, rows, epochs, study, pools)
        _log_arm(context, key, arm, rows, watch)
    return results


def _pool_validations(
    attributes: evaluation.RowAttributes,
    pools: ClientPools,
    evaluations: list[evaluation.ArmEvaluation],
) -> list[ValidationRecord]:
    calibration_ok = True
    for client, rows in pools.items():
        roles = attributes.roles[rows]
        own = attributes.clients[rows] == client
        calibration = roles == SplitRole.CALIBRATION
        calibration_ok &= own[calibration].all().item()
    hidden = np.concatenate([item.hidden_rows for item in evaluations])
    hidden_test_only = (attributes.roles[hidden] == SplitRole.TEST).all().item()
    return [
        ValidationRecord(
            check=ValidationCheck.THRESHOLD_FROM_BENIGN_CALIBRATION,
            passed=calibration_ok,
            detail=DetailMessage.CALIBRATION_ROWS,
        ),
        ValidationRecord(
            check=ValidationCheck.HIDDEN_ROWS_IN_TEST_ONLY,
            passed=hidden_test_only,
            detail=DetailMessage.HIDDEN_TEST_ONLY,
        ),
    ]


def _operating_validation(summary: SummaryTable, config: Config) -> ValidationRecord:
    fpr = summary.filter(
        (pl.col(Column.METRIC) == Metric.REALISED_FPR)
        & (pl.col(Column.ALPHA) == config.experiments.operating.primary_alpha)
        & (pl.col(Column.OPERATING_STATUS) == OperatingPointStatus.VALID)
    )
    values = fpr[Column.VALUE].to_numpy()
    deviation = (
        np.abs(values - config.experiments.operating.primary_alpha).max() if values.size else None
    )
    tolerance = config.experiments.operating.realised_fpr_tolerance
    return ValidationRecord(
        check=ValidationCheck.OPERATING_POINT_REALISED,
        passed=deviation is not None and (deviation <= tolerance).item(),
        detail=DetailMessage.OPERATING_DEVIATION.format(deviation=deviation),
    )


def _save_models(
    file: File, scorers: ClientScorers, blend_components: BlendComponents | None = None
) -> None:
    if scorers or blend_components is not None:
        file.parent.mkdir(parents=True, exist_ok=True)
        torch.save(
            {
                ModelCheckpointField.FORMAT: ModelCheckpointFormat.SCORERS,
                ModelCheckpointField.SCORERS: scorers,
                ModelCheckpointField.BLEND_COMPONENTS: blend_components,
            },
            file,
        )


def _environment(device: Device) -> EnvironmentRecord:
    return EnvironmentRecord(
        python=sys.version.split()[0],
        platform=platform.platform(),
        torch=torch.__version__,
        numpy=version(TrackedPackage.NUMPY),
        polars=version(TrackedPackage.POLARS),
        scikit_learn=version(TrackedPackage.SCIKIT_LEARN),
        device=device,
    )


def _execution(
    paths: Paths,
    config: Config,
    spec: ExperimentSpec,
    key: RunKey,
    source_snapshot: RunSourceSnapshot | None,
    workspace_snapshot_digest: Fingerprint | None,
) -> ExecutionRecord:
    record = ExecutionRecord(
        revision=git_revision(paths),
        sources_clean=sources_are_clean(paths),
        executed_at=datetime.now(UTC),
        protocol=config.fingerprint(),
        resolved_configuration=config.resolved_configuration(spec, key.mode),
        data=data_fingerprints(paths, spec.representation is not None),
        source_snapshot=source_snapshot,
        workspace_snapshot_digest=workspace_snapshot_digest,
    )
    if not record.sources_clean:
        logs.warning(LogEvent.SOURCES_DIRTY, run_fields(key))
    return record


@dataclass(frozen=True)
class LocalArm:
    result: ArmResult
    rows: TrainingRows


@dataclass(frozen=True)
class TrainedArms:
    arms: ResultsByArm
    trainings: TrainingByArm
    checks: tuple[ValidationRecord, ...] = ()
    placebo: Table | None = None
    blend_trainings: TrainingByArm | None = None


@dataclass(frozen=True)
class RunTables:
    operating: OperatingTable
    summary: SummaryTable
    clients: ClientCountsTable
    families: FamilyCountsTable
    discrimination: DiscriminationTable


@dataclass(frozen=True)
class RunTableWrite:
    paths: Paths
    key: RunKey
    config: Config
    study: StudyData
    targets: tuple[TargetPair, ...]
    masks: FamilyMasks
    pools: ClientPools
    results: ResultsByArm
    tables: RunTables
    exposure_table: ExposureTable


def _run_local(
    inputs: DesignInputs,
) -> LocalArm:
    spec, key, context = inputs.spec, inputs.key, inputs.context
    study, masks, pools = inputs.study, inputs.masks, inputs.pools
    orders, targets, budget = inputs.orders, inputs.targets, inputs.budget
    local_rows = design.select_training(
        orders,
        masks,
        design.exposure_spec(local_arm(), spec.exposure_mode, targets),
        {},
        budget,
    )
    arm_watch = Stopwatch()
    local = _train_local(context, local_rows, study, pools, context.config.local_epochs)
    _log_arm(context, key, local_arm(), local_rows, arm_watch)
    return LocalArm(result=local, rows=local_rows)


def _train_setting(
    inputs: DesignInputs,
    setting: ExposureSetting,
    rows: TrainingRows,
    local: ArmResult | None,
) -> ResultsByArm:
    spec, key, context = inputs.spec, inputs.key, inputs.context
    study, pools = inputs.study, inputs.pools
    condition, dose = setting.condition, setting.dose
    reported = tuple(learner for learner in global_learners() if learner in spec.learners)
    results: ResultsByArm = {}
    federated: ArmResult | None = None
    for learner in global_learners():
        needed = learner in reported or (
            learner is Learner.FEDAVG
            and {Learner.FEDAVG_FINETUNE, Learner.BLEND, Learner.LOCAL_HEAVY_BLEND} & set(reported)
        )
        if not needed:
            continue
        arm_watch = Stopwatch()
        weight = (
            spec.local_heavy_blend_weight
            if learner is Learner.LOCAL_HEAVY_BLEND
            else context.config.blend_weight
        )
        if weight is None:
            raise CtkError(FailureReason.SCHEMA_MISMATCH, ErrorMessage.BLEND_WEIGHT_INVALID)
        result = _train_learner(learner, context, rows, study, pools, local, federated, weight)
        if learner is Learner.FEDAVG:
            federated = result
        arm = ArmKey(learner=learner, condition=condition, dose=dose)
        if learner in reported:
            results[arm] = result
            _log_arm(context, key, arm, rows, arm_watch)
        else:
            context.trace.commit_arm(arm)
    return results


def _train_arms(
    inputs: DesignInputs,
    priorities: Priorities,
) -> TrainedArms:
    spec, config, key = inputs.spec, inputs.config, inputs.key
    context, study, masks = inputs.context, inputs.study, inputs.masks
    pools, orders, targets, budget = inputs.pools, inputs.orders, inputs.targets, inputs.budget
    if spec.design not in (
        ExperimentDesign.STANDARD,
        ExperimentDesign.REPRESENTATION,
        ExperimentDesign.PARTITION_OUTCOME_INDEPENDENT,
        ExperimentDesign.TEMPORAL_PERMISSIONS,
        ExperimentDesign.TEMPORAL_REFERENCE,
    ):
        designed = train_design_arms(inputs)
        return TrainedArms(
            arms=designed.arms,
            trainings=designed.trainings,
            checks=designed.checks,
            placebo=designed.placebo,
        )
    results: ResultsByArm = {}
    trainings: TrainingByArm = {}
    blend_trainings: TrainingByArm = {}
    if spec.fairness_grid:
        grid_rows = design.select_training(
            orders,
            masks,
            design.exposure_spec(local_arm(), spec.exposure_mode, targets),
            {},
            budget,
        )
        results.update(
            _train_grid(context, grid_rows, study, pools, config.experiments.fairness_grids, key)
        )
        trainings.update(dict.fromkeys(results, grid_rows))
    local: ArmResult | None = None
    local_rows: TrainingRows | None = None
    blends = {Learner.BLEND, Learner.LOCAL_HEAVY_BLEND}
    if not spec.fairness_grid and ({Learner.LOCAL} | blends) & set(spec.learners):
        trained_local = _run_local(inputs)
        local, local_rows = trained_local.result, trained_local.rows
        if Learner.LOCAL in spec.learners:
            results[local_arm()] = local
            trainings[local_arm()] = local_rows
    for setting in settings_for(spec, config):
        base = ArmKey(learner=Learner.CENTRAL, condition=setting.condition, dose=setting.dose)
        exposure_spec = design.exposure_spec(base, spec.exposure_mode, targets)
        allowed = design.allowed_dose_rows(study, masks, exposure_spec, priorities)
        rows = design.select_training(orders, masks, exposure_spec, allowed, budget)
        logs.info(
            LogEvent.EXPOSURE_SELECTED,
            {
                **run_fields(key),
                LogField.CONDITION: setting.condition,
                LogField.DOSE: setting.dose,
                LogField.TRAIN_ROWS: sum(chosen.size for chosen in rows.values()),
            },
        )
        condition_local = local
        condition_local_rows = local_rows
        if blends & set(spec.learners) and (
            setting.condition is not ExposureCondition.PEER_PRESENT or setting.dose is not None
        ):
            condition_local = _train_local(context, rows, study, pools, context.config.local_epochs)
            condition_local_rows = rows
            context.trace.commit_arm(
                ArmKey(learner=Learner.BLEND, condition=setting.condition, dose=setting.dose)
            )
        trained = _train_setting(inputs, setting, rows, condition_local)
        results.update(trained)
        trainings.update(dict.fromkeys(trained, rows))
        if condition_local_rows is not None:
            blend_trainings.update(
                {arm: condition_local_rows for arm in trained if arm.learner in blends}
            )
    return TrainedArms(arms=results, trainings=trainings, blend_trainings=blend_trainings)


def _write_tables(request: RunTableWrite) -> None:
    paths, key, config = request.paths, request.key, request.config
    study, targets, masks = request.study, request.targets, request.masks
    pools, results = request.pools, request.results
    tables, exposure_table = request.tables, request.exposure_table
    operating, summary = tables.operating, tables.summary
    clients, family_table, discrimination = tables.clients, tables.families, tables.discrimination
    write_table(
        family_descriptors(study, targets, masks, config.experiments.novelty),
        paths.run_file(key, Artifact.NOVELTY),
    )
    write_table(exposure_table, paths.run_file(key, Artifact.EXPOSURE))
    write_table(operating, paths.run_file(key, Artifact.THRESHOLDS))
    write_table(summary, paths.run_metric_file(key, Artifact.SUMMARY))
    write_table(clients, paths.run_metric_file(key, Artifact.CLIENT_METRICS))
    write_table(family_table, paths.run_metric_file(key, Artifact.FAMILY_METRICS))
    write_table(discrimination, paths.run_metric_file(key, Artifact.DISCRIMINATION))
    benign = clients.filter(pl.col(Column.POPULATION) == EvaluationPopulation.BENIGN)
    write_table(
        operating.join(
            benign.select(
                *evaluation.arm_columns(), Column.CLIENT, Column.ALPHA, Column.HITS, Column.TRIALS
            ),
            on=[*evaluation.arm_columns(), Column.CLIENT, Column.ALPHA],
            nulls_equal=True,
        ).with_columns((pl.col(Column.HITS) / pl.col(Column.TRIALS)).alias(Column.VALUE)),
        paths.run_metric_file(key, Artifact.OPERATING_POINTS),
    )
    for arm, result in results.items():
        write_table(
            evaluation.score_table(pools, result.scores),
            paths.run_scores_file(key, arm),
        )
        _save_models(paths.run_models_file(key, arm), result.scorers, result.blend_components)


@dataclass(frozen=True)
class EvaluatedArms:
    evaluations: list[evaluation.ArmEvaluation]
    tables: RunTables


def _evaluate_arms(
    results: ResultsByArm,
    pools: ClientPools,
    attributes: evaluation.RowAttributes,
    targets: tuple[TargetPair, ...],
    config: Config,
    spec: ExperimentSpec,
) -> EvaluatedArms:
    evaluations = [
        evaluation.evaluate_arm(
            arm, result.scores, pools, attributes, targets, config.experiments.operating
        )
        for arm, result in results.items()
    ]
    operating = pl.concat([item.operating for item in evaluations])
    clients = pl.concat([item.clients for item in evaluations])
    families = pl.concat([item.families for item in evaluations if item.families.height])
    discrimination = pl.concat(
        [item.discrimination for item in evaluations if item.discrimination.height]
    )
    rule = config.data.eligibility[spec.eligibility]
    summary = evaluation.summarize(
        clients, families, discrimination, operating, rule.own_domain_min_test
    )
    return EvaluatedArms(
        evaluations=evaluations,
        tables=RunTables(
            operating=operating,
            summary=summary,
            clients=clients,
            families=families,
            discrimination=discrimination,
        ),
    )


def _output_inventory(
    paths: Paths, key: RunKey, arms: tuple[ArmKey, ...]
) -> tuple[WorkingSourceFile, ...]:
    return tuple(
        WorkingSourceFile(
            name=file.relative_to(paths.root).as_posix(), digest=fingerprint_file(file)
        )
        for file in paths.run_artifact_files(key, arms)
    )


@logs.stage
def write_temporal_provenance(
    paths: Paths,
    config: Config,
    key: RunKey,
    targets: tuple[TargetPair, ...],
    provenance: Provenance,
    temporal: TemporalPreparedStudy,
    arms: tuple[ArmKey, ...],
    reference: TemporalReferenceReport | None = None,
) -> TemporalRunProvenance:
    if (chronological_pair(key.experiment) is None) != (reference is None):
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.TEMPORAL_TARGETS_CHANGED)
    if reference is not None:
        current = audit_matched_reference(temporal, config, key.seed)
        planning.require_temporal_reference_plan(paths, key, current)
        if planning.temporal_reference_plan(current) != planning.temporal_reference_plan(reference):
            raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.TEMPORAL_TARGETS_CHANGED)
    family_file = paths.run_file(key, Artifact.TEMPORAL_FAMILIES)
    feature_file = paths.run_file(key, Artifact.TEMPORAL_FEATURES)
    recorded = representations.temporal_feature_record(
        paths, config.experiments.experiments[key.experiment], temporal
    )
    write_table(recorded.families, family_file)
    write_table(recorded.features, feature_file)
    client_file = paths.run_file(key, Artifact.TEMPORAL_REFERENCE_CLIENTS)
    target_file = paths.run_file(key, Artifact.TEMPORAL_REFERENCE_TARGETS)
    if reference is not None:
        write_table(reference.audit.clients, client_file)
        write_table(reference.audit.targets, target_file)
        write_table(
            reference.audit.study.table.select(Column.ROW, Column.ROLE),
            paths.run_file(key, Artifact.TEMPORAL_REFERENCE_ROLES),
        )
        write_table(
            temporal.study.table.select(Column.ROW, Column.ROLE),
            paths.run_file(key, Artifact.TEMPORAL_SOURCE_ROLES),
        )
    if run_provenance(paths, config, key, targets) != provenance:
        raise CtkError(
            FailureReason.SOURCE_STATE,
            ErrorMessage.SOURCE_CHANGED_DURING_SNAPSHOT.format(path=paths.root),
        )
    return TemporalRunProvenance(
        protocol=temporal.protocol,
        preparation_config=temporal.config,
        inputs=temporal.inputs,
        validations=recorded.validations,
        family_audit=fingerprint_file(family_file),
        feature_audit=fingerprint_file(feature_file),
        reference=reference.identity if reference is not None else None,
        reference_validations=reference.audit.validations if reference is not None else (),
        reference_client_audit=fingerprint_file(client_file) if reference is not None else None,
        reference_target_audit=fingerprint_file(target_file) if reference is not None else None,
        outputs=_output_inventory(paths, key, arms),
    )


def _record_infeasible(paths: Paths, key: RunKey, provenance: Provenance) -> RunReport:
    directory = paths.run_dir(key)
    write_record(
        paths.run_file(key, Artifact.STATUS),
        RunStatusDocument(status=RunStatus.INFEASIBLE, reason=FailureReason.NO_ELIGIBLE_TARGETS),
    )
    logs.warning(
        LogEvent.RUN_INFEASIBLE,
        {**run_fields(key), LogField.REASON: FailureReason.NO_ELIGIBLE_TARGETS},
    )
    write_provenance(paths.provenance_file(directory), provenance)
    return RunReport(key=key, status=RunStatus.INFEASIBLE, reused=False, directory=directory)


def _log_validations(
    key: RunKey, validations: list[ValidationRecord], summary: SummaryTable
) -> None:
    for record in validations:
        report = logs.info if record.passed else logs.warning
        report(
            LogEvent.VALIDATION_PASSED if record.passed else LogEvent.VALIDATION_FAILED,
            {
                **run_fields(key),
                LogField.CHECK: record.check,
                LogField.DETAIL: record.detail,
            },
        )
    unresolved = summary.filter(
        pl.col(Column.OPERATING_STATUS) == OperatingPointStatus.INSUFFICIENT_EVIDENCE
    )[Column.ALPHA].unique()
    for alpha in unresolved.to_list():
        logs.warning(
            LogEvent.OPERATING_POINT_UNRESOLVED, {**run_fields(key), LogField.ALPHA: alpha}
        )


def execute_run(paths: Paths, config: Config, key: RunKey, overwrite: Overwrite) -> RunReport:
    if executing_snapshot_digest(paths) is not None:
        verify_snapshot_environment(paths)
        paths.validate_snapshot_output_isolation()
    with paths.run_lock(key):
        return _execute_run_locked(paths, config, key, overwrite)


def _run_reusable(
    paths: Paths,
    config: Config,
    key: RunKey,
    provenance: Provenance,
    state: RunState,
    workspace_snapshot_digest: Fingerprint | None,
) -> Passed:
    if not state.intact:
        return False
    manifest = read_record(paths.run_file(key, Artifact.MANIFEST), RunManifest)
    return (
        manifest.execution is not None
        and manifest.execution.workspace_snapshot_digest == workspace_snapshot_digest
        and is_reusable(paths.provenance_file(paths.run_dir(key)), provenance)
        and run_sources_match(paths, key)
        and representations.run_inputs_match(paths, config, key, manifest)
        and (
            chronological_pair(key.experiment) is None
            or planning.reference_manifest_matches_plan(paths, key, manifest)
        )
    )


@logs.step
def guard_orphaned_outputs(paths: Paths, key: RunKey, overwrite: Overwrite) -> None:
    directory = paths.run_dir(key)
    if (
        not overwrite
        and not paths.run_file(key, Artifact.STATUS).is_file()
        and directory.is_dir()
        and any(item.name != Artifact.RUN_LOCK for item in directory.iterdir())
    ):
        raise CtkError(
            FailureReason.SOURCE_STATE, ErrorMessage.RUN_ORPHANED_OUTPUTS.format(path=directory)
        )


def _verify_run_inputs(
    paths: Paths,
    config: Config,
    key: RunKey,
    inputs: tuple[WorkingSourceFile, ...],
    source_snapshot: RunSourceSnapshot | None,
    workspace_snapshot_digest: Fingerprint | None,
) -> None:
    if representations.run_input_inventory(paths, config, key) != inputs:
        raise CtkError(
            FailureReason.SOURCE_STATE,
            ErrorMessage.SOURCE_CHANGED_DURING_SNAPSHOT.format(path=paths.root),
        )
    validate_run_sources(paths, key, source_snapshot)
    if workspace_snapshot_digest is not None:
        verify_run_preprocessing_inputs(paths, config, key, inputs)
        verify_snapshot_environment(paths)
    if (
        workspace_snapshot_digest is not None
        and executing_snapshot_digest(paths) != workspace_snapshot_digest
    ):
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.CAMPAIGN_SOURCE_CHANGED)


@logs.stage
def prepare_temporal_for_run(
    paths: Paths, config: Config, key: RunKey, targets: tuple[TargetPair, ...]
) -> TemporalRunInputs:
    spec = config.experiments.experiments[key.experiment]
    if spec.design not in (
        ExperimentDesign.TEMPORAL_PERMISSIONS,
        ExperimentDesign.TEMPORAL_REFERENCE,
    ):
        return None, None
    prepared = prepare_temporal_permissions_locked(paths, config.temporal_permissions())
    plan = read_record(paths.plan_file(key.mode, Artifact.PLAN), PlanSummary)
    if prepared.targets != targets or prepared.protocol != plan.temporal_protocol:
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.TEMPORAL_TARGETS_CHANGED)
    if spec.design is ExperimentDesign.TEMPORAL_REFERENCE:
        reference = audit_matched_reference(prepared, config, key.seed)
        planning.require_temporal_reference_plan(paths, key, reference)
        return prepared, reference
    return prepared, None


def _run_study(
    paths: Paths,
    config: Config,
    spec: ExperimentSpec,
    partition_key: PartitionKey,
    prepared: TemporalRunInputs,
) -> StudyData:
    temporal, reference = prepared
    if temporal is None:
        return representations.load_experiment_study(paths, config, spec, partition_key)
    study = temporal.study if reference is None else reference.audit.study
    if spec.temporal_features is TemporalFeatureSet.STATIC_WIDE:
        return representations.load_temporal_wide(paths, study)
    return study


def _reused_run(
    paths: Paths,
    config: Config,
    key: RunKey,
    overwrite: Overwrite,
    provenance: Provenance,
    workspace_snapshot_digest: Fingerprint | None,
) -> RunReport | None:
    if overwrite:
        return None
    directory = paths.run_dir(key)
    state = planning.run_state(paths, key)
    if state.status is not RunStatus.COMPLETED:
        if paths.run_file(key, Artifact.STATUS).is_file():
            raise CtkError(
                FailureReason.SOURCE_STATE,
                ErrorMessage.NONCOMPLETED_RUN_EXISTS.format(path=directory),
            )
        return None
    if not _run_reusable(paths, config, key, provenance, state, workspace_snapshot_digest):
        raise CtkError(
            FailureReason.SOURCE_STATE, ErrorMessage.COMPLETED_RUN_STALE.format(path=directory)
        )
    if workspace_snapshot_digest is not None:
        verify_run_preprocessing_inputs(
            paths, config, key, representations.run_input_inventory(paths, config, key)
        )
    logs.info(LogEvent.RUN_REUSED, run_fields(key))
    return RunReport(key=key, status=RunStatus.COMPLETED, reused=True, directory=directory)


def _design_validations(
    paths: Paths,
    spec: ExperimentSpec,
    trained: TrainedArms,
    temporal: TemporalPreparedStudy | None,
    reference: TemporalReferenceReport | None,
) -> list[ValidationRecord]:
    validations: list[ValidationRecord] = []
    if {Learner.BLEND, Learner.LOCAL_HEAVY_BLEND} & set(spec.learners):
        validations.append(
            design.validate_blend_components(trained.trainings, trained.blend_trainings or {})
        )
    if reference is not None:
        validations.extend(reference.audit.validations)
    elif temporal is not None:
        validations.extend(
            representations.temporal_feature_record(paths, spec, temporal).validations
        )
    return validations


def _write_run_tables(
    tables: RunTableWrite,
    spec: ExperimentSpec,
    context: training.TrainingContext,
    trained: TrainedArms,
    validations: list[ValidationRecord],
) -> None:
    paths, key = tables.paths, tables.key
    _write_tables(tables)
    write_table(records_to_frame(context.trace.rows), paths.run_file(key, Artifact.TRAINING))
    if trained.placebo is not None:
        write_table(trained.placebo, paths.run_file(key, Artifact.PLACEBO_PAIRS))
    if spec.design is ExperimentDesign.MATCHED_REPLACEMENT:
        write_table(
            design.replacement_diagnostics(tables.study, trained.trainings),
            paths.run_file(key, Artifact.REPLACEMENT_DIAGNOSTICS),
        )
    write_record(
        paths.run_file(key, Artifact.VALIDATION), ValidationDocument(validations=tuple(validations))
    )


def _evidence_class(spec: ExperimentSpec) -> EvidenceClass | None:
    if spec.design in (
        ExperimentDesign.PARTITION_OUTCOME_INDEPENDENT,
        ExperimentDesign.TEMPORAL_PERMISSIONS,
        ExperimentDesign.TEMPORAL_REFERENCE,
    ):
        return EvidenceClass.POST_HOC_DIAGNOSTIC
    return None


@dataclass(frozen=True)
class PreparedDesign:
    inputs: DesignInputs
    attributes: evaluation.RowAttributes


def _prepare_design(
    paths: Paths,
    config: Config,
    key: RunKey,
    spec: ExperimentSpec,
    targets: tuple[TargetPair, ...],
    partition_key: PartitionKey,
    prepared: TemporalRunInputs,
) -> PreparedDesign:
    study = _run_study(paths, config, spec, partition_key, prepared)
    families = tuple(dict.fromkeys(pair.family for pair in targets))
    masks = design.family_masks(study, families)
    attributes = evaluation.row_attributes(study, masks)
    pools = evaluation.build_pools(attributes, targets)
    context = training.TrainingContext(
        features=study.features,
        labels=attributes.labels,
        config=config.training_for(key.mode),
        family=spec.model_family,
        device=resolve_device(config.project.device),
        seed=training.derive_seed(key.seed, training.SeedComponent(key.salt)),
        transform_rule=representations.transform_rule(spec, config),
    )
    inputs = DesignInputs(
        spec=spec,
        config=config,
        key=key,
        context=context,
        study=study,
        masks=masks,
        pools=pools,
        orders=design.training_orders(study, key.seed, key.salt),
        targets=targets,
        budget=config.experiments.budgets[spec.budget],
    )
    return PreparedDesign(inputs=inputs, attributes=attributes)


def _run_validations(
    paths: Paths,
    config: Config,
    inputs: DesignInputs,
    attributes: evaluation.RowAttributes,
    trained: TrainedArms,
    evaluated: EvaluatedArms,
    prepared: TemporalRunInputs,
) -> list[ValidationRecord]:
    spec = inputs.spec
    temporal, reference = prepared
    return [
        *design.validate_exposure(
            inputs.study,
            trained.trainings,
            inputs.masks,
            inputs.targets,
            spec.exposure_mode,
            config.data.eligibility[spec.eligibility].peer_min_fit,
            inputs.orders,
        ),
        *_pool_validations(attributes, inputs.pools, evaluated.evaluations),
        *trained.checks,
        *_design_validations(paths, spec, trained, temporal, reference),
        _operating_validation(evaluated.tables.summary, config),
    ]


@dataclass(frozen=True)
class RunSeal:
    paths: Paths
    config: Config
    inputs: DesignInputs
    partition: PartitionKey
    provenance: Provenance
    status: RunStatus
    arms: tuple[ArmKey, ...]
    source_snapshot: RunSourceSnapshot | None
    workspace_snapshot_digest: Fingerprint | None
    input_inventory: tuple[WorkingSourceFile, ...]
    prepared: TemporalRunInputs


def _seal_run(seal: RunSeal) -> None:
    paths, config, inputs = seal.paths, seal.config, seal.inputs
    key, spec, targets = inputs.key, inputs.spec, inputs.targets
    temporal, reference = seal.prepared
    temporal_record: TemporalRunProvenance | None = None
    if temporal is not None:
        temporal_record = write_temporal_provenance(
            paths, config, key, targets, seal.provenance, temporal, seal.arms, reference
        )
    output_inventory = (
        temporal_record.outputs if temporal_record else _output_inventory(paths, key, seal.arms)
    )
    _verify_run_inputs(
        paths,
        config,
        key,
        seal.input_inventory,
        seal.source_snapshot,
        seal.workspace_snapshot_digest,
    )
    write_record(
        paths.run_file(key, Artifact.MANIFEST),
        RunManifest(
            key=key,
            partition=seal.partition,
            targets=targets,
            arms=seal.arms,
            budget=inputs.budget,
            training=fingerprint_model(inputs.context.config),
            config=config.run_fingerprint(spec, key.mode),
            provenance=seal.provenance,
            environment=_environment(inputs.context.device),
            status=seal.status,
            execution=_execution(
                paths,
                config,
                spec,
                key,
                seal.source_snapshot,
                seal.workspace_snapshot_digest,
            ),
            evidence_class=_evidence_class(spec),
            temporal=temporal_record,
            outputs=output_inventory,
            inputs=seal.input_inventory,
        ),
    )
    write_provenance(paths.provenance_file(paths.run_dir(key)), seal.provenance)
    write_record(
        paths.run_file(key, Artifact.STATUS), RunStatusDocument(status=seal.status, reason=None)
    )


def _timed_evaluation(
    inputs: DesignInputs, attributes: evaluation.RowAttributes, results: ResultsByArm
) -> EvaluatedArms:
    watch = Stopwatch()
    evaluated = _evaluate_arms(
        results, inputs.pools, attributes, inputs.targets, inputs.config, inputs.spec
    )
    logs.info(
        LogEvent.EVALUATION_FINISHED,
        {
            **run_fields(inputs.key),
            LogField.ARMS: len(results),
            LogField.SECONDS: watch.seconds(),
        },
    )
    return evaluated


def _log_run_started(inputs: DesignInputs) -> None:
    logs.info(
        LogEvent.RUN_STARTED,
        {
            **run_fields(inputs.key),
            LogField.DEVICE: inputs.context.device,
            LogField.TARGETS: len(inputs.targets),
            LogField.BUDGET: inputs.budget,
            LogField.ARMS: planned_arm_count(inputs.spec, inputs.config, len(inputs.targets)),
        },
    )


def _run_status(validations: list[ValidationRecord]) -> RunStatus:
    structural = [v for v in validations if v.check is not ValidationCheck.OPERATING_POINT_REALISED]
    return RunStatus.COMPLETED if all(v.passed for v in structural) else RunStatus.FAILED_VALIDATION


def _execute_run_locked(
    paths: Paths, config: Config, key: RunKey, overwrite: Overwrite
) -> RunReport:
    directory = paths.run_dir(key)
    workspace_snapshot_digest = executing_snapshot_digest(paths)
    require_plans(paths, config, (key.mode,))
    guard_orphaned_outputs(paths, key, overwrite)
    planned = planning.planned_targets(paths, key)
    planned_status, targets = planned.status, planned.targets
    provenance = run_provenance(paths, config, key, targets)
    reused = _reused_run(paths, config, key, overwrite, provenance, workspace_snapshot_digest)
    if reused is not None:
        return reused
    if planned_status is RunStatus.INFEASIBLE:
        return _record_infeasible(paths, key, provenance)
    input_inventory = representations.run_input_inventory(paths, config, key)
    if workspace_snapshot_digest is not None:
        verify_run_preprocessing_inputs(paths, config, key, input_inventory)
    write_record(
        paths.run_file(key, Artifact.STATUS),
        RunStatusDocument(status=RunStatus.INCOMPLETE, reason=None),
    )
    source_snapshot = capture_run_sources(paths, key)
    spec = config.experiments.experiments[key.experiment]
    prepared = prepare_temporal_for_run(paths, config, key, targets)
    partition_key = PartitionKey(
        seed=key.seed,
        salt=key.salt,
        grouping=spec.grouping,
        profile=spec.eligibility,
        selection=spec.partition_selection,
    )
    configure_determinism()
    prepared_design = _prepare_design(paths, config, key, spec, targets, partition_key, prepared)
    inputs, attributes = prepared_design.inputs, prepared_design.attributes
    study, masks, pools = inputs.study, inputs.masks, inputs.pools
    context = inputs.context
    priorities = design.row_priorities(study, key.seed, key.salt)
    watch = Stopwatch()
    _log_run_started(inputs)
    trained = _train_arms(inputs, priorities)
    results, trainings = trained.arms, trained.trainings
    evaluated = _timed_evaluation(inputs, attributes, results)
    summary = evaluated.tables.summary
    exposure_table = pl.concat(
        [design.exposure_counts(trainings[arm], masks, arm) for arm in trainings]
    )
    validations = _run_validations(paths, config, inputs, attributes, trained, evaluated, prepared)
    _log_validations(key, validations, summary)
    status = _run_status(validations)
    _write_run_tables(
        RunTableWrite(
            paths=paths,
            key=key,
            config=config,
            study=study,
            targets=targets,
            masks=masks,
            pools=pools,
            results=results,
            tables=evaluated.tables,
            exposure_table=exposure_table,
        ),
        spec,
        context,
        trained,
        validations,
    )
    _seal_run(
        RunSeal(
            paths=paths,
            config=config,
            inputs=inputs,
            partition=partition_key,
            provenance=provenance,
            status=status,
            arms=tuple(results),
            source_snapshot=source_snapshot,
            workspace_snapshot_digest=workspace_snapshot_digest,
            input_inventory=input_inventory,
            prepared=prepared,
        )
    )
    logs.info(
        LogEvent.RUN_FINISHED,
        {
            **run_fields(key),
            LogField.STATUS: status,
            LogField.ARMS: len(results),
            LogField.SECONDS: watch.seconds(),
        },
    )
    return RunReport(key=key, status=status, reused=False, directory=directory)


@logs.stage
def require_plans(paths: Paths, config: Config, modes: ModeSelection) -> None:
    for mode in modes:
        summary_file = paths.plan_file(mode, Artifact.PLAN)
        if not summary_file.is_file():
            raise CtkError(
                FailureReason.NO_ELIGIBLE_TARGETS, ErrorMessage.PLAN_MISSING.format(mode=mode)
            )
        try:
            plan = read_record(summary_file, PlanSummary)
        except (OSError, ValidationError) as error:
            raise CtkError(
                FailureReason.NO_ELIGIBLE_TARGETS, ErrorMessage.PLAN_STALE.format(mode=mode)
            ) from error
        matrix = paths.plan_file(mode, Artifact.RUN_MATRIX)
        assignments = paths.plan_file(mode, Artifact.FAMILY_ASSIGNMENTS)
        workspace_snapshot_digest = executing_snapshot_digest(paths)
        preprocessing_marker = paths.outputs / Artifact.PREPROCESSING_SNAPSHOT
        reference_seeds = tuple(
            dict.fromkeys(
                key.seed
                for key in config.mode_keys(mode)
                if config.experiments.experiments[key.experiment].design
                is ExperimentDesign.TEMPORAL_REFERENCE
            )
        )
        if (
            plan.mode is not mode
            or plan.config_fingerprint != config.fingerprint()
            or plan.source_digest != working_source_digest(paths)
            or plan.workspace_snapshot_digest != workspace_snapshot_digest
            or tuple(item.identity.seed for item in plan.temporal_references) != reference_seeds
            or any(
                item.identity.protocol != plan.temporal_protocol
                or item.identity.reference_config != plan.config_fingerprint
                or item.identity.preparation_config != config.temporal_permissions().fingerprint()
                for item in plan.temporal_references
            )
            or (
                workspace_snapshot_digest is not None
                and (
                    not preprocessing_marker.is_file()
                    or plan.preprocessing_digest != fingerprint_file(preprocessing_marker)
                )
            )
            or not matrix.is_file()
            or plan.matrix_digest != fingerprint_file(matrix)
            or not assignments.is_file()
            or plan.assignments_digest != fingerprint_file(assignments)
            or (
                mode is ExecutionMode.TEMPORAL
                and (
                    plan.temporal_inputs != temporal_input_fingerprint(paths, config)
                    or plan.temporal_protocol is None
                )
            )
        ):
            raise CtkError(
                FailureReason.NO_ELIGIBLE_TARGETS, ErrorMessage.PLAN_STALE.format(mode=mode)
            )


def _execute_keys(
    paths: Paths, config: Config, keys: RunPlan, overwrite: Overwrite
) -> list[RunReport]:
    return [execute_run(paths, config, key, overwrite) for key in keys]


@logs.stage
def run_experiment(
    paths: Paths, config: Config, experiment: ExperimentName, overwrite: Overwrite
) -> list[RunReport]:
    keys = config.campaign_keys(experiment)
    if not keys:
        raise CtkError(
            FailureReason.NO_ELIGIBLE_TARGETS,
            ErrorMessage.EXPERIMENT_NOT_RUNNABLE.format(experiment=experiment),
        )
    require_plans(paths, config, config.experiments.campaign_modes(experiment))
    return _execute_keys(paths, config, keys, overwrite)


def execute_campaign_run(paths: Paths, config: Config, key: RunKey) -> RunReport:
    require_plans(paths, config, (key.mode,))
    return execute_run(paths, config, key, overwrite=False)


@logs.stage
def run_smoke(paths: Paths, config: Config, overwrite: Overwrite) -> list[RunReport]:
    run_plan(paths, config, ExecutionMode.SMOKE)
    reports = _execute_keys(paths, config, config.mode_keys(ExecutionMode.SMOKE), overwrite)
    for report in reports:
        summary = (
            pl.read_parquet(paths.run_metric_file(report.key, Artifact.SUMMARY))
            if report.status is RunStatus.COMPLETED
            else None
        )
        if summary is None or summary.filter(pl.col(Column.VALUE).is_null()).height:
            detail = (
                read_record(paths.run_file(report.key, Artifact.VALIDATION), ValidationDocument)
                if paths.run_file(report.key, Artifact.VALIDATION).is_file()
                else report.status
            )
            raise CtkError(
                FailureReason.NO_ELIGIBLE_TARGETS,
                ErrorMessage.SMOKE_INCOMPLETE.format(detail=detail),
            )
    with paths.workspace_lock():
        run_mode_report(paths, config, ExecutionMode.SMOKE)
    return reports
