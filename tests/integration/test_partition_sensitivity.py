from pathlib import Path

import polars as pl
import pytest

from ctk_android.config import load_config
from ctk_android.data.cache import fingerprint_file, read_record, write_record
from ctk_android.enums import (
    Artifact,
    BudgetLevel,
    DatasetName,
    DiagnosticColumn,
    EligibilityProfile,
    EvidenceClass,
    ExecutionMode,
    ExperimentName,
    Learner,
    PartitionComparisonStatus,
    PartitionEvidenceStatus,
    PartitionSelection,
    PartitionSourceStatus,
    RunStatus,
    Stage,
)
from ctk_android.experiment.planning import plan_run, run_state
from ctk_android.paths import Paths
from ctk_android.reporting.partition_comparison import comparison_arms, partition_report
from ctk_android.types import (
    CtkError,
    EligibilityRule,
    PartitionManifest,
    RandomSeed,
    RunManifest,
    SourceFingerprint,
    StageReport,
)
from ctk_android.workflows import run as run_workflow
from ctk_android.workflows.operations import run_plan
from ctk_android.workflows.preprocess import partition_stage
from ctk_android.workflows.run import run_experiment
from tests.architecture.source_index import REPO_ROOT
from tests.unit.data.mcndroid_fixture import write_lamda


def test_independent_partition_runs_with_isolated_provenance(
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
    name = ExperimentName.PARTITION_OUTCOME_INDEPENDENT
    spec = base.experiments.experiments[name].model_copy(
        update={"learners": (Learner.LOCAL, Learner.FEDAVG)}
    )
    original_name = ExperimentName.CONTROLLED_EXPOSURE
    original_spec = base.experiments.experiments[original_name].model_copy(
        update={"learners": (Learner.LOCAL, Learner.FEDAVG), "modes": (ExecutionMode.CONFIRMATORY,)}
    )
    operating = base.experiments.operating.model_copy(
        update={"primary_alpha": 0.5, "alphas": (0.5,), "min_expected_exceedances": 1}
    )
    experiments = base.experiments.model_copy(
        update={
            "experiments": {name: spec, original_name: original_spec},
            "operating": operating,
            "training": base.experiments.smoke_training,
            "budgets": {**base.experiments.budgets, BudgetLevel.PRIMARY: 100},
        }
    )
    permissive = EligibilityRule(
        peer_min_fit=20,
        federation_min_test=5,
        own_domain_min_test=2,
        target_min_remaining_fit=50,
        target_min_fit=3,
    )
    data = base.data.model_copy(
        update={"eligibility": {**base.data.eligibility, EligibilityProfile.PRIMARY: permissive}}
    )
    seeds = base.project.seeds.model_copy(update={"confirmatory": (1,)})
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
    reports = partition_stage(paths, config, upstream, False)
    assert len(reports) == 2
    planned = plan_run(paths, config, name, ExecutionMode.DESIGN_STUDIES, RandomSeed(1), 0)
    assert planned.partition.selection is PartitionSelection.FIRST_CANDIDATE
    partition = read_record(
        paths.partition_file(planned.partition, Artifact.MANIFEST), PartitionManifest
    )
    assert partition.attempt == 0
    run_plan(paths, config, ExecutionMode.CONFIRMATORY)
    run_plan(paths, config, ExecutionMode.DESIGN_STUDIES)
    directory = paths.working_directory("test")
    directory.mkdir(parents=True)
    pending = partition_report(paths, config, directory)
    assert pending.status is PartitionEvidenceStatus.NOT_RUN
    assert not paths.working_file(directory, Artifact.PARTITION_COMPARISON).exists()
    original = run_experiment(paths, config, original_name, False)
    assert len(original) == 1
    assert original[0].status is RunStatus.COMPLETED
    outcome = run_experiment(paths, config, name, False)
    assert len(outcome) == 1
    assert outcome[0].status is RunStatus.COMPLETED
    manifest = read_record(paths.run_file(outcome[0].key, Artifact.MANIFEST), RunManifest)
    assert manifest.partition == planned.partition
    assert manifest.evidence_class is EvidenceClass.POST_HOC_DIAGNOSTIC
    assert manifest.execution is not None
    snapshot = manifest.execution.source_snapshot
    assert snapshot is not None
    assert all(
        fingerprint_file(
            paths.run_source_snapshot_file(outcome[0].key, snapshot.name, paths.root / item.name)
        )
        == item.digest
        for item in snapshot.source_files
    )
    result = partition_report(paths, config, directory)
    assert result.status is PartitionEvidenceStatus.COMPLETE
    assert result.training_source_status is PartitionSourceStatus.DIRTY_SOURCES_NOT_VERIFIED
    assert result.completed == result.expected == 2
    frame = pl.read_parquet(paths.working_file(directory, Artifact.PARTITION_COMPARISON))
    assert (frame[DiagnosticColumn.PARTITION_STATUS] == PartitionComparisonStatus.MATCHED).any()
    assert result.inputs
    assert result.output_digest == fingerprint_file(
        paths.working_file(directory, Artifact.PARTITION_COMPARISON)
    )
    assert all(fingerprint_file(paths.root / item.name) == item.digest for item in result.inputs)
    for mode in (ExecutionMode.CONFIRMATORY, ExecutionMode.DESIGN_STUDIES):
        family_plan = paths.plan_file(mode, Artifact.FAMILY_ASSIGNMENTS)
        assert family_plan.relative_to(paths.root).as_posix() in {
            item.name for item in result.inputs
        }
    snapshot_source = paths.root / snapshot.source_files[0].name
    snapshot_file = paths.run_source_snapshot_file(outcome[0].key, snapshot.name, snapshot_source)
    snapshot_content = snapshot_file.read_bytes()
    snapshot_file.write_bytes(b"damaged")
    with pytest.raises(CtkError, match="completed run"):
        run_experiment(paths, config, name, False)
    assert run_state(paths, outcome[0].key).status is RunStatus.COMPLETED
    snapshot_file.write_bytes(snapshot_content)
    run_file = paths.run_file(outcome[0].key, Artifact.MANIFEST)
    before = fingerprint_file(run_file)
    alternate_source = tmp_path / "alternate-source"
    alternate_source.mkdir()
    (alternate_source / "different.py").write_text("x = 1\n", encoding="utf-8")
    source_link = tmp_path / "src"
    assert source_link.is_symlink()
    source_link.unlink()
    source_link.symlink_to(alternate_source, target_is_directory=True)
    with pytest.raises(CtkError, match="plan or its source"):
        run_experiment(paths, config, name, False)
    assert run_state(paths, outcome[0].key).status is RunStatus.COMPLETED
    assert fingerprint_file(run_file) == before
    source_link.unlink()
    source_link.symlink_to(REPO_ROOT / "src", target_is_directory=True)
    assert run_experiment(paths, config, name, False)[0].reused
    missing = paths.run_scores_file(outcome[0].key, comparison_arms()[0])
    missing.unlink()
    incomplete_directory = paths.working_directory("incomplete")
    incomplete_directory.mkdir(parents=True)
    incomplete = partition_report(paths, config, incomplete_directory)
    assert incomplete.status is PartitionEvidenceStatus.INCOMPLETE
    assert incomplete.completed == 1
    assert not paths.working_file(incomplete_directory, Artifact.PARTITION_COMPARISON).exists()

    def interrupted(*_args: object, **_kwargs: object) -> None:
        raise RuntimeError("simulated interruption")

    monkeypatch.setattr(run_workflow, "_write_tables", interrupted)
    with pytest.raises(RuntimeError, match="simulated interruption"):
        run_experiment(paths, config, name, True)
    assert run_state(paths, outcome[0].key).status is RunStatus.INCOMPLETE
    assert not (tmp_path / "results").exists()
