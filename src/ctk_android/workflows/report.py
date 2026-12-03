import numpy as np
import polars as pl

from ctk_android import logs
from ctk_android.analysis.design_effects import (
    controls_effects,
    controls_experiments,
    descriptor_by_family,
    design_experiments,
    dose_consistency,
    dose_effects,
    dose_experiments,
    dose_family_curves,
    eligibility_stability_summary,
    eligibility_stability_table,
    eligibility_table,
    large_family_effect_table,
    large_family_summary,
    large_seed_effects,
    matched_replacement_effects,
    matched_replacement_summary,
    novelty_association,
    placebo_table,
    representation_experiments,
    representation_tables,
    stability_seed_table,
    with_experiment_descriptor,
)
from ctk_android.analysis.diagnostic_synthesis import (
    influence_tables,
    synthesis_cells,
    synthesis_diagnostics,
    synthesis_experiments,
)
from ctk_android.analysis.diagnostics import (
    control_cells,
    control_diagnostics,
    dose_diagnostics,
    equal_fpr_effects,
    equal_fpr_sensitivity,
    labelled,
    score_health,
    scored_targets,
)
from ctk_android.analysis.robustness_and_transfer import (
    aggregate_metric_masking,
    anchored_client_selection,
    anchored_worst_client,
    client_ctk_analysis,
    ctk_heterogeneity_components,
    ctk_robustness_synthesis,
    ctk_variance_components,
    family_client_ctk,
    family_mechanism_patterns,
    family_predictor_associations,
    federated_arm_tradeoff,
    frozen_drift,
    hidden_cells,
    mechanism_headroom,
    natural_scarcity_comparison,
    negative_transfer_decomposition,
    operating_point_fidelity,
    permutation_control_audit,
    robustness_table,
    select_hyperparameters,
)
from ctk_android.analysis.statistics import (
    cluster_bootstrap_difference,
    decompose,
    dose_curve,
    dose_recall,
    effective_peer_dose,
    family_seed_effects,
    inference_sensitivity_table,
    mean_family_effects,
    paired_effect_table,
)
from ctk_android.config import Config
from ctk_android.data.cache import (
    read_record,
    records_to_frame,
    write_table,
)
from ctk_android.data.partitions import load_lamda_study, study_table
from ctk_android.data.preparation import read_family_set
from ctk_android.enums import (
    AnalysisStage,
    Artifact,
    ClientId,
    Column,
    DiagnosticColumn,
    ErrorMessage,
    Estimand,
    EvaluationPopulation,
    EvidenceClass,
    ExecutionMode,
    ExperimentDesign,
    ExperimentName,
    ExposureCondition,
    FailureReason,
    FamilyLabelSource,
    FamilySetName,
    Learner,
    LogEvent,
    LogField,
    Metric,
    OperatingPointStatus,
    PromotionBlock,
    PromotionState,
    ReportFigure,
    ReportStage,
    ReportTable,
    ResultsFile,
    RunStatus,
    Separator,
    SplitRole,
    Stage,
    StudyName,
    TemporalFeatureSet,
    ValidationCheck,
)
from ctk_android.experiment.planning import planned_targets, run_state
from ctk_android.logs import Stopwatch
from ctk_android.paths import Paths
from ctk_android.reporting.artifacts import (
    collect_evidence,
    collect_placebo_pairs,
    promote,
    promote_design_study,
    promote_diagnostics,
    promote_evidence_figures,
    promote_hidden_family,
    promote_large_family,
    publish_evidence_statistics,
    require_final_state,
    validate_results,
    validated_manifest,
)
from ctk_android.reporting.figures import build_evidence_figures, build_figures
from ctk_android.reporting.tables import (
    build_tables,
    client_fpr_summary,
    operating_calibration,
    primary_calibration_sensitivity,
    training_convergence,
)
from ctk_android.types import (
    Alpha,
    ArmKey,
    ArtifactOutputs,
    AssociationMap,
    AssociationRow,
    ClusterRow,
    ClusterTable,
    ControlDiagnostics,
    CtkError,
    DecompositionTable,
    DesignPromotion,
    DiagnosticOutputs,
    DiagnosticRow,
    DiagnosticRows,
    DiagnosticTable,
    DoseCurveTable,
    DoseDiagnostics,
    EffectsTable,
    FamilyEffectsTable,
    FamilySeedTable,
    GroupIds,
    HitVectors,
    InfluenceTables,
    PartitionKey,
    PlannedTargetsBySeed,
    PromotedOutput,
    PromotionDecision,
    ReportStages,
    RepresentationDiagnostics,
    RepresentationSeedMap,
    RobustnessTable,
    RunEvidence,
    RunIndexTable,
    RunKey,
    RunManifest,
    RunPlan,
    ScoredRun,
    SeedPairsTables,
    SelectionTable,
    StudyCache,
    StudyTable,
    SupportCount,
    SynthesisDiagnostics,
    TargetsTable,
    ValidationDocument,
    ValidationRecords,
)


def _associations(
    evidence: RunEvidence, family_table: FamilyEffectsTable, config: Config
) -> AssociationMap:
    result: AssociationMap = {}
    for experiment in (ExperimentName.CONTROLLED_EXPOSURE, ExperimentName.REPLICATION_FAMILY_SET):
        gains = family_table.filter(
            (pl.col(Column.EXPERIMENT) == experiment) & (pl.col(Column.LEARNER) == Learner.FEDAVG)
        ).select(Column.FAMILY, Column.CTK_GAIN)
        scores = descriptor_by_family(
            evidence.novelty.filter(pl.col(Column.EXPERIMENT) == experiment),
            config.experiments.novelty.primary_descriptor,
        )
        joined = gains.join(scores, on=Column.FAMILY).sort(Column.FAMILY)
        result[experiment] = novelty_association(
            joined[Column.CTK_GAIN].to_numpy(), joined[Column.NOVELTY].to_numpy(), config.statistics
        )
    return result


def _cluster_row(paths: Paths, config: Config, key: RunKey, alpha: Alpha) -> ClusterRow | None:
    manifest = read_record(paths.run_file(key, Artifact.MANIFEST), RunManifest)
    study = load_lamda_study(
        paths,
        manifest.partition,
        config.data,
        FamilyLabelSource.OBSERVED,
        config.experiments.permutation_seed_offset,
    )
    table = study.table
    roles, labels = table[Column.ROLE].to_numpy(), table[Column.LABEL].to_numpy()
    names, components = table[Column.FAMILY].to_numpy(), table[Column.COMPONENT].to_numpy()
    thresholds = pl.read_parquet(paths.run_file(key, Artifact.THRESHOLDS)).filter(
        (pl.col(Column.LEARNER) == Learner.FEDAVG)
        & (pl.col(Column.ALPHA) == alpha)
        & pl.col(Column.DOSE).is_null()
    )
    hits: HitVectors = {
        ExposureCondition.PEER_PRESENT: [],
        ExposureCondition.FAMILY_ABSENT_EVERYWHERE: [],
    }
    groups: list[GroupIds] = []
    for condition, collected in hits.items():
        arm = ArmKey(learner=Learner.FEDAVG, condition=condition, dose=None)
        scored = pl.read_parquet(paths.run_scores_file(key, arm))
        for client in ClientId:
            families = [pair.family for pair in manifest.targets if pair.client is client]
            own = scored.filter(pl.col(Column.TARGET_CLIENT) == client)
            pool = own[Column.ROW].to_numpy()
            unseen = (
                (roles[pool] == SplitRole.TEST)
                & (labels[pool] == 1)
                & np.isin(names[pool], families)
            )
            threshold = thresholds.filter(
                (pl.col(Column.CLIENT) == client) & (pl.col(Column.CONDITION) == condition)
            )[Column.THRESHOLD].item()
            collected.append((own[Column.SCORE].to_numpy()[unseen] > threshold).astype(np.int64))
            if condition is ExposureCondition.PEER_PRESENT:
                groups.append(components[pool][unseen].astype(np.int64))
    peer = np.concatenate(hits[ExposureCondition.PEER_PRESENT])
    absent = np.concatenate(hits[ExposureCondition.FAMILY_ABSENT_EVERYWHERE])
    group_ids = np.unique(np.concatenate(groups), return_inverse=True)[1].reshape(-1)
    interval = cluster_bootstrap_difference(
        peer,
        absent,
        np.ones(peer.size, dtype=np.int64),
        group_ids,
        config.statistics.cluster_bootstrap_resamples,
        config.statistics.statistics_seed,
        config.statistics.confidence_level,
    )
    if interval is None:
        return None
    return ClusterRow(
        experiment=key.experiment,
        seed=key.seed,
        salt=key.salt,
        ci_low=interval.low,
        ci_high=interval.high,
    )


def _cluster_intervals(
    paths: Paths, config: Config, mode: ExecutionMode, evidence: RunEvidence
) -> ClusterTable:
    alpha = config.experiments.operating.primary_alpha
    completed = evidence.index.filter(
        (pl.col(Column.EXPERIMENT) == ExperimentName.CONTROLLED_EXPOSURE)
        & (pl.col(Column.STATUS) == RunStatus.COMPLETED)
    )
    rows = [
        _cluster_row(
            paths,
            config,
            RunKey(
                mode=mode,
                experiment=record[Column.EXPERIMENT],
                seed=record[Column.SEED],
                salt=record[Column.SALT],
            ),
            alpha,
        )
        for record in completed.iter_rows(named=True)
    ]
    return records_to_frame([row for row in rows if row is not None])


def _stage_finished(stage: AnalysisStage, watch: Stopwatch) -> None:
    logs.info(
        LogEvent.ANALYSIS_STAGE_FINISHED,
        {LogField.STAGE: stage, LogField.SECONDS: watch.seconds()},
    )


def _write_post_confirmatory(
    paths: Paths,
    config: Config,
    mode: ExecutionMode,
    evidence: RunEvidence,
    effects: EffectsTable,
    family_seed: FamilySeedTable,
    family_table: FamilyEffectsTable,
    robustness: RobustnessTable,
) -> None:
    write_table(
        anchored_worst_client(evidence.clients, config),
        paths.analysis_file(mode, Artifact.ANCHORED_WORST_CLIENT),
    )
    write_table(
        client_ctk_analysis(evidence.clients, evidence.families, config),
        paths.analysis_file(mode, Artifact.CLIENT_CTK),
    )
    write_table(
        family_client_ctk(evidence.families, config),
        paths.analysis_file(mode, Artifact.FAMILY_CLIENT_CTK),
    )
    write_table(
        ctk_variance_components(family_seed), paths.analysis_file(mode, Artifact.CTK_VARIANCE)
    )
    write_table(
        family_predictor_associations(family_table),
        paths.analysis_file(mode, Artifact.FAMILY_ASSOCIATIONS),
    )
    write_table(
        anchored_client_selection(evidence.clients, config),
        paths.analysis_file(mode, Artifact.ANCHORED_CLIENT_SELECTION),
    )
    write_table(
        federated_arm_tradeoff(evidence.summary, config),
        paths.analysis_file(mode, Artifact.ARM_TRADEOFF),
    )
    write_table(
        ctk_robustness_synthesis(effects, robustness, config),
        paths.analysis_file(mode, Artifact.ROBUSTNESS_SYNTHESIS),
    )
    write_table(
        family_mechanism_patterns(family_table), paths.analysis_file(mode, Artifact.FAMILY_PATTERNS)
    )
    write_table(
        natural_scarcity_comparison(effects, family_seed, config),
        paths.analysis_file(mode, Artifact.NATURAL_COMPARISON),
    )
    write_table(
        permutation_control_audit(effects, config),
        paths.analysis_file(mode, Artifact.PERMUTATION_AUDIT),
    )
    write_table(
        mechanism_headroom(evidence.summary, config),
        paths.analysis_file(mode, Artifact.MECHANISM_HEADROOM),
    )
    write_table(
        operating_point_fidelity(evidence.summary),
        paths.analysis_file(mode, Artifact.OPERATING_FIDELITY),
    )


def _write_analysis_tables(
    paths: Paths,
    config: Config,
    mode: ExecutionMode,
    evidence: RunEvidence,
    decomposition: DecompositionTable,
    family_table: FamilyEffectsTable,
    dose: DoseCurveTable,
) -> None:
    write_table(evidence.index, paths.analysis_file(mode, Artifact.RUN_INDEX))
    calibration = operating_calibration(paths, config, mode, evidence.index)
    write_table(calibration, paths.analysis_file(mode, Artifact.OPERATING_CALIBRATION))
    write_table(
        client_fpr_summary(calibration),
        paths.analysis_file(mode, Artifact.OPERATING_CLIENT_SUMMARY),
    )
    write_table(
        training_convergence(paths, mode, evidence.index),
        paths.analysis_file(mode, Artifact.TRAINING_CONVERGENCE),
    )
    write_table(evidence.summary, paths.analysis_file(mode, Artifact.ARM_METRICS))
    write_table(decomposition, paths.analysis_file(mode, Artifact.COLLABORATION_DECOMPOSITION))
    write_table(
        with_experiment_descriptor(
            family_table, evidence.novelty, config.experiments.novelty.primary_descriptor
        ),
        paths.analysis_file(mode, Artifact.FAMILY_RESCUE),
    )
    write_table(dose, paths.analysis_file(mode, Artifact.PEER_DOSE_RESPONSE))


def _write_inference_tables(
    paths: Paths,
    config: Config,
    mode: ExecutionMode,
    associations: AssociationMap,
    robustness: RobustnessTable,
    effects: EffectsTable,
    decomposition: DecompositionTable,
    clusters: ClusterTable,
) -> None:
    write_table(
        records_to_frame(
            [
                AssociationRow(
                    experiment=experiment,
                    rho=association.rho,
                    p_value=association.p_value,
                    ci_low=association.interval.low if association.interval else None,
                    ci_high=association.interval.high if association.interval else None,
                    families=association.families,
                )
                for experiment, association in associations.items()
                if association is not None
            ]
        ),
        paths.analysis_file(mode, Artifact.FEATURE_NOVELTY),
    )
    write_table(robustness, paths.analysis_file(mode, Artifact.ROBUSTNESS))
    write_table(effects, paths.statistics_file(mode, Artifact.PAIRED_EFFECTS))
    write_table(
        inference_sensitivity_table(decomposition, config),
        paths.statistics_file(mode, Artifact.INFERENCE_SENSITIVITY),
    )
    write_table(clusters, paths.statistics_file(mode, Artifact.CLUSTER_BOOTSTRAP))


@logs.stage
def run_analysis(paths: Paths, config: Config, mode: ExecutionMode) -> None:
    evidence = collect_evidence(paths, config, mode, fairness=False)
    logs.info(
        LogEvent.EVIDENCE_COLLECTED,
        {
            LogField.MODE: mode,
            LogField.RUNS: evidence.index.height,
            LogField.COMPLETED: evidence.index.filter(
                pl.col(Column.STATUS) == RunStatus.COMPLETED
            ).height,
            LogField.FAILED: evidence.index.filter(
                pl.col(Column.STATUS) == RunStatus.FAILED_VALIDATION
            ).height,
        },
    )
    if evidence.summary.height == 0:
        raise CtkError(FailureReason.NO_COMPLETED_RUNS, ErrorMessage.NO_EVIDENCE.format(mode=mode))
    alpha = config.experiments.operating.primary_alpha
    watch = Stopwatch()
    decomposition = decompose(evidence.summary)
    _stage_finished(AnalysisStage.DECOMPOSITION, watch)
    watch = Stopwatch()
    effects = paired_effect_table(decomposition, config)
    _stage_finished(AnalysisStage.STATISTICS, watch)
    watch = Stopwatch()
    family_seed = family_seed_effects(evidence.families, alpha)
    family_table = mean_family_effects(family_seed)
    _stage_finished(AnalysisStage.FAMILY_EFFECTS, watch)
    watch = Stopwatch()
    dose_runs = evidence.families.filter(
        pl.col(Column.EXPERIMENT) == ExperimentName.PEER_DOSE_RESPONSE
    )
    dose = dose_curve(
        dose_recall(dose_runs, alpha),
        effective_peer_dose(
            evidence.exposure.filter(
                pl.col(Column.EXPERIMENT) == ExperimentName.PEER_DOSE_RESPONSE
            ),
            dose_runs.select(
                Column.EXPERIMENT, Column.SEED, Column.SALT, Column.CLIENT, Column.FAMILY
            ).unique(),
        ),
    )
    _stage_finished(AnalysisStage.DOSE_RESPONSE, watch)
    watch = Stopwatch()
    associations = _associations(evidence, family_table, config)
    _stage_finished(AnalysisStage.NOVELTY, watch)
    watch = Stopwatch()
    robustness = robustness_table(evidence.families, config)
    _stage_finished(AnalysisStage.ROBUSTNESS, watch)
    watch = Stopwatch()
    clusters = _cluster_intervals(paths, config, mode, evidence)
    _stage_finished(AnalysisStage.CLUSTER_BOOTSTRAP, watch)
    watch = Stopwatch()
    _write_post_confirmatory(
        paths, config, mode, evidence, effects, family_seed, family_table, robustness
    )
    _stage_finished(AnalysisStage.POST_CONFIRMATORY, watch)
    _write_analysis_tables(paths, config, mode, evidence, decomposition, family_table, dose)
    _write_inference_tables(
        paths, config, mode, associations, robustness, effects, decomposition, clusters
    )
    if mode is ExecutionMode.CONFIRMATORY:
        write_table(
            primary_calibration_sensitivity(paths, config, mode, evidence.index),
            paths.analysis_file(mode, Artifact.PRIMARY_CALIBRATION_SENSITIVITY),
        )


@logs.stage
def run_mode_report(paths: Paths, config: Config, mode: ExecutionMode) -> None:
    watch = Stopwatch()
    run_analysis(paths, config, mode)
    run_hyperparameter_selection(paths, config, mode)
    tables = build_tables(paths, config, mode)
    for name, table in tables.items():
        target = paths.report_table_file(mode, name)
        target.parent.mkdir(parents=True, exist_ok=True)
        table.write_csv(target)
    logs.info(LogEvent.TABLES_WRITTEN, {LogField.COUNT: len(tables)})
    directory = build_figures(paths, config, mode)
    logs.info(
        LogEvent.FIGURES_WRITTEN, {LogField.COUNT: len(ReportFigure), LogField.PATH: f"{directory}"}
    )
    logs.info(LogEvent.REPORT_WRITTEN, {LogField.MODE: mode, LogField.SECONDS: watch.seconds()})


@logs.stage
def run_hyperparameter_selection(
    paths: Paths, config: Config, mode: ExecutionMode
) -> SelectionTable | None:
    evidence = collect_evidence(paths, config, mode, fairness=True)
    if evidence.summary.height == 0:
        return None
    watch = Stopwatch()
    selection = select_hyperparameters(evidence.summary, config.experiments.operating.primary_alpha)
    for row in selection.filter(pl.col(Column.SELECTED)).iter_rows(named=True):
        logs.info(
            LogEvent.HYPERPARAMETER_SELECTED,
            {
                LogField.PARAMETER: row[Column.PARAMETER],
                LogField.VALUE: row[Column.TUNING_VALUE],
                LogField.CALIBRATION_AUROC: row[Column.CALIBRATION_AUROC],
                LogField.SECONDS: watch.seconds(),
            },
        )
    if selection.height == 0:
        logs.warning(LogEvent.FAIRNESS_UNAVAILABLE, {LogField.MODE: mode})
        return None
    for parameter in frozen_drift(selection, config.experiments.training):
        logs.warning(LogEvent.FREEZE_DRIFT, {LogField.PARAMETER: parameter})
    write_table(selection, paths.analysis_file(mode, Artifact.FAIRNESS_SELECTION))
    return selection


@logs.stage
def run_hidden_family(paths: Paths, config: Config, mode: ExecutionMode) -> PromotionDecision:
    evidence = collect_evidence(paths, config, mode, fairness=False)
    if evidence.summary.height == 0:
        raise CtkError(FailureReason.NO_COMPLETED_RUNS, ErrorMessage.NO_EVIDENCE.format(mode=mode))
    watch = Stopwatch()
    cells = hidden_cells(evidence.families, config.experiments.operating.primary_alpha)
    write_table(
        ctk_heterogeneity_components(cells, config),
        paths.analysis_file(mode, Artifact.HETEROGENEITY_COMPONENTS),
    )
    write_table(
        aggregate_metric_masking(evidence.summary, config),
        paths.analysis_file(mode, Artifact.AGGREGATE_MASKING),
    )
    write_table(
        negative_transfer_decomposition(cells, config),
        paths.analysis_file(mode, Artifact.NEGATIVE_TRANSFER),
    )
    logs.info(
        LogEvent.ANALYSIS_STAGE_FINISHED,
        {LogField.STAGE: AnalysisStage.HIDDEN_FAMILY, LogField.SECONDS: watch.seconds()},
    )
    return promote_hidden_family(paths, mode, evidence.index)


def _planned_families(paths: Paths, config: Config, mode: ExecutionMode) -> SupportCount:
    return len(
        {
            pair.family
            for experiment in config.experiments.large_family_experiments
            for seed in config.seeds_for(experiment, mode)
            for pair in planned_targets(
                paths, RunKey(mode=mode, experiment=experiment, seed=seed, salt=0)
            ).targets
        }
    )


def _fresh_seed_pairs(paths: Paths, config: Config, mode: ExecutionMode) -> SeedPairsTables:
    pairs: SeedPairsTables = {}
    for experiment in config.experiments.large_family_experiments:
        spec = config.experiments.experiments[experiment]
        for seed in config.seeds_for(experiment, mode):
            key = PartitionKey(seed=seed, salt=0, grouping=spec.grouping, profile=spec.eligibility)
            pairs[seed] = pl.read_parquet(
                paths.partition_file(key, Artifact.LARGE_CONTROLLED_PAIRS)
            )
    return pairs


@logs.stage
def run_large_family(paths: Paths, config: Config, mode: ExecutionMode) -> PromotionDecision:
    evidence = collect_evidence(
        paths, config, mode, fairness=False, only=config.experiments.large_family_experiments
    )
    if evidence.summary.height == 0:
        raise CtkError(FailureReason.NO_COMPLETED_RUNS, ErrorMessage.NO_EVIDENCE.format(mode=mode))
    watch = Stopwatch()
    seed_effects = large_seed_effects(evidence.families, config)
    table = large_family_effect_table(seed_effects, evidence.novelty, config)
    write_table(evidence.index, paths.analysis_file(mode, Artifact.RUN_INDEX))
    write_table(seed_effects, paths.analysis_file(mode, Artifact.LARGE_FAMILY_SEED_CTK))
    write_table(table, paths.analysis_file(mode, Artifact.LARGE_FAMILY_CTK))
    write_table(
        large_family_summary(table, _planned_families(paths, config, mode), config, seed_effects),
        paths.analysis_file(mode, Artifact.LARGE_FAMILY_SUMMARY),
    )
    selection = pl.read_parquet(paths.stage_file(Stage.FAMILIES, Artifact.LARGE_SELECTION))
    per_seed = stability_seed_table(_fresh_seed_pairs(paths, config, mode), selection)
    stability = eligibility_stability_table(per_seed, selection, seed_effects)
    write_table(per_seed, paths.analysis_file(mode, Artifact.LARGE_FAMILY_STABILITY_SEEDS))
    write_table(stability, paths.analysis_file(mode, Artifact.LARGE_FAMILY_STABILITY))
    write_table(
        eligibility_stability_summary(stability, table, config),
        paths.analysis_file(mode, Artifact.LARGE_FAMILY_STABILITY_SUMMARY),
    )
    logs.info(
        LogEvent.ANALYSIS_STAGE_FINISHED,
        {LogField.STAGE: AnalysisStage.LARGE_FAMILY, LogField.SECONDS: watch.seconds()},
    )
    return promote_large_family(paths, config, mode)


@logs.stage
def run_exact_dose(paths: Paths, config: Config, mode: ExecutionMode) -> PromotionDecision:
    experiments = dose_experiments(config, mode)
    evidence = collect_evidence(paths, config, mode, fairness=False, only=experiments)
    if evidence.summary.height == 0:
        raise CtkError(FailureReason.NO_COMPLETED_RUNS, ErrorMessage.NO_EVIDENCE.format(mode=mode))
    watch = Stopwatch()
    effects = dose_effects(evidence.families, config, experiments)
    outputs = (
        (Artifact.DOSE_RUN_INDEX, evidence.index),
        (Artifact.DOSE_SEED_EFFECTS, effects.seeds),
        (Artifact.DOSE_EFFECTS, records_to_frame(list(effects.rows))),
        (Artifact.DOSE_FAMILY_CURVES, dose_family_curves(evidence.families, experiments)),
        (
            Artifact.DOSE_CONSISTENCY,
            dose_consistency(evidence.exposure, evidence.families, experiments),
        ),
    )
    for artifact, table in outputs:
        write_table(table if table.height else pl.DataFrame(), paths.analysis_file(mode, artifact))
    logs.info(
        LogEvent.ANALYSIS_STAGE_FINISHED,
        {LogField.STAGE: AnalysisStage.EXACT_DOSE, LogField.SECONDS: watch.seconds()},
    )
    return promote_design_study(
        paths,
        config,
        mode,
        DesignPromotion(
            study=StudyName.EXACT_DOSE,
            experiments=experiments,
            index_artifact=Artifact.DOSE_RUN_INDEX,
            artifacts=tuple(artifact for artifact, _ in outputs[1:]),
            code_file=ResultsFile.DOSE_CODE,
        ),
    )


@logs.stage
def run_placebo_controls(paths: Paths, config: Config, mode: ExecutionMode) -> PromotionDecision:
    experiments = controls_experiments(config, mode)
    evidence = collect_evidence(paths, config, mode, fairness=False, only=experiments)
    if evidence.summary.height == 0:
        raise CtkError(FailureReason.NO_COMPLETED_RUNS, ErrorMessage.NO_EVIDENCE.format(mode=mode))
    watch = Stopwatch()
    matched = design_experiments(config, ExperimentDesign.MATCHED_REPLACEMENT, mode)
    matched_evidence = collect_evidence(paths, config, mode, fairness=False, only=matched)
    effects = controls_effects(evidence.families, config, experiments)
    matched_effects = matched_replacement_effects(matched_evidence.families, config, matched)
    write_table(matched_evidence.index, paths.analysis_file(mode, Artifact.CONTROLS_MATCHED_INDEX))
    write_table(matched_effects, paths.analysis_file(mode, Artifact.CONTROLS_MATCHED_SEEDS))
    expected = sum(key.experiment in matched for key in config.mode_keys(mode))
    complete = (
        expected > 0
        and matched_evidence.index.height == expected
        and matched_evidence.index.filter(pl.col(Column.STATUS) != RunStatus.COMPLETED).is_empty()
    )
    matched_summary = (
        matched_replacement_summary(matched_effects, config) if complete else pl.DataFrame()
    )
    write_table(matched_summary, paths.analysis_file(mode, Artifact.CONTROLS_MATCHED_EFFECTS))
    write_table(
        operating_calibration(paths, config, mode, matched_evidence.index),
        paths.analysis_file(mode, Artifact.CONTROLS_MATCHED_CALIBRATION),
    )
    outputs = (
        (Artifact.CONTROLS_RUN_INDEX, evidence.index),
        (Artifact.CONTROLS_SEED_EFFECTS, effects.seeds),
        (Artifact.CONTROLS_EFFECTS, records_to_frame(list(effects.rows))),
        (
            Artifact.CONTROLS_PLACEBO_PAIRS,
            placebo_table(collect_placebo_pairs(paths, evidence.index, mode)),
        ),
    )
    for artifact, table in outputs:
        write_table(table if table.height else pl.DataFrame(), paths.analysis_file(mode, artifact))
    logs.info(
        LogEvent.ANALYSIS_STAGE_FINISHED,
        {LogField.STAGE: AnalysisStage.PLACEBO_CONTROLS, LogField.SECONDS: watch.seconds()},
    )
    if not complete:
        return PromotionDecision(
            state=PromotionState.BLOCKED, blocks=(PromotionBlock.RUNS_INCOMPLETE,)
        )
    if matched_summary.is_empty():
        return PromotionDecision(
            state=PromotionState.BLOCKED, blocks=(PromotionBlock.NO_ELIGIBLE_CELLS,)
        )
    for key in config.mode_keys(mode):
        if key.experiment in matched:
            validated_manifest(paths, config, key)
    controls_decision = promote_design_study(
        paths,
        config,
        mode,
        DesignPromotion(
            study=StudyName.PLACEBO_CONTROLS,
            experiments=experiments,
            index_artifact=Artifact.CONTROLS_RUN_INDEX,
            artifacts=tuple(artifact for artifact, _ in outputs[1:]),
            code_file=ResultsFile.CONTROLS_CODE,
        ),
    )
    if controls_decision.state is PromotionState.BLOCKED:
        return controls_decision
    return promote_design_study(
        paths,
        config,
        mode,
        DesignPromotion(
            study=StudyName.MATCHED_REPLACEMENT,
            experiments=matched,
            index_artifact=Artifact.CONTROLS_MATCHED_INDEX,
            artifacts=(
                Artifact.CONTROLS_MATCHED_SEEDS,
                Artifact.CONTROLS_MATCHED_EFFECTS,
                Artifact.CONTROLS_MATCHED_CALIBRATION,
            ),
            code_file=ResultsFile.MATCHED_REPLACEMENT_CODE,
            evidence_class=EvidenceClass.POST_HOC_DIAGNOSTIC,
        ),
    )


def _temporal_outputs(
    paths: Paths,
    config: Config,
    mode: ExecutionMode,
    keys: RunPlan,
    evidence: RunEvidence,
    decomposition: DecompositionTable,
) -> ArtifactOutputs:
    tradeoff = decompose(
        evidence.summary, [Metric.KNOWN_FAMILY_RECALL, Metric.REALISED_FPR]
    ).filter(pl.col(Column.ESTIMAND) == Estimand.TOTAL_GAIN)
    family_seed = family_seed_effects(evidence.families, config.experiments.operating.primary_alpha)
    calibration = operating_calibration(paths, config, mode, evidence.index)
    return (
        (Artifact.RUN_INDEX, evidence.index),
        (Artifact.ARM_METRICS, evidence.summary),
        (Artifact.TEMPORAL_CLIENT_METRICS, evidence.clients),
        (Artifact.TEMPORAL_FAMILY_METRICS, evidence.families),
        (
            Artifact.TEMPORAL_FAMILIES,
            pl.read_parquet(paths.run_file(keys[0], Artifact.TEMPORAL_FAMILIES)),
        ),
        (
            Artifact.TEMPORAL_FEATURES,
            pl.read_parquet(paths.run_file(keys[0], Artifact.TEMPORAL_FEATURES)),
        ),
        (Artifact.COLLABORATION_DECOMPOSITION, decomposition),
        (Artifact.PAIRED_EFFECTS, paired_effect_table(decomposition, config)),
        (
            Artifact.INFERENCE_SENSITIVITY,
            inference_sensitivity_table(
                decomposition.filter(pl.col(Column.VALUE).is_not_null()), config
            ),
        ),
        (Artifact.FAMILY_RESCUE, mean_family_effects(family_seed)),
        (
            Artifact.ANCHORED_WORST_CLIENT,
            anchored_worst_client(evidence.clients, config, ExperimentName.TEMPORAL_PERMISSIONS),
        ),
        (
            Artifact.ANCHORED_CLIENT_SELECTION,
            anchored_client_selection(
                evidence.clients, config, ExperimentName.TEMPORAL_PERMISSIONS
            ),
        ),
        (Artifact.TEMPORAL_TRADEOFF_SEEDS, tradeoff),
        (Artifact.TEMPORAL_TRADEOFF, paired_effect_table(tradeoff, config, include_shares=False)),
        (Artifact.OPERATING_CALIBRATION, calibration),
        (Artifact.OPERATING_CLIENT_SUMMARY, client_fpr_summary(calibration)),
        (Artifact.TRAINING_CONVERGENCE, training_convergence(paths, mode, evidence.index)),
    )


@logs.stage
def run_temporal_report(paths: Paths, config: Config) -> PromotionDecision:
    mode = ExecutionMode.TEMPORAL
    experiments = tuple(
        name
        for name in design_experiments(config, ExperimentDesign.TEMPORAL_PERMISSIONS, mode)
        if config.experiments.experiments[name].temporal_features is TemporalFeatureSet.PERMISSIONS
    )
    keys = tuple(key for key in config.mode_keys(mode) if key.experiment in experiments)
    if not keys or any(
        state.status is not RunStatus.COMPLETED or not state.intact
        for state in (run_state(paths, key) for key in keys)
    ):
        return PromotionDecision(
            state=PromotionState.BLOCKED, blocks=(PromotionBlock.RUNS_INCOMPLETE,)
        )
    manifests = tuple(validated_manifest(paths, config, key) for key in keys)
    temporal = tuple(manifest.temporal for manifest in manifests)
    if any(record is None for record in temporal):
        return PromotionDecision(
            state=PromotionState.BLOCKED, blocks=(PromotionBlock.PROVENANCE_STALE,)
        )
    family_digests = {record.family_audit for record in temporal if record is not None}
    feature_digests = {record.feature_audit for record in temporal if record is not None}
    if len(family_digests) != 1 or len(feature_digests) != 1:
        return PromotionDecision(
            state=PromotionState.BLOCKED, blocks=(PromotionBlock.PROVENANCE_STALE,)
        )
    evidence = collect_evidence(paths, config, mode, fairness=False, only=experiments)
    if evidence.index.height != len(keys) or evidence.summary.is_empty():
        return PromotionDecision(
            state=PromotionState.BLOCKED, blocks=(PromotionBlock.RUNS_INCOMPLETE,)
        )
    decomposition = decompose(evidence.summary)
    primary = decomposition.filter(
        (pl.col(Column.ALPHA) == config.experiments.operating.primary_alpha)
        & (pl.col(Column.ESTIMAND) == Estimand.CTK_GAIN)
        & (pl.col(Column.LEARNER) == Learner.FEDAVG)
        & pl.col(Column.VALUE).is_not_null()
    )
    if primary.is_empty():
        return PromotionDecision(
            state=PromotionState.BLOCKED, blocks=(PromotionBlock.NO_ELIGIBLE_CELLS,)
        )
    outputs = _temporal_outputs(paths, config, mode, keys, evidence, decomposition)
    for artifact, table in outputs:
        tagged = (
            table.with_columns(
                pl.lit(EvidenceClass.POST_HOC_DIAGNOSTIC).alias(Column.EVIDENCE_CLASS)
            )
            if table.height
            else table
        )
        write_table(tagged, paths.analysis_file(mode, artifact))
    return promote_design_study(
        paths,
        config,
        mode,
        DesignPromotion(
            study=StudyName.TEMPORAL,
            experiments=experiments,
            index_artifact=Artifact.RUN_INDEX,
            artifacts=tuple(artifact for artifact, _ in outputs[1:]),
            code_file=ResultsFile.TEMPORAL_CODE,
            evidence_class=EvidenceClass.POST_HOC_DIAGNOSTIC,
        ),
    )


@logs.stage
def run_representation_study(
    paths: Paths, config: Config, mode: ExecutionMode
) -> PromotionDecision:
    experiments = representation_experiments(config, mode)
    evidence = collect_evidence(paths, config, mode, fairness=False, only=experiments)
    if evidence.summary.height == 0:
        raise CtkError(FailureReason.NO_COMPLETED_RUNS, ErrorMessage.NO_EVIDENCE.format(mode=mode))
    watch = Stopwatch()
    reference = experiments[0]
    planned: PlannedTargetsBySeed = {
        seed: planned_targets(
            paths, RunKey(mode=mode, experiment=reference, seed=seed, salt=0)
        ).targets
        for seed in config.seeds_for(reference, mode)
    }
    tables = representation_tables(evidence.families, config, experiments)
    outputs = (
        (Artifact.REPRESENTATION_RUN_INDEX, evidence.index),
        (Artifact.REPRESENTATION_SEED_EFFECTS, tables.seeds),
        (Artifact.REPRESENTATION_EFFECTS, records_to_frame(list(tables.effects))),
        (Artifact.REPRESENTATION_LEVELS, records_to_frame(list(tables.levels))),
        (
            Artifact.REPRESENTATION_ELIGIBILITY,
            eligibility_table(planned, read_family_set(paths, FamilySetName.PRIMARY)),
        ),
    )
    for artifact, table in outputs:
        write_table(table if table.height else pl.DataFrame(), paths.analysis_file(mode, artifact))
    logs.info(
        LogEvent.ANALYSIS_STAGE_FINISHED,
        {LogField.STAGE: AnalysisStage.REPRESENTATION, LogField.SECONDS: watch.seconds()},
    )
    return promote_design_study(
        paths,
        config,
        mode,
        DesignPromotion(
            study=StudyName.REPRESENTATION,
            experiments=experiments,
            index_artifact=Artifact.REPRESENTATION_RUN_INDEX,
            artifacts=tuple(artifact for artifact, _ in outputs[1:]),
            code_file=ResultsFile.REPRESENTATION_CODE,
        ),
    )


def _study(
    paths: Paths, config: Config, experiment: ExperimentName, key: PartitionKey
) -> StudyTable:
    spec = config.experiments.experiments[experiment]
    return study_table(
        pl.read_parquet(paths.representation_file(Artifact.OVERLAP)),
        pl.read_parquet(paths.representation_file(Artifact.COMPONENTS)),
        pl.read_parquet(paths.representation_partition_file(key, Artifact.ASSIGNMENTS)),
        key,
        config.data,
        spec.family_labels,
        config.experiments.permutation_seed_offset,
    )


def _representation(
    paths: Paths, config: Config, mode: ExecutionMode, experiments: tuple[ExperimentName, ...]
) -> RepresentationDiagnostics:
    studies: StudyCache = {}
    targets: DiagnosticRows = []
    health: DiagnosticRows = []
    valid_seeds: RepresentationSeedMap = {}
    for experiment in experiments:
        spec = config.experiments.experiments[experiment]
        representation = spec.representation
        if representation is None:
            continue
        valid_seeds[representation] = set()
        for seed in config.seeds_for(experiment, mode):
            key = RunKey(mode=mode, experiment=experiment, seed=seed, salt=0)
            validation = read_record(paths.run_file(key, Artifact.VALIDATION), ValidationDocument)
            if not any(
                item.check is ValidationCheck.OPERATING_POINT_REALISED and not item.passed
                for item in validation.validations
            ):
                valid_seeds[representation].add(seed)
            partition = PartitionKey(
                seed=seed, salt=0, grouping=spec.grouping, profile=spec.eligibility
            )
            if partition not in studies:
                studies[partition] = _study(paths, config, experiment, partition)
            manifest = read_record(paths.run_file(key, Artifact.MANIFEST), RunManifest)
            run = ScoredRun(
                representation=representation,
                seed=seed,
                targets=manifest.targets,
                study=studies[partition],
                thresholds=pl.read_parquet(paths.run_file(key, Artifact.THRESHOLDS)),
                families=pl.read_parquet(paths.run_metric_file(key, Artifact.FAMILY_METRICS)),
                operating=pl.read_parquet(paths.run_metric_file(key, Artifact.OPERATING_POINTS)),
                scores={
                    arm.label(): pl.read_parquet(paths.run_scores_file(key, arm))
                    for arm in manifest.arms
                },
            )
            targets += scored_targets(run, config)
            health += score_health(run)
    evidence = EvidenceClass.POST_HOC_DIAGNOSTIC
    table = labelled(targets, evidence)
    return RepresentationDiagnostics(
        targets=table,
        health=labelled(health, evidence),
        effects=equal_fpr_effects(table, config),
        sensitivity=equal_fpr_sensitivity(table, valid_seeds, config),
    )


@logs.stage
def design_diagnostic_experiments(config: Config) -> tuple[ExperimentName, ...]:
    return tuple(
        dict.fromkeys(
            (
                *config.experiments.large_family_experiments,
                *dose_experiments(config, ExecutionMode.DESIGN_STUDIES),
                *controls_experiments(config, ExecutionMode.DESIGN_STUDIES),
                *representation_experiments(config, ExecutionMode.DESIGN_STUDIES),
            )
        )
    )


@logs.stage
def fpr_exceptions(paths: Paths, config: Config, index: RunIndexTable) -> DiagnosticTable:
    alpha = config.experiments.operating.primary_alpha
    rows: DiagnosticRows = []
    diagnosed = design_diagnostic_experiments(config)
    completed = index.filter(
        pl.col(Column.EXPERIMENT).is_in(diagnosed) & (pl.col(Column.STATUS) == RunStatus.COMPLETED)
    )
    for record in completed.iter_rows(named=True):
        key = RunKey(
            mode=ExecutionMode.DESIGN_STUDIES,
            experiment=record[Column.EXPERIMENT],
            seed=record[Column.SEED],
            salt=record[Column.SALT],
        )
        validation = read_record(paths.run_file(key, Artifact.VALIDATION), ValidationDocument)
        failures = [
            item
            for item in validation.validations
            if item.check is ValidationCheck.OPERATING_POINT_REALISED and not item.passed
        ]
        if not failures:
            continue
        operating = pl.read_parquet(paths.run_metric_file(key, Artifact.SUMMARY)).filter(
            (pl.col(Column.METRIC) == Metric.REALISED_FPR)
            & (pl.col(Column.ALPHA) == alpha)
            & (pl.col(Column.OPERATING_STATUS) == OperatingPointStatus.VALID)
        )
        if operating.height == 0:
            continue
        macro = (
            operating.with_columns(
                (pl.col(Column.VALUE) - alpha).abs().alias(DiagnosticColumn.MACRO_DEVIATION)
            )
            .sort(DiagnosticColumn.MACRO_DEVIATION, descending=True)
            .row(0, named=True)
        )
        clients = (
            pl.read_parquet(paths.run_metric_file(key, Artifact.CLIENT_METRICS))
            .filter(
                (pl.col(Column.ALPHA) == alpha)
                & (pl.col(Column.POPULATION) == EvaluationPopulation.BENIGN)
                & (pl.col(Column.TRIALS) > 0)
            )
            .with_columns(
                (pl.col(Column.HITS) / pl.col(Column.TRIALS)).alias(DiagnosticColumn.CLIENT_FPR)
            )
            .sort(DiagnosticColumn.CLIENT_FPR, descending=True)
            .partition_by(Column.CLIENT, maintain_order=True)
        )
        for client_table in clients:
            client = client_table.row(0, named=True)
            rows.append(
                {
                    Column.EXPERIMENT: key.experiment,
                    Column.SEED: key.seed,
                    Column.ALPHA: alpha,
                    DiagnosticColumn.VALIDATION_DETAIL: failures[0].detail,
                    DiagnosticColumn.MAX_LEARNER: macro[Column.LEARNER],
                    DiagnosticColumn.MAX_CONDITION: macro[Column.CONDITION],
                    DiagnosticColumn.MACRO_FPR: macro[Column.VALUE],
                    DiagnosticColumn.MACRO_DEVIATION: macro[DiagnosticColumn.MACRO_DEVIATION],
                    Column.CLIENT: client[Column.CLIENT],
                    DiagnosticColumn.CLIENT_LEARNER: client[Column.LEARNER],
                    DiagnosticColumn.CLIENT_CONDITION: client[Column.CONDITION],
                    DiagnosticColumn.CLIENT_FPR: client[DiagnosticColumn.CLIENT_FPR],
                    Column.HITS: client[Column.HITS],
                    Column.TRIALS: client[Column.TRIALS],
                }
            )
    return labelled(rows, EvidenceClass.POST_HOC_DIAGNOSTIC)


def _targets(paths: Paths, index: RunIndexTable) -> TargetsTable:
    rows: DiagnosticRows = []
    for row in index.filter(pl.col(Column.STATUS) == RunStatus.COMPLETED).iter_rows(named=True):
        key = RunKey(
            mode=ExecutionMode.CONFIRMATORY,
            experiment=row[Column.EXPERIMENT],
            seed=row[Column.SEED],
            salt=row[Column.SALT],
        )
        manifest = read_record(paths.run_file(key, Artifact.MANIFEST), RunManifest)
        for target in manifest.targets:
            pair: DiagnosticRow = {
                Column.EXPERIMENT: key.experiment,
                Column.SEED: key.seed,
                Column.CLIENT: target.client,
                Column.FAMILY: target.family,
            }
            rows.append(pair)
    return pl.DataFrame(rows)


def _diagnostic_outputs(
    paths: Paths,
    config: Config,
    mode: ExecutionMode,
    evidence: RunEvidence,
    influence: InfluenceTables,
    doses: DoseDiagnostics,
    control: ControlDiagnostics,
    reps: RepresentationDiagnostics,
    synthesis: SynthesisDiagnostics,
) -> DiagnosticOutputs:
    diagnostic, confirmatory_class = (
        EvidenceClass.POST_HOC_DIAGNOSTIC,
        EvidenceClass.POST_CONFIRMATORY,
    )
    calibration = operating_calibration(paths, config, mode, evidence.index)
    return (
        (Artifact.DIAGNOSTIC_REPRESENTATION_TARGETS, reps.targets, diagnostic),
        (Artifact.DIAGNOSTIC_REPRESENTATION_HEALTH, reps.health, diagnostic),
        (Artifact.DIAGNOSTIC_REPRESENTATION_EFFECTS, reps.effects, diagnostic),
        (Artifact.DIAGNOSTIC_REPRESENTATION_SENSITIVITY, reps.sensitivity, diagnostic),
        (
            Artifact.DIAGNOSTIC_FPR_EXCEPTIONS,
            fpr_exceptions(paths, config, evidence.index),
            diagnostic,
        ),
        (Artifact.DIAGNOSTIC_FPR_CALIBRATION, calibration, diagnostic),
        (Artifact.DIAGNOSTIC_FPR_CLIENTS, client_fpr_summary(calibration), diagnostic),
        (
            Artifact.DIAGNOSTIC_TRAINING_CONVERGENCE,
            training_convergence(paths, mode, evidence.index),
            diagnostic,
        ),
        (Artifact.DIAGNOSTIC_LARGE_FAMILY_INFLUENCE, influence.families, diagnostic),
        (Artifact.DIAGNOSTIC_LARGE_FAMILY_STABILITY, influence.summary, diagnostic),
        (Artifact.DIAGNOSTIC_DOSE_CURVE, doses.curve, diagnostic),
        (Artifact.DIAGNOSTIC_DOSE_INCREMENTS, doses.increments, diagnostic),
        (Artifact.DIAGNOSTIC_DOSE_FAMILY_CURVES, doses.family_curves, diagnostic),
        (Artifact.DIAGNOSTIC_DOSE_FAMILY_SUMMARY, doses.family_summary, diagnostic),
        (Artifact.DIAGNOSTIC_DOSE_ASSOCIATIONS, doses.associations, diagnostic),
        (Artifact.DIAGNOSTIC_DOSE_CLIENT_CURVES, doses.client_curves, diagnostic),
        (Artifact.DIAGNOSTIC_DOSE_MODEL_FITS, doses.model_fits, diagnostic),
        (Artifact.DIAGNOSTIC_DOSE_HETEROGENEITY, doses.heterogeneity, diagnostic),
        (Artifact.DIAGNOSTIC_CONTROLS_STRATA, control.strata, diagnostic),
        (Artifact.DIAGNOSTIC_CONTROLS_CLIENTS, control.clients, diagnostic),
        (Artifact.DIAGNOSTIC_CONTROLS_REALLOCATION, control.reallocation, diagnostic),
        (Artifact.DIAGNOSTIC_CONTROLS_SLOPES, control.slopes, diagnostic),
        (Artifact.DIAGNOSTIC_CONTROLS_ASSOCIATIONS, control.associations, diagnostic),
        (Artifact.DIAGNOSTIC_CONTROLS_PLACEBO_PAIRS, control.placebo_pairs, diagnostic),
        (Artifact.DIAGNOSTIC_CONTROLS_FAMILIES, control.families, diagnostic),
        (Artifact.DIAGNOSTIC_CONTROLS_SUPPORT_LEVELS, control.support_levels, diagnostic),
        (Artifact.DIAGNOSTIC_CONTROLS_SUPPORT, control.support, diagnostic),
        (Artifact.DIAGNOSTIC_SYNTHESIS_CELLS, synthesis.cells, confirmatory_class),
        (Artifact.DIAGNOSTIC_SYNTHESIS_TAXONOMY, synthesis.taxonomy, confirmatory_class),
        (Artifact.DIAGNOSTIC_SYNTHESIS_FAMILY_CTK, synthesis.family_ctk, confirmatory_class),
        (Artifact.DIAGNOSTIC_SYNTHESIS_LARGE_CTK, synthesis.large_family_ctk, diagnostic),
        (Artifact.DIAGNOSTIC_SYNTHESIS_LARGE_TAXONOMY, synthesis.large_taxonomy, diagnostic),
        (Artifact.DIAGNOSTIC_SYNTHESIS_RANK, synthesis.rank_concordance, diagnostic),
        (
            Artifact.DIAGNOSTIC_SYNTHESIS_LARGE_ASSOCIATIONS,
            synthesis.large_associations,
            diagnostic,
        ),
    )


@logs.stage
def run_diagnostics(paths: Paths, config: Config, mode: ExecutionMode) -> PromotionDecision:
    dose = dose_experiments(config, mode)
    controls = controls_experiments(config, mode)
    representation = representation_experiments(config, mode)
    experiments = (*config.experiments.large_family_experiments, *dose, *controls, *representation)
    evidence = collect_evidence(paths, config, mode, fairness=False, only=experiments)
    if evidence.summary.height == 0 or not (dose and controls and representation):
        raise CtkError(FailureReason.NO_COMPLETED_RUNS, ErrorMessage.NO_EVIDENCE.format(mode=mode))
    watch = Stopwatch()
    confirmatory = collect_evidence(
        paths, config, ExecutionMode.CONFIRMATORY, fairness=False, only=synthesis_experiments()
    )

    def filter_experiments(
        frame: DiagnosticTable, names: tuple[ExperimentName, ...]
    ) -> DiagnosticTable:
        return frame.filter(pl.col(Column.EXPERIMENT).is_in(list(names)))

    large = (
        pl.read_parquet(paths.analysis_file(mode, Artifact.LARGE_FAMILY_CTK)),
        pl.read_parquet(paths.analysis_file(mode, Artifact.LARGE_FAMILY_SEED_CTK)),
    )
    influence = influence_tables(
        large[0],
        large[1],
        pl.read_parquet(paths.analysis_file(mode, Artifact.LARGE_FAMILY_STABILITY)),
        config,
    )
    doses = dose_diagnostics(
        filter_experiments(evidence.families, dose),
        filter_experiments(evidence.novelty, dose),
        pl.read_csv(paths.report_table_file(ExecutionMode.CONFIRMATORY, ReportTable.FAMILY_LEVEL)),
        config,
        dose,
    )
    index = filter_experiments(evidence.index, controls)
    control = control_diagnostics(
        control_cells(
            filter_experiments(evidence.families, controls),
            filter_experiments(evidence.exposure, controls),
            filter_experiments(evidence.novelty, controls),
            collect_placebo_pairs(paths, index, mode),
            config,
            controls,
        ),
        config,
        controls,
    )
    reps = _representation(paths, config, mode, representation)
    synthesis = synthesis_diagnostics(
        synthesis_cells(
            confirmatory.families,
            confirmatory.exposure,
            confirmatory.novelty,
            _targets(paths, confirmatory.index),
            config,
        ),
        large[1],
        large[0],
        pl.read_parquet(paths.stage_file(Stage.FAMILIES, Artifact.LARGE_SELECTION)),
        config,
    )
    outputs = _diagnostic_outputs(
        paths, config, mode, evidence, influence, doses, control, reps, synthesis
    )
    write_table(evidence.index, paths.analysis_file(mode, Artifact.DIAGNOSTICS_RUN_INDEX))
    for artifact, table, _ in outputs:
        write_table(table, paths.analysis_file(mode, artifact))
    logs.info(
        LogEvent.ANALYSIS_STAGE_FINISHED,
        {LogField.STAGE: AnalysisStage.DIAGNOSTICS, LogField.SECONDS: watch.seconds()},
    )
    return promote_diagnostics(
        paths,
        config,
        mode,
        DesignPromotion(
            study=StudyName.DIAGNOSTICS,
            experiments=experiments,
            index_artifact=Artifact.DIAGNOSTICS_RUN_INDEX,
            outputs=tuple(
                PromotedOutput(artifact=artifact, evidence_class=evidence_class)
                for artifact, _, evidence_class in outputs
            ),
            code_file=ResultsFile.DIAGNOSTICS_CODE,
        ),
    )


def _published(stage: ReportStage, decision: PromotionDecision) -> None:
    report = logs.warning if decision.blocks else logs.info
    report(
        LogEvent.PROMOTION_DECIDED,
        {
            LogField.STAGE: stage,
            LogField.STATUS: decision.state,
            LogField.BLOCKS: len(decision.blocks),
            LogField.REASON: Separator.COMMA.join(decision.blocks),
        },
    )
    if decision.state is PromotionState.BLOCKED:
        raise CtkError(
            FailureReason.EVIDENCE_BLOCKED,
            ErrorMessage.EVIDENCE_BLOCKED.format(
                study=stage, blocks=Separator.COMMA.join(decision.blocks)
            ),
        )


def stage_requirements(stage: ReportStage) -> ReportStages:
    required: list[ReportStage]
    match stage:
        case ReportStage.HIDDEN_FAMILY:
            required = [ReportStage.CONFIRMATORY]
        case ReportStage.DIAGNOSTICS:
            required = [
                ReportStage.CONFIRMATORY,
                ReportStage.LARGE_FAMILY,
                ReportStage.EXACT_DOSE,
                ReportStage.CONTROLS,
                ReportStage.REPRESENTATION,
            ]
        case ReportStage.EVIDENCE_FIGURES:
            required = [
                ReportStage.CONFIRMATORY,
                ReportStage.LARGE_FAMILY,
                ReportStage.EXACT_DOSE,
                ReportStage.CONTROLS,
                ReportStage.REPRESENTATION,
                ReportStage.DIAGNOSTICS,
            ]
        case ReportStage.VALIDATION:
            required = [other for other in ReportStage if other is not ReportStage.VALIDATION]
        case _:
            required = []
    return tuple(required)


def run_stage(paths: Paths, config: Config, stage: ReportStage) -> None:
    match stage:
        case ReportStage.DEVELOPMENT:
            run_mode_report(paths, config, ExecutionMode.DEVELOPMENT)
        case ReportStage.CONFIRMATORY:
            run_mode_report(paths, config, ExecutionMode.CONFIRMATORY)
            _published(stage, promote(paths, config, ExecutionMode.CONFIRMATORY))
        case ReportStage.HIDDEN_FAMILY:
            _published(stage, run_hidden_family(paths, config, ExecutionMode.CONFIRMATORY))
        case ReportStage.PERMUTATION_CONTROL:
            run_mode_report(paths, config, ExecutionMode.PERMUTATION_CONTROL)
            _published(stage, promote(paths, config, ExecutionMode.PERMUTATION_CONTROL))
        case ReportStage.LARGE_FAMILY:
            _published(stage, run_large_family(paths, config, ExecutionMode.DESIGN_STUDIES))
        case ReportStage.EXACT_DOSE:
            _published(stage, run_exact_dose(paths, config, ExecutionMode.DESIGN_STUDIES))
        case ReportStage.CONTROLS:
            _published(stage, run_placebo_controls(paths, config, ExecutionMode.DESIGN_STUDIES))
        case ReportStage.REPRESENTATION:
            _published(stage, run_representation_study(paths, config, ExecutionMode.DESIGN_STUDIES))
        case ReportStage.TEMPORAL:
            _published(stage, run_temporal_report(paths, config))
        case ReportStage.DIAGNOSTICS:
            _published(stage, run_diagnostics(paths, config, ExecutionMode.DESIGN_STUDIES))
        case ReportStage.EVIDENCE_STATISTICS:
            _published(stage, publish_evidence_statistics(paths, config))
        case ReportStage.EVIDENCE_FIGURES:
            build_evidence_figures(paths, config)
            _published(stage, promote_evidence_figures(paths))
        case ReportStage.VALIDATION:
            _validated(validate_results(paths))


def _validated(records: ValidationRecords) -> None:
    for record in records:
        report = logs.info if record.passed else logs.warning
        report(
            LogEvent.VALIDATION_PASSED if record.passed else LogEvent.VALIDATION_FAILED,
            {LogField.CHECK: record.check, LogField.DETAIL: record.detail},
        )
    failed = [record.check for record in records if not record.passed]
    if failed:
        raise CtkError(
            FailureReason.EVIDENCE_BLOCKED,
            ErrorMessage.RESULTS_INVALID.format(failed=Separator.COMMA.join(failed)),
        )


def run_report(paths: Paths, config: Config) -> ReportStages:
    with paths.workspace_lock():
        return _run_report_locked(paths, config)


def _run_report_locked(paths: Paths, config: Config) -> ReportStages:
    require_final_state(paths, config)
    finished: list[ReportStage] = []
    for stage in ReportStage:
        unmet = [required for required in stage_requirements(stage) if required not in finished]
        if unmet:
            raise CtkError(
                FailureReason.EVIDENCE_BLOCKED,
                ErrorMessage.STAGE_REQUIRES.format(
                    stage=stage, required=Separator.COMMA.join(unmet)
                ),
            )
        watch = Stopwatch()
        run_stage(paths, config, stage)
        finished.append(stage)
        logs.info(
            LogEvent.REPORT_STAGE_FINISHED,
            {LogField.STAGE: stage, LogField.SECONDS: watch.seconds()},
        )
    return tuple(finished)
