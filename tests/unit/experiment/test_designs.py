import numpy as np
import polars as pl
import pytest

from ctk_android.config import load_config
from ctk_android.enums import (
    Aggregation,
    ClientId,
    Column,
    Device,
    ExecutionMode,
    ExperimentName,
    ExposureCondition,
    ExposureMode,
    Learner,
    LogField,
    ModelFamily,
    TemporalClientId,
    TunedParameter,
    ValidationCheck,
)
from ctk_android.experiment import design, evaluation, training
from ctk_android.experiment.design import DesignInputs, run_fields, train_design_arms
from ctk_android.paths import Paths
from ctk_android.types import (
    AggregationRule,
    ArmKey,
    ProximalStrength,
    RandomSeed,
    RunKey,
    Scorer,
    SeedComponent,
    StudyData,
    TargetPair,
    TrainingByArm,
    TrainingRows,
    ValidationRecord,
)
from tests.architecture.source_index import REPO_ROOT
from tests.unit.experiment.test_substitution import BUDGET, STUDY, TARGETS

FULL = load_config(Paths(REPO_ROOT))
SMALL = FULL.experiments.model_copy(
    update={"exact_dose_levels": (0, 10, 25), "placebo_min_malware_rows": 10}
)
CONFIG = FULL.model_copy(update={"experiments": SMALL})
MASKS = design.family_masks(STUDY, ("alpha", "beta"))
ATTRIBUTES = evaluation.row_attributes(STUDY, MASKS)
POOLS = evaluation.build_pools(ATTRIBUTES, TARGETS)
SEED = RandomSeed(310)


def _inputs(name: ExperimentName) -> DesignInputs:
    key = RunKey(mode=ExecutionMode.DESIGN_STUDIES, experiment=name, seed=SEED, salt=0)
    return DesignInputs(
        spec=CONFIG.experiments.experiments[name],
        config=CONFIG,
        key=key,
        context=training.TrainingContext(
            features=STUDY.features,
            labels=ATTRIBUTES.labels,
            config=CONFIG.experiments.smoke_training,
            family=ModelFamily.MLP,
            device=Device.CPU,
            seed=training.derive_seed(SEED, SeedComponent(0)),
            transform_rule=None,
        ),
        study=STUDY,
        masks=MASKS,
        pools=POOLS,
        orders=design.training_orders(STUDY, SEED, 0),
        targets=TARGETS,
        budget=BUDGET,
    )


def _failed(checks: tuple[ValidationRecord, ...]) -> list[ValidationRecord]:
    return [check for check in checks if not check.passed]


def test_run_fields_identify_the_run() -> None:
    fields = run_fields(_inputs(ExperimentName.EXACT_EFFECTIVE_DOSE_PRIMARY).key)
    assert fields[LogField.SEED] == SEED


def test_exact_dose_design_trains_every_level_for_both_learners_with_identical_volume() -> None:
    designed = train_design_arms(_inputs(ExperimentName.EXACT_EFFECTIVE_DOSE_PRIMARY))
    levels = CONFIG.experiments.exact_dose_levels
    assert len(designed.arms) == 2 * (2 + len(levels))
    assert designed.placebo is None
    assert not _failed(designed.checks)
    kinds = {check.check for check in designed.checks}
    assert kinds >= {
        ValidationCheck.EXACT_DOSE_REALISED,
        ValidationCheck.EXACT_DOSE_TARGET_ZERO,
        ValidationCheck.DOSE_ZERO_IS_ABSENT,
    }
    volumes = {
        tuple(sorted((client.value, rows.size) for client, rows in per_client.items()))
        for per_client in designed.trainings.values()
    }
    assert len(volumes) == 1
    doses = {arm.dose for arm in designed.arms if arm.condition is ExposureCondition.EXACT_DOSE}
    assert doses == set(levels)


def test_placebo_design_trains_the_mean_and_both_robust_aggregations() -> None:
    designed = train_design_arms(_inputs(ExperimentName.PLACEBO_ROBUST_PRIMARY))
    assert not _failed(designed.checks)
    assert len(designed.arms) == 3 + 2 * len(Aggregation)
    assert {arm.learner for arm in designed.arms} == {Learner.FEDAVG}
    tuned = {arm.tuning.level for arm in designed.arms if arm.tuning is not None}
    assert tuned == {float(rule) for rule in Aggregation}
    assert all(
        arm.tuning.parameter is TunedParameter.AGGREGATION
        for arm in designed.arms
        if arm.tuning is not None
    )
    placebo = designed.placebo
    assert isinstance(placebo, pl.DataFrame)
    assert placebo.height == len(TARGETS)
    hidden = {pair.family for pair in TARGETS}
    assert not hidden & set(placebo["placebo_family"].to_list())
    assert set(placebo[Column.CLIENT]) == {ClientId.ANZHI.value, ClientId.APPCHINA.value}


def test_matched_replacement_design_trains_both_comparable_arms() -> None:
    inputs = _inputs(ExperimentName.MATCHED_REPLACEMENT_PRIMARY)
    designed = train_design_arms(inputs)
    assert len(designed.arms) == 2
    assert {arm.condition for arm in designed.arms} == {
        ExposureCondition.PEER_PRESENT,
        ExposureCondition.FAMILY_ABSENT_EVERYWHERE,
    }
    assert all(arm.learner is Learner.FEDAVG for arm in designed.arms)
    assert not _failed(designed.checks)
    checks = design.validate_exposure(
        STUDY,
        designed.trainings,
        MASKS,
        TARGETS,
        inputs.spec.exposure_mode,
        10,
        inputs.orders,
    )
    assert not _failed(tuple(checks))
    diagnostics = design.replacement_diagnostics(STUDY, designed.trainings)
    peer = next(
        rows
        for arm, rows in designed.trainings.items()
        if arm.condition is ExposureCondition.PEER_PRESENT
    )
    replaced = sum((MASKS["alpha"][rows] | MASKS["beta"][rows]).sum() for rows in peer.values())
    assert diagnostics[Column.ROWS].sum() == replaced
    assert not set(diagnostics[Column.REPLACEMENT_FAMILY]) & {"alpha", "beta"}
    absent = next(
        rows
        for arm, rows in designed.trainings.items()
        if arm.condition is ExposureCondition.FAMILY_ABSENT_EVERYWHERE
    )
    for client in ClientId:
        rows = diagnostics.filter(pl.col(Column.CLIENT) == client)
        if rows.height:
            expected = np.abs(
                STUDY.features[peer[client]].mean(axis=0)
                - STUDY.features[absent[client]].mean(axis=0)
            ).mean()
            assert rows[Column.FEATURE_IMBALANCE].to_list() == pytest.approx(
                [expected] * rows.height
            )


def test_focal_design_removes_one_family_at_a_time_and_keeps_other_rows() -> None:
    inputs = _inputs(ExperimentName.FOCAL_FAMILY_ABSENCE)
    designed = train_design_arms(inputs)
    spec = inputs.spec
    assert len(designed.arms) == len(spec.learners) * (len(spec.conditions) + len(TARGETS))
    assert not _failed(designed.checks)
    peer = next(
        rows
        for arm, rows in designed.trainings.items()
        if arm.condition is ExposureCondition.PEER_PRESENT
    )
    focal = {
        int(arm.tuning.level): rows
        for arm, rows in designed.trainings.items()
        if arm.condition is ExposureCondition.FOCAL_FAMILY_ABSENT and arm.tuning is not None
    }
    assert set(focal) == set(range(len(TARGETS)))
    for index, target in enumerate(TARGETS):
        other = TARGETS[1 - index]
        rows = focal[index]
        assert not any(MASKS[target.family][chosen].any() for chosen in rows.values())
        assert any(MASKS[other.family][chosen].any() for chosen in rows.values())
        assert all(chosen.size == BUDGET for chosen in rows.values())
        assert np.array_equal(rows[target.client], peer[target.client])
    checks = design.validate_exposure(
        STUDY, designed.trainings, MASKS, TARGETS, spec.exposure_mode, 10, inputs.orders
    )
    assert not _failed(tuple(checks))


def test_designed_federated_arms_use_the_proximal_strength_of_their_learner(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    inputs = _inputs(ExperimentName.FOCAL_FAMILY_ABSENCE)
    original = training.train_federated
    strengths: dict[Learner, set[ProximalStrength]] = {}

    def recording(
        context: training.TrainingContext,
        rows: TrainingRows,
        learner: Learner,
        strength: ProximalStrength,
        stream: RandomSeed,
        aggregation: AggregationRule | None = None,
    ) -> Scorer:
        strengths.setdefault(learner, set()).add(strength)
        return original(context, rows, learner, strength, stream, aggregation)

    monkeypatch.setattr(training, "train_federated", recording)
    train_design_arms(inputs)
    assert strengths == {
        Learner.FEDAVG: {0.0},
        Learner.FEDPROX: {inputs.context.config.fedprox_mu},
    }
    assert inputs.context.config.fedprox_mu > 0.0


def test_subset_federation_uses_only_its_present_clients() -> None:
    active = {ClientId.ANZHI, ClientId.APPCHINA}
    indices = np.flatnonzero(STUDY.table[Column.CLIENT].is_in(list(active)).to_numpy())
    study = StudyData(table=STUDY.table[indices], features=STUDY.features[indices])
    masks = design.family_masks(study, ("alpha", "beta"))
    orders = design.training_orders(study, SEED, 0)
    assert set(orders) == active
    attributes = evaluation.row_attributes(study, masks)
    pools = evaluation.build_pools(attributes, TARGETS)
    assert set(pools) == active
    rows = {client: order[:BUDGET] for client, order in orders.items()}
    context = training.TrainingContext(
        features=study.features,
        labels=attributes.labels,
        config=CONFIG.experiments.smoke_training,
        family=ModelFamily.MLP,
        device=Device.CPU,
        seed=SEED,
        transform_rule=None,
    )
    scorer = training.train_federated(context, rows, Learner.FEDAVG, 0.0, SEED)
    scores = evaluation.score_shared(scorer, study, pools)
    assert set(scores) == active
    assert all(len(scores[client]) == len(pools[client]) for client in active)


def test_subset_exposure_requires_consistent_clients_across_arms() -> None:
    orders = design.training_orders(STUDY, SEED, 0)
    active: TrainingRows = {
        client: orders[client][:BUDGET] for client in (ClientId.ANZHI, ClientId.APPCHINA)
    }
    first = ArmKey(learner=Learner.FEDAVG, condition=ExposureCondition.PEER_PRESENT, dose=None)
    second = ArmKey(
        learner=Learner.FEDAVG, condition=ExposureCondition.FAMILY_ABSENT_EVERYWHERE, dose=None
    )
    trainings: TrainingByArm = {}
    trainings[first] = active
    trainings[second] = active
    valid = design.validate_exposure(
        STUDY, trainings, {}, (), ExposureMode.HIDE_FROM_TARGET, 10, active
    )
    assert all(item.passed for item in valid)
    incomplete: TrainingRows = {ClientId.ANZHI: active[ClientId.ANZHI]}
    trainings[second] = incomplete
    checks = design.validate_exposure(
        STUDY,
        trainings,
        {},
        (),
        ExposureMode.HIDE_FROM_TARGET,
        10,
        active,
    )
    assert not next(
        item for item in checks if item.check == ValidationCheck.SAMPLE_SIZE_MATCHED
    ).passed


def test_merged_market_can_train_and_evaluate_as_a_distinct_client() -> None:
    active = [ClientId.ANZHI, ClientId.APPCHINA]
    indices = np.flatnonzero(STUDY.table[Column.CLIENT].is_in(active).to_numpy())
    table = STUDY.table[indices].with_columns(
        pl.when(pl.col(Column.CLIENT) == ClientId.APPCHINA)
        .then(pl.lit(TemporalClientId.GOOGLE_PLAY))
        .otherwise(pl.col(Column.CLIENT).cast(pl.String))
        .alias(Column.CLIENT)
    )
    study = StudyData(table=table, features=STUDY.features[indices])
    targets = (
        TargetPair(client=ClientId.ANZHI, family="alpha"),
        TargetPair(client=TemporalClientId.GOOGLE_PLAY, family="beta"),
    )
    masks = design.family_masks(study, ("alpha", "beta"))
    attributes = evaluation.row_attributes(study, masks)
    pools = evaluation.build_pools(attributes, targets)
    orders = design.training_orders(study, SEED, 0)
    assert set(orders) == set(pools) == {ClientId.ANZHI, TemporalClientId.GOOGLE_PLAY}
    arm = ArmKey(learner=Learner.FEDAVG, condition=ExposureCondition.PEER_PRESENT, dose=None)
    rows = design.select_training(
        orders, masks, design.exposure_spec(arm, ExposureMode.HIDE_FROM_TARGET, targets), {}, BUDGET
    )
    context = training.TrainingContext(
        features=study.features,
        labels=attributes.labels,
        config=CONFIG.experiments.smoke_training,
        family=ModelFamily.MLP,
        device=Device.CPU,
        seed=SEED,
        transform_rule=None,
    )
    scorer = training.train_federated(context, rows, Learner.FEDAVG, 0.0, SEED)
    scores = evaluation.score_shared(scorer, study, pools)
    saved = evaluation.score_table(pools, scores)
    assert set(saved[Column.TARGET_CLIENT]) == {ClientId.ANZHI, TemporalClientId.GOOGLE_PLAY}
    assert saved.height == sum(len(rows) for rows in pools.values())
    result = evaluation.evaluate_arm(
        arm,
        scores,
        pools,
        attributes,
        targets,
        CONFIG.experiments.operating,
    )
    assert set(result.operating[Column.CLIENT]) == {ClientId.ANZHI, TemporalClientId.GOOGLE_PLAY}
