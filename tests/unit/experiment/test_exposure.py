from pathlib import Path

import numpy as np
import polars as pl
import pytest

from ctk_android.enums import (
    ClientId,
    Column,
    DrawStream,
    ExposureCondition,
    ExposureMode,
    Learner,
    SplitRole,
    TemporalClientId,
)
from ctk_android.experiment import design
from ctk_android.types import ArmKey, ClientIdentifier, RandomSeed, StudyData, TrainingByArm
from tests.unit.synthetic import synthetic_study, synthetic_targets

BUDGET = 30
STUDY = synthetic_study()
TARGETS = synthetic_targets()
MASKS = design.family_masks(STUDY, ("alpha", "beta"))
ORDERS = design.training_orders(STUDY, RandomSeed(5), 0)


def test_temporal_client_uses_a_distinct_stream_without_changing_original_clients() -> None:
    seed = RandomSeed(5)
    table = pl.DataFrame(
        {
            Column.CLIENT: [ClientId.ANZHI] * BUDGET + [TemporalClientId.GOOGLE_PLAY] * BUDGET,
            Column.ROLE: [SplitRole.FIT] * (2 * BUDGET),
        },
        schema_overrides={Column.CLIENT: pl.String},
    )
    study = StudyData(table=table, features=np.zeros((table.height, 1), dtype=np.uint8))
    orders = design.training_orders(study, seed, 0)
    original = np.arange(BUDGET)
    original_rng = np.random.default_rng(np.random.SeedSequence([seed, 0, 2]))
    assert np.array_equal(orders[ClientId.ANZHI], original[original_rng.permutation(BUDGET)])
    temporal = np.arange(BUDGET, 2 * BUDGET)
    temporal_rng = np.random.default_rng(
        np.random.SeedSequence([seed, 0, DrawStream.TEMPORAL_CLIENT_ORDER, len(ClientId)])
    )
    assert np.array_equal(
        orders[TemporalClientId.GOOGLE_PLAY], temporal[temporal_rng.permutation(BUDGET)]
    )
    collision_rng = np.random.default_rng(np.random.SeedSequence([seed, 0, len(ClientId)]))
    assert not np.array_equal(
        orders[TemporalClientId.GOOGLE_PLAY], temporal[collision_rng.permutation(BUDGET)]
    )


def test_randomized_temporal_reference_preserves_exposure_conditions() -> None:
    from ctk_android.config import load_config
    from ctk_android.data.partitions import matched_temporal_reference
    from ctk_android.enums import EligibilityProfile, Grouping, ValidationCheck
    from ctk_android.paths import Paths
    from ctk_android.types import PartitionKey
    from tests.architecture.source_index import REPO_ROOT

    source = STUDY.model_copy(
        update={
            "table": STUDY.table.with_columns(
                pl.col(Column.ROW).alias(Column.COMPONENT),
                pl.when((pl.col(Column.LABEL) == 1) & (pl.col(Column.ROW) % 3 == 0))
                .then(pl.lit("gamma"))
                .otherwise(pl.col(Column.FAMILY))
                .alias(Column.FAMILY),
            )
        }
    )
    key = PartitionKey(
        seed=RandomSeed(5),
        salt=0,
        grouping=Grouping.COMPONENT,
        profile=EligibilityProfile.PRIMARY,
    )
    study = matched_temporal_reference(source, key, load_config(Paths(REPO_ROOT)).data)
    masks = design.family_masks(study, ("alpha", "beta"))
    orders = design.training_orders(study, key.seed, key.salt)
    training: TrainingByArm = {}
    for condition in (
        ExposureCondition.PEER_PRESENT,
        ExposureCondition.FAMILY_ABSENT_EVERYWHERE,
        ExposureCondition.FULL_EXPOSURE,
    ):
        arm = ArmKey(learner=Learner.CENTRAL, condition=condition, dose=None)
        spec = design.exposure_spec(arm, ExposureMode.HIDE_FROM_TARGET, TARGETS)
        training[arm] = design.select_training(orders, masks, spec, {}, BUDGET)
    checks = design.validate_exposure(
        study, training, masks, TARGETS, ExposureMode.HIDE_FROM_TARGET, 1, orders
    )
    checked = {item.check: item.passed for item in checks}
    assert checked[ValidationCheck.HIDDEN_FAMILY_ABSENT_FROM_TARGET]
    assert checked[ValidationCheck.PEER_FAMILY_PRESENT]
    assert checked[ValidationCheck.FAMILY_ABSENT_EVERYWHERE]
    assert checked[ValidationCheck.SAMPLE_SIZE_MATCHED]
    assert checked[ValidationCheck.TRAINING_EXCLUDES_TEST]
    full = training[
        ArmKey(learner=Learner.CENTRAL, condition=ExposureCondition.FULL_EXPOSURE, dose=None)
    ]
    assert masks["alpha"][full[ClientId.ANZHI]].any()


def test_randomized_reference_tiny_training_and_calibration(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from datetime import UTC, datetime
    from typing import cast

    import torch

    from ctk_android.config import load_config
    from ctk_android.data.cache import (
        fingerprint_model,
        fingerprint_table,
        write_record,
        write_table,
    )
    from ctk_android.data.partitions import matched_temporal_reference
    from ctk_android.enums import (
        Device,
        EligibilityProfile,
        ExecutionMode,
        ExperimentName,
        Grouping,
        ModelCheckpointField,
        ModelFamily,
        RunStatus,
        Stage,
        TemporalLayout,
        TemporalReferenceMethod,
    )
    from ctk_android.experiment import evaluation, training
    from ctk_android.experiment.design import DesignInputs
    from ctk_android.experiment.training import scorer_logits
    from ctk_android.paths import Paths
    from ctk_android.types import (
        ClientScorers,
        DataFingerprints,
        ExecutionRecord,
        PartitionKey,
        PlanSummary,
        Provenance,
        RunKey,
        RunManifest,
        SeedComponent,
        TemporalCandidateSpec,
        TemporalInputFingerprint,
        TemporalPreparedStudy,
        TemporalReferenceIdentity,
        TemporalReferenceReport,
        ValidationRecord,
    )
    from ctk_android.workflows import run as workflow
    from tests.architecture.source_index import REPO_ROOT

    config = load_config(Paths(REPO_ROOT))
    source = STUDY.model_copy(
        update={
            "table": STUDY.table.with_columns(
                pl.col(Column.ROW).alias(Column.COMPONENT),
                pl.when((pl.col(Column.LABEL) == 1) & (pl.col(Column.ROW) % 3 == 0))
                .then(pl.lit("gamma"))
                .otherwise(pl.col(Column.FAMILY))
                .alias(Column.FAMILY),
            )
        }
    )
    seed = RandomSeed(5)
    partition = PartitionKey(
        seed=seed, salt=0, grouping=Grouping.COMPONENT, profile=EligibilityProfile.PRIMARY
    )
    study = matched_temporal_reference(source, partition, config.data)
    masks = design.family_masks(study, ("alpha", "beta"))
    attributes = evaluation.row_attributes(study, masks)
    pools = evaluation.build_pools(attributes, TARGETS)
    training_config = config.experiments.smoke_training.model_copy(
        update={
            "local_epochs": 1,
            "central_epochs": 1,
            "federated_rounds": 1,
            "federated_local_epochs": 1,
        }
    )
    key = RunKey(
        mode=ExecutionMode.TEMPORAL, experiment=ExperimentName.TEMPORAL_REFERENCE, seed=seed, salt=0
    )
    inputs = DesignInputs(
        spec=config.experiments.experiments[key.experiment],
        config=config,
        key=key,
        context=training.TrainingContext(
            features=study.features,
            labels=attributes.labels,
            config=training_config,
            family=ModelFamily.MLP,
            device=Device.CPU,
            seed=training.derive_seed(seed, SeedComponent(0)),
            transform_rule=None,
        ),
        study=study,
        masks=masks,
        pools=pools,
        orders=design.training_orders(study, seed, 0),
        targets=TARGETS,
        budget=BUDGET,
    )
    train_arms_name = "_train_arms"
    trained = getattr(workflow, train_arms_name)(inputs, design.row_priorities(study, seed, 0))
    assert len(trained.arms) == 7
    checks = design.validate_exposure(
        study, trained.trainings, masks, TARGETS, ExposureMode.HIDE_FROM_TARGET, 1, inputs.orders
    )
    assert all(check.passed for check in checks)
    operating = config.experiments.operating.model_copy(
        update={"alphas": (0.5,), "min_expected_exceedances": 1}
    )
    for arm, result in trained.arms.items():
        assert all(np.isfinite(scores).all() for scores in result.scores.values())
        measured = evaluation.evaluate_arm(
            arm, result.scores, pools, attributes, TARGETS, operating
        )
        assert measured.operating.height == len(pools)
        assert (measured.operating[Column.CALIBRATION_BENIGN] > 0).all()
        checkpoint_file = tmp_path / f"{arm.label()}.pt"
        save_models_name = "_save_models"
        getattr(workflow, save_models_name)(checkpoint_file, result.scorers, None)
        checkpoint = torch.load(checkpoint_file, map_location="cpu", weights_only=False)
        saved = cast(ClientScorers, checkpoint[ModelCheckpointField.SCORERS])
        score_file = tmp_path / f"{arm.label()}.parquet"
        evaluation.score_table(pools, result.scores).write_parquet(score_file)
        scores = pl.read_parquet(score_file)
        for client, indices in pools.items():
            rows = scores.filter(pl.col(Column.TARGET_CLIENT) == client)
            np.testing.assert_array_equal(rows[Column.ROW].to_numpy(), indices)
            np.testing.assert_allclose(
                rows[Column.SCORE].to_numpy(),
                scorer_logits(saved[client], study.features, indices),
                rtol=1e-6,
                atol=1e-7,
            )
            calibration = (
                (attributes.clients[indices] == client)
                & (attributes.roles[indices] == SplitRole.CALIBRATION)
                & (attributes.labels[indices] == 0)
            )
            point = measured.operating.filter(pl.col(Column.CLIENT) == client).row(0, named=True)
            cal_scores = rows[Column.SCORE].to_numpy()[calibration]
            assert point[Column.CALIBRATION_BENIGN] == len(cal_scores)
            assert (
                point[Column.CALIBRATION_EXCEEDANCES]
                == (cal_scores > point[Column.THRESHOLD]).sum()
            )
            assert point[Column.CALIBRATION_TIES] == (cal_scores == point[Column.THRESHOLD]).sum()
    experiments = config.experiments.model_copy(
        update={
            "training": training_config,
            "operating": operating.model_copy(update={"primary_alpha": 0.5}),
            "budgets": {**config.experiments.budgets, inputs.spec.budget: BUDGET},
        }
    )
    rule = config.data.eligibility[EligibilityProfile.PRIMARY].model_copy(
        update={
            "peer_min_fit": 1,
            "own_domain_min_test": 1,
            "target_min_fit": 1,
            "target_min_remaining_fit": 1,
            "federation_min_test": 1,
        }
    )
    config = config.model_copy(
        update={
            "experiments": experiments,
            "project": config.project.model_copy(update={"device": Device.CPU}),
            "data": config.data.model_copy(
                update={
                    "eligibility": {**config.data.eligibility, EligibilityProfile.PRIMARY: rule}
                }
            ),
        }
    )
    protocol = TemporalCandidateSpec(
        layout=TemporalLayout.MARKET,
        fit_end="2018-01",
        calibration_end="2019-01",
        clients=("anzhi", "appchina"),
    )
    from ctk_android.data.partitions import temporal_protocol_checks, temporal_reference_checks

    temporal = TemporalPreparedStudy.model_construct(
        study=source,
        targets=TARGETS,
        protocol=protocol,
        families=pl.DataFrame({"family": ["alpha", "beta"]}),
        features=pl.DataFrame({"feature": ["synthetic"]}),
        validations=tuple(
            ValidationRecord(check=check, passed=True, detail="synthetic source")
            for check in temporal_protocol_checks()
        ),
        config=config.fingerprint(),
        inputs=(),
    )
    from ctk_android.data.partitions import audit_temporal_reference

    audit = audit_temporal_reference(study, TARGETS, config)
    reference = TemporalReferenceReport.model_construct(
        identity=TemporalReferenceIdentity(
            method=TemporalReferenceMethod.GROUP_RANDOMIZED_CONFIGURED_PROPORTIONS,
            seed=seed,
            protocol=protocol,
            preparation_config=config.fingerprint(),
            reference_config=config.fingerprint(),
            input_digest=fingerprint_model(
                TemporalInputFingerprint(config=config.fingerprint(), inputs=())
            ),
            targets=TARGETS,
            population_digest="b" * 64,
            feature_digest="c" * 64,
            feature_rows=study.table.height,
            feature_columns=study.features.shape[1],
            chronological_assignment_digest=fingerprint_table(
                source.table.select(Column.ROW, Column.ROLE)
            ),
            randomized_assignment_digest=fingerprint_table(
                study.table.select(Column.ROW, Column.ROLE)
            ),
        ),
        audit=audit.model_copy(
            update={
                "ready": True,
                "validations": tuple(
                    ValidationRecord(check=check, passed=True, detail="synthetic reference")
                    for check in temporal_reference_checks()
                ),
            }
        ),
    )
    provenance = Provenance(stage=Stage.RUNS, inputs="a" * 64)
    execution = ExecutionRecord(
        revision="synthetic",
        sources_clean=False,
        executed_at=datetime.now(UTC),
        protocol=config.fingerprint(),
        resolved_configuration="synthetic",
        data=DataFingerprints(lamda="b" * 64, androzoo="c" * 64, mcndroid_inventory=None),
    )
    paths = Paths(tmp_path / "run-workspace")
    plan = PlanSummary(
        mode=key.mode,
        config_fingerprint=config.fingerprint(),
        runs=1,
        infeasible=0,
        seeds=(seed,),
        temporal_protocol=protocol,
        temporal_references=(workflow.planning.temporal_reference_plan(reference),),
    )
    write_record(paths.plan_file(key.mode, workflow.Artifact.PLAN), plan)
    run_identity = {Column.EXPERIMENT: key.experiment, Column.SEED: key.seed, Column.SALT: key.salt}
    write_table(
        pl.DataFrame([{**run_identity, Column.STATUS: RunStatus.COMPLETED}]),
        paths.plan_file(key.mode, workflow.Artifact.RUN_MATRIX),
    )
    write_table(
        pl.DataFrame(
            [
                {**run_identity, Column.CLIENT: target.client, Column.FAMILY: target.family}
                for target in TARGETS
            ]
        ),
        paths.plan_file(key.mode, workflow.Artifact.FAMILY_ASSIGNMENTS),
    )
    assignments = paths.plan_file(key.mode, workflow.Artifact.FAMILY_ASSIGNMENTS)
    original_assignments = assignments.read_bytes()
    write_table(pl.read_parquet(assignments).head(0), assignments)
    with pytest.raises(workflow.CtkError, match="plan"):
        workflow.planning.require_temporal_reference_plan(paths, key, reference)
    assignments.write_bytes(original_assignments)
    monkeypatch.setattr(workflow, "executing_snapshot_digest", lambda *_: None)
    monkeypatch.setattr(workflow, "require_plans", lambda *_: None)
    monkeypatch.setattr(workflow, "run_provenance", lambda *_: provenance)
    monkeypatch.setattr(workflow, "capture_run_sources", lambda *_: None)
    monkeypatch.setattr(workflow, "prepare_temporal_for_run", lambda *_: (temporal, reference))
    monkeypatch.setattr(workflow, "audit_matched_reference", lambda *_: reference)
    monkeypatch.setattr(workflow, "_execution", lambda *_: execution)
    monkeypatch.setattr(workflow.representations, "run_input_inventory", lambda *_: ())
    execute_name = "_execute_run_locked"
    report = getattr(workflow, execute_name)(paths, config, key, False)
    assert report.status is RunStatus.COMPLETED
    from ctk_android.data.cache import fingerprint_file, read_record
    from ctk_android.types import ValidationDocument

    persisted = read_record(paths.run_file(key, workflow.Artifact.MANIFEST), RunManifest)
    assert persisted.temporal is not None
    assert persisted.temporal.reference is not None
    assert len(persisted.arms) == 7
    assert persisted.execution == execution
    assert len(persisted.outputs) == len(paths.run_artifact_files(key, persisted.arms))
    assert all(
        fingerprint_file(paths.root / item.name) == item.digest for item in persisted.outputs
    )
    validation = read_record(paths.run_file(key, workflow.Artifact.VALIDATION), ValidationDocument)
    assert any(
        record.check is workflow.ValidationCheck.REFERENCE_SUPPORT
        for record in validation.validations
    )
    assert not any(
        record.check is workflow.ValidationCheck.TEMPORAL_CHRONOLOGY
        for record in validation.validations
    )
    assert workflow.planning.run_state(paths, key).intact
    assert workflow.planning.reference_manifest_matches_plan(paths, key, persisted)
    monkeypatch.setattr(workflow, "is_reusable", lambda *_: True)
    monkeypatch.setattr(workflow, "run_sources_match", lambda *_: True)
    monkeypatch.setattr(workflow.representations, "run_inputs_match", lambda *_: True)
    state = workflow.planning.run_state(paths, key)
    reusable_name = "_run_reusable"
    assert getattr(workflow, reusable_name)(paths, config, key, provenance, state, None)
    role_file = paths.run_file(key, workflow.Artifact.TEMPORAL_REFERENCE_ROLES)
    original_roles = role_file.read_bytes()
    role_file.write_bytes(b"invalid roles")
    assert not getattr(workflow, reusable_name)(paths, config, key, provenance, state, None)
    role_file.write_bytes(original_roles)
    checkpoint_file = paths.run_models_file(key, persisted.arms[0])
    original = checkpoint_file.read_bytes()
    checkpoint_file.write_bytes(b"corrupted")
    assert not workflow.planning.run_state(paths, key).intact
    checkpoint_file.write_bytes(original)
    assert workflow.planning.run_state(paths, key).intact


def _select(
    condition: ExposureCondition, dose: int | None = None
) -> dict[ClientIdentifier, np.ndarray]:
    arm = ArmKey(learner=Learner.CENTRAL, condition=condition, dose=dose)
    spec = design.exposure_spec(arm, ExposureMode.HIDE_FROM_TARGET, TARGETS)
    priorities = design.row_priorities(STUDY, RandomSeed(5), 0)
    allowed = design.allowed_dose_rows(STUDY, MASKS, spec, priorities)
    return design.select_training(ORDERS, MASKS, spec, allowed, BUDGET)


def _count(rows: dict[ClientIdentifier, np.ndarray], client: ClientId, family: str) -> int:
    return MASKS[family][rows[client]].sum().item()


def test_hidden_family_is_absent_from_its_target_and_present_at_peers() -> None:
    rows = _select(ExposureCondition.PEER_PRESENT)
    assert _count(rows, ClientId.ANZHI, "alpha") == 0
    assert _count(rows, ClientId.APPCHINA, "beta") == 0
    assert _count(rows, ClientId.PLAY_EARLY, "alpha") > 0
    assert _count(rows, ClientId.ANZHI, "beta") > 0


def test_family_absent_everywhere_removes_target_families_from_every_client() -> None:
    rows = _select(ExposureCondition.FAMILY_ABSENT_EVERYWHERE)
    assert all(
        _count(rows, client, family) == 0 for client in ClientId for family in ("alpha", "beta")
    )


def test_blend_validation_rejects_local_rows_from_a_different_arm() -> None:
    arm = ArmKey(
        learner=Learner.BLEND, condition=ExposureCondition.FAMILY_ABSENT_EVERYWHERE, dose=None
    )
    absent = _select(ExposureCondition.FAMILY_ABSENT_EVERYWHERE)
    peer = _select(ExposureCondition.PEER_PRESENT)
    training: TrainingByArm = {}
    components: TrainingByArm = {}
    training[arm] = absent
    components[arm] = absent
    assert design.validate_blend_components(training, components).passed
    components[arm] = peer
    assert not design.validate_blend_components(training, components).passed
    assert not design.validate_blend_components(training, {}).passed
    assert not design.validate_blend_components({}, {}).passed


def test_full_exposure_restores_hidden_family_examples() -> None:
    rows = _select(ExposureCondition.FULL_EXPOSURE)
    assert _count(rows, ClientId.ANZHI, "alpha") > 0


def test_training_sizes_match_across_conditions_and_use_only_fit_rows() -> None:
    sizes = {
        condition: {client: rows.size for client, rows in _select(condition).items()}
        for condition in ExposureCondition
    }
    assert len({tuple(sorted(per.items())) for per in sizes.values()}) == 1
    roles = STUDY.table[Column.ROLE].to_numpy()
    for rows in _select(ExposureCondition.PEER_PRESENT).values():
        assert (roles[rows] == SplitRole.FIT).all()


def test_zero_dose_matches_the_family_absent_condition_for_target_families() -> None:
    rows = _select(ExposureCondition.PEER_PRESENT, dose=0)
    assert all(_count(rows, client, "alpha") == 0 for client in ClientId)


def test_dose_caps_the_peer_exposure_to_the_requested_count() -> None:
    dose = 3
    rows = _select(ExposureCondition.PEER_PRESENT, dose=dose)
    peers = sum(
        _count(rows, client, "alpha") for client in ClientId if client is not ClientId.ANZHI
    )
    assert peers <= dose
