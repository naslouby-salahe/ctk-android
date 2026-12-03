from pathlib import Path
from typing import cast

import numpy as np
import polars as pl
import pytest
import torch
from scipy.special import expit

from ctk_android.config import load_config
from ctk_android.data import partitions
from ctk_android.data.cache import read_record, write_record
from ctk_android.enums import (
    Artifact,
    BudgetLevel,
    ClientId,
    Column,
    DatasetName,
    EligibilityProfile,
    EvidenceClass,
    ExecutionMode,
    ExperimentName,
    ExposureCondition,
    Learner,
    ModelCheckpointField,
    PartitionEvidenceStatus,
    RunStatus,
    Stage,
    ValidationCheck,
)
from ctk_android.experiment import design
from ctk_android.experiment.training import TrainingContext, scorer_logits
from ctk_android.paths import Paths
from ctk_android.reporting.tables import operating_calibration
from ctk_android.types import (
    ArmResult,
    BlendComponents,
    ClientPools,
    CtkError,
    EligibilityRule,
    Epochs,
    RunManifest,
    SourceFingerprint,
    StageReport,
    StudyData,
    TrainingRows,
    ValidationDocument,
)
from ctk_android.workflows import run as run_workflow
from ctk_android.workflows.operations import run_plan
from ctk_android.workflows.preprocess import partition_stage
from ctk_android.workflows.provisional_report import matched_provisional_report
from ctk_android.workflows.run import run_experiment
from tests.architecture.source_index import REPO_ROOT
from tests.unit.data.mcndroid_fixture import write_lamda


def test_matched_replacement_trains_and_persists_balanced_arms(tmp_path: Path) -> None:
    paths = Paths(tmp_path)
    for name in ("src", "configs", "pyproject.toml", "uv.lock"):
        source = REPO_ROOT / name
        (tmp_path / name).symlink_to(source, target_is_directory=source.is_dir())
    write_lamda(tmp_path, 2400, 24)
    for dataset in (DatasetName.LAMDA, DatasetName.ANDROZOO):
        write_record(
            paths.source_file(dataset, Artifact.FINGERPRINT),
            SourceFingerprint(dataset=dataset, fingerprint="b" * 64, file_count=1, total_bytes=1),
        )
    base = load_config(Paths(REPO_ROOT))
    name = ExperimentName.MATCHED_REPLACEMENT_PRIMARY
    experiments = base.experiments.model_copy(
        update={
            "experiments": {name: base.experiments.experiments[name]},
            "training": base.experiments.smoke_training,
            "budgets": {**base.experiments.budgets, BudgetLevel.PRIMARY: 100},
            "operating": base.experiments.operating.model_copy(
                update={"primary_alpha": 0.5, "alphas": (0.5,), "min_expected_exceedances": 1}
            ),
        }
    )
    rule = EligibilityRule(
        peer_min_fit=20,
        federation_min_test=5,
        own_domain_min_test=2,
        target_min_remaining_fit=50,
        target_min_fit=3,
    )
    data = base.data.model_copy(
        update={"eligibility": {**base.data.eligibility, EligibilityProfile.PRIMARY: rule}}
    )
    seeds = base.project.seeds.model_copy(update={"placebo_controls": (1,)})
    config = base.model_copy(
        update={
            "experiments": experiments,
            "data": data,
            "project": base.project.model_copy(update={"seeds": seeds}),
        }
    )
    upstream = StageReport(
        stage=Stage.PARTITIONS,
        directory=paths.stage_dir(Stage.PARTITIONS),
        reused=False,
        fingerprint="a" * 64,
    )
    partition_stage(paths, config, upstream, False)
    run_plan(paths, config, ExecutionMode.DESIGN_STUDIES)
    reports = run_experiment(paths, config, name, False)
    assert len(reports) == 1
    assert reports[0].status is RunStatus.COMPLETED
    key = reports[0].key
    manifest = read_record(paths.run_file(key, Artifact.MANIFEST), RunManifest)
    assert {arm.condition for arm in manifest.arms} == {
        ExposureCondition.PEER_PRESENT,
        ExposureCondition.FAMILY_ABSENT_EVERYWHERE,
    }
    assert manifest.execution is not None
    assert manifest.execution.source_snapshot is not None
    balance = pl.read_parquet(paths.run_file(key, Artifact.REPLACEMENT_DIAGNOSTICS))
    assert not balance.is_empty()
    assert balance[Column.ROWS].sum() > 0
    exposure = pl.read_parquet(paths.run_file(key, Artifact.EXPOSURE))
    assert set(exposure[Column.TRAIN_ROWS].to_list()) == {100}
    assert exposure.filter(
        (pl.col(Column.CONDITION) == ExposureCondition.FAMILY_ABSENT_EVERYWHERE)
        & (pl.col(Column.ROWS) != 0)
    ).is_empty()
    operating = pl.read_parquet(paths.run_metric_file(key, Artifact.OPERATING_POINTS))
    assert operating.filter(
        (pl.col(Column.CALIBRATION_EXCEEDANCES) + pl.col(Column.CALIBRATION_TIES))
        > pl.col(Column.CALIBRATION_BENIGN)
    ).is_empty()
    index = pl.DataFrame(
        {
            Column.EXPERIMENT: [key.experiment],
            Column.SEED: [key.seed],
            Column.SALT: [key.salt],
            Column.STATUS: [RunStatus.COMPLETED],
        }
    )
    calibration = operating_calibration(paths, config, key.mode, index)
    assert calibration[Column.CALIBRATION_COUNTS_RECORDED].all()
    assert calibration[Column.CALIBRATION_TIE_FRACTION].null_count() == 0
    assert run_experiment(paths, config, name, False)[0].reused
    directory = paths.working_directory("matched-test")
    directory.mkdir(parents=True)
    report = matched_provisional_report(paths, config, directory)
    assert report.status is PartitionEvidenceStatus.COMPLETE
    assert report.evidence_class is EvidenceClass.POST_HOC_DIAGNOSTIC
    assert report.expected == report.completed == 1
    assert report.sources_match_current is True
    assert len(report.outputs) == 4
    assert not pl.read_parquet(
        paths.working_file(directory, Artifact.CONTROLS_MATCHED_EFFECTS)
    ).is_empty()

    extra_seeds = seeds.model_copy(update={"placebo_controls": (1, 2)})
    partial_config = config.model_copy(
        update={"project": config.project.model_copy(update={"seeds": extra_seeds})}
    )
    partial = matched_provisional_report(paths, partial_config, directory)
    assert partial.status is PartitionEvidenceStatus.INCOMPLETE
    assert partial.completed == 1
    assert partial.expected == 2
    assert pl.read_parquet(
        paths.working_file(directory, Artifact.CONTROLS_MATCHED_EFFECTS)
    ).is_empty()
    assert manifest.outputs
    checkpoint = paths.run_models_file(key, manifest.arms[0])
    original = checkpoint.read_bytes()
    checkpoint.write_bytes(b"modified")
    with pytest.raises(CtkError, match="changed or invalid provenance"):
        run_experiment(paths, config, name, False)
    checkpoint.write_bytes(original)
    assert run_experiment(paths, config, name, False)[0].reused
    partition = paths.partition_file(manifest.partition, Artifact.ASSIGNMENTS)
    original_partition = partition.read_bytes()
    partition.write_bytes(original_partition + b"changed")
    with pytest.raises(CtkError, match="changed or invalid provenance"):
        run_experiment(paths, config, name, False)
    partition.write_bytes(original_partition)
    assert run_experiment(paths, config, name, False)[0].reused


def test_blend_components_follow_each_exposure_condition(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    paths = Paths(tmp_path)
    for name in ("src", "configs", "pyproject.toml", "uv.lock"):
        source = REPO_ROOT / name
        (tmp_path / name).symlink_to(source, target_is_directory=source.is_dir())
    write_lamda(tmp_path, 2400, 24)
    for dataset in (DatasetName.LAMDA, DatasetName.ANDROZOO):
        write_record(
            paths.source_file(dataset, Artifact.FINGERPRINT),
            SourceFingerprint(dataset=dataset, fingerprint="b" * 64, file_count=1, total_bytes=1),
        )
    base = load_config(Paths(REPO_ROOT))
    name = ExperimentName.LOCAL_HEAVY_BLEND
    spec = base.experiments.experiments[name].model_copy(
        update={
            "modes": (ExecutionMode.DEVELOPMENT,),
            "learners": (
                Learner.LOCAL,
                Learner.FEDAVG,
                Learner.BLEND,
                Learner.LOCAL_HEAVY_BLEND,
            ),
            "conditions": (
                ExposureCondition.PEER_PRESENT,
                ExposureCondition.FAMILY_ABSENT_EVERYWHERE,
                ExposureCondition.FULL_EXPOSURE,
            ),
        }
    )
    experiments = base.experiments.model_copy(
        update={
            "experiments": {name: spec},
            "training": base.experiments.smoke_training,
            "budgets": {**base.experiments.budgets, BudgetLevel.PRIMARY: 100},
            "operating": base.experiments.operating.model_copy(
                update={"primary_alpha": 0.5, "alphas": (0.5,), "min_expected_exceedances": 1}
            ),
        }
    )
    rule = EligibilityRule(
        peer_min_fit=20,
        federation_min_test=5,
        own_domain_min_test=2,
        target_min_remaining_fit=50,
        target_min_fit=3,
    )
    data = base.data.model_copy(
        update={"eligibility": {**base.data.eligibility, EligibilityProfile.PRIMARY: rule}}
    )
    seeds = base.project.seeds.model_copy(update={"development": (1,)})
    config = base.model_copy(
        update={
            "experiments": experiments,
            "data": data,
            "project": base.project.model_copy(update={"seeds": seeds}),
        }
    )
    upstream = StageReport(
        stage=Stage.PARTITIONS,
        directory=paths.stage_dir(Stage.PARTITIONS),
        reused=False,
        fingerprint="a" * 64,
    )
    partition_stage(paths, config, upstream, False)
    run_plan(paths, config, ExecutionMode.DEVELOPMENT)
    local_calls: list[TrainingRows] = []
    original_name = "_train_local"
    original = getattr(run_workflow, original_name)

    def track_local(
        context: TrainingContext,
        rows: TrainingRows,
        study: StudyData,
        pools: ClientPools,
        epochs: Epochs,
    ) -> ArmResult:
        local_calls.append({client: values.copy() for client, values in rows.items()})
        return original(context, rows, study, pools, epochs)

    monkeypatch.setattr(run_workflow, original_name, track_local)
    report = run_experiment(paths, config, name, False)[0]
    assert report.status is RunStatus.COMPLETED
    manifest = read_record(paths.run_file(report.key, Artifact.MANIFEST), RunManifest)
    study = partitions.load_lamda_study(
        paths,
        manifest.partition,
        config.data,
        spec.family_labels,
        config.experiments.permutation_seed_offset,
    )
    masks = design.family_masks(
        study, tuple(dict.fromkeys(pair.family for pair in manifest.targets))
    )
    assert len(local_calls) == 3
    peer, absent, full = local_calls
    assert any(mask[rows].any() for mask in masks.values() for rows in peer.values())
    assert not any(mask[rows].any() for mask in masks.values() for rows in absent.values())
    assert any(mask[rows].any() for mask in masks.values() for rows in full.values())
    blend_absent = next(
        arm
        for arm in manifest.arms
        if arm.learner is Learner.BLEND
        and arm.condition is ExposureCondition.FAMILY_ABSENT_EVERYWHERE
    )
    checkpoint = torch.load(
        paths.run_models_file(report.key, blend_absent), map_location="cpu", weights_only=False
    )
    components = checkpoint[ModelCheckpointField.BLEND_COMPONENTS]
    assert components is not None
    assert set(components.local) == set(absent)
    heavier = next(
        arm
        for arm in manifest.arms
        if arm.learner is Learner.LOCAL_HEAVY_BLEND
        and arm.condition is ExposureCondition.FAMILY_ABSENT_EVERYWHERE
    )
    heavy_checkpoint = torch.load(
        paths.run_models_file(report.key, heavier), map_location="cpu", weights_only=False
    )
    assert components.weight == 0.5
    assert heavy_checkpoint[ModelCheckpointField.BLEND_COMPONENTS].weight == 0.75
    peer_arms = {
        arm.learner: arm for arm in manifest.arms if arm.condition is ExposureCondition.PEER_PRESENT
    }
    scores = {
        learner: pl.read_parquet(paths.run_scores_file(report.key, peer_arms[learner]))
        for learner in (Learner.LOCAL, Learner.FEDAVG, Learner.BLEND, Learner.LOCAL_HEAVY_BLEND)
    }
    for frame in scores.values():
        assert frame.select(Column.TARGET_CLIENT, Column.ROW).equals(
            scores[Learner.LOCAL].select(Column.TARGET_CLIENT, Column.ROW)
        )
    local_probability = 1 / (1 + np.exp(-scores[Learner.LOCAL][Column.SCORE].to_numpy()))
    fed_probability = 1 / (1 + np.exp(-scores[Learner.FEDAVG][Column.SCORE].to_numpy()))
    np.testing.assert_allclose(
        scores[Learner.LOCAL_HEAVY_BLEND][Column.SCORE].to_numpy(),
        0.75 * local_probability + 0.25 * fed_probability,
        rtol=1e-6,
    )
    for condition in (
        ExposureCondition.PEER_PRESENT,
        ExposureCondition.FAMILY_ABSENT_EVERYWHERE,
        ExposureCondition.FULL_EXPOSURE,
    ):
        saved: dict[Learner, BlendComponents] = {}
        for learner, weight in ((Learner.BLEND, 0.5), (Learner.LOCAL_HEAVY_BLEND, 0.75)):
            arm = next(
                item
                for item in manifest.arms
                if item.learner is learner and item.condition is condition
            )
            checkpoint = torch.load(
                paths.run_models_file(report.key, arm), map_location="cpu", weights_only=False
            )
            component = cast(BlendComponents, checkpoint[ModelCheckpointField.BLEND_COMPONENTS])
            assert component.weight == weight
            frame = pl.read_parquet(paths.run_scores_file(report.key, arm))
            for client in component.local:
                part = frame.filter(pl.col(Column.TARGET_CLIENT) == ClientId(client))
                rows = part[Column.ROW].to_numpy().astype(np.int64)
                local = scorer_logits(component.local[client], study.features, rows)
                shared = scorer_logits(component.shared[client], study.features, rows)
                np.testing.assert_allclose(
                    part[Column.SCORE].to_numpy(),
                    weight * expit(local) + (1 - weight) * expit(shared),
                    rtol=1e-6,
                    atol=1e-7,
                )
            saved[learner] = component
        for client in saved[Learner.BLEND].local:
            for first_group, second_group in (
                (saved[Learner.BLEND].local, saved[Learner.LOCAL_HEAVY_BLEND].local),
                (saved[Learner.BLEND].shared, saved[Learner.LOCAL_HEAVY_BLEND].shared),
            ):
                first_network = first_group[client].network
                second_network = second_group[client].network
                assert first_network is not None
                assert second_network is not None
                first = first_network.state_dict()
                second = second_network.state_dict()
                assert all(torch.equal(first[name], second[name]) for name in first)
    validation = read_record(paths.run_file(report.key, Artifact.VALIDATION), ValidationDocument)
    assert next(
        check
        for check in validation.validations
        if check.check is ValidationCheck.BLEND_COMPONENT_ROWS
    ).passed
