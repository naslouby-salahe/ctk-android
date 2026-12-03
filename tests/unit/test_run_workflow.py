import ast
import subprocess
import sys
from pathlib import Path

import pytest
from filelock import FileLock

from ctk_android.config import Config, load_config
from ctk_android.enums import (
    Artifact,
    ClientId,
    ExecutionMode,
    ExperimentName,
    FailureReason,
    RunStatus,
)
from ctk_android.paths import Paths
from ctk_android.types import (
    CtkError,
    PartitionKey,
    PlannedRun,
    PlannedTargets,
    PlanSummary,
    PreprocessingSnapshot,
    RandomSeed,
    RunKey,
    RunReport,
    RunState,
    TargetPair,
    WorkingSourceFile,
)
from ctk_android.workflows import run as workflow
from tests.architecture.source_index import REPO_ROOT, SRC_ROOT, parse

CONFIG = load_config(Paths(REPO_ROOT))


def test_plan_rejects_changed_or_missing_source_identity(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from ctk_android.data.cache import fingerprint_file, write_record

    paths = Paths(tmp_path)
    mode = ExecutionMode.DEVELOPMENT
    identity = "a" * 64
    monkeypatch.setattr(workflow, "working_source_digest", lambda _: identity)
    matrix = paths.plan_file(mode, Artifact.RUN_MATRIX)
    assignments = paths.plan_file(mode, Artifact.FAMILY_ASSIGNMENTS)
    matrix.parent.mkdir(parents=True)
    matrix.write_bytes(b"matrix")
    assignments.write_bytes(b"assignments")
    plan = PlanSummary(
        mode=mode,
        config_fingerprint=CONFIG.fingerprint(),
        runs=1,
        infeasible=0,
        seeds=(RandomSeed(1),),
        source_digest=identity,
        matrix_digest=fingerprint_file(matrix),
        assignments_digest=fingerprint_file(assignments),
    )
    write_record(paths.plan_file(mode, Artifact.PLAN), plan)
    workflow.require_plans(paths, CONFIG, (mode,))
    paths.plan_file(mode, Artifact.PLAN).write_text("{broken", encoding="utf-8")
    with pytest.raises(CtkError, match="plan"):
        workflow.require_plans(paths, CONFIG, (mode,))
    for digest in ("b" * 64, None):
        write_record(
            paths.plan_file(mode, Artifact.PLAN), plan.model_copy(update={"source_digest": digest})
        )
        with pytest.raises(CtkError):
            workflow.require_plans(paths, CONFIG, (mode,))
    write_record(paths.plan_file(mode, Artifact.PLAN), plan)
    matrix.write_bytes(b"modified")
    with pytest.raises(CtkError):
        workflow.require_plans(paths, CONFIG, (mode,))
    matrix.write_bytes(b"matrix")
    monkeypatch.setattr(workflow, "executing_snapshot_digest", lambda _: "c" * 64)
    with pytest.raises(CtkError):
        workflow.require_plans(paths, CONFIG, (mode,))
    marker = paths.outputs / Artifact.PREPROCESSING_SNAPSHOT
    marker.write_bytes(b"verified preprocessing inventory")
    write_record(
        paths.plan_file(mode, Artifact.PLAN),
        plan.model_copy(
            update={
                "workspace_snapshot_digest": "c" * 64,
                "preprocessing_digest": fingerprint_file(marker),
            }
        ),
    )
    workflow.require_plans(paths, CONFIG, (mode,))
    marker.write_bytes(b"changed preprocessing inventory")
    with pytest.raises(CtkError):
        workflow.require_plans(paths, CONFIG, (mode,))


def test_reference_internal_run_selects_randomized_study_before_training(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from types import SimpleNamespace

    paths = Paths(tmp_path)
    key = CONFIG.campaign_keys(ExperimentName.TEMPORAL_REFERENCE)[0]
    target = TargetPair(client=ClientId.ANZHI, family="alpha")
    source_study = object()
    reference_study = object()
    monkeypatch.setattr(workflow, "executing_snapshot_digest", lambda *_: None)
    monkeypatch.setattr(workflow, "require_plans", lambda *_: None)
    monkeypatch.setattr(workflow, "run_provenance", lambda *_: None)
    monkeypatch.setattr(workflow, "capture_run_sources", lambda *_: None)
    monkeypatch.setattr(workflow, "configure_determinism", lambda: None)
    monkeypatch.setattr(workflow.representations, "run_input_inventory", lambda *_: ())
    monkeypatch.setattr(
        workflow.planning,
        "planned_targets",
        lambda *_: PlannedTargets(status=RunStatus.COMPLETED, targets=(target,)),
    )
    monkeypatch.setattr(
        workflow,
        "prepare_temporal_for_run",
        lambda *_: (
            SimpleNamespace(study=source_study),
            SimpleNamespace(audit=SimpleNamespace(study=reference_study)),
        ),
    )

    def check_study(study: object, _families: object) -> None:
        assert study is reference_study
        raise RuntimeError("selected reference study")

    monkeypatch.setattr(workflow.design, "family_masks", check_study)
    with pytest.raises(RuntimeError, match="selected reference study"):
        execute_name = "_execute_run_locked"
        getattr(workflow, execute_name)(paths, CONFIG, key, False)
    assert paths.run_file(key, Artifact.STATUS).is_file()
    assert not paths.run_file(key, Artifact.MANIFEST).exists()


def test_snapshot_planning_requires_preprocessing_inventory(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from ctk_android.workflows import operations

    paths = Paths(tmp_path)
    monkeypatch.setattr(operations, "executing_snapshot_digest", lambda _: "c" * 64)
    monkeypatch.setattr(operations, "verify_snapshot_environment", lambda _: None)
    with pytest.raises(CtkError, match="preprocess again"):
        operations.run_plan(paths, CONFIG, ExecutionMode.DEVELOPMENT)
    assert not paths.plan_file(ExecutionMode.DEVELOPMENT, Artifact.PLAN).exists()


def test_snapshot_planning_rejects_corrupted_planning_input(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from ctk_android.data.cache import fingerprint_file, write_record
    from ctk_android.workflows import operations, preprocess

    paths = Paths(tmp_path)
    key = CONFIG.mode_keys(ExecutionMode.DEVELOPMENT)[0]
    files = operations.planning.plan_input_files(paths, CONFIG, key)
    for file in files:
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(b"verified input")
    inventory = tuple(
        WorkingSourceFile(
            name=file.relative_to(paths.root).as_posix(), digest=fingerprint_file(file)
        )
        for file in sorted(set(files))
    )
    write_record(
        paths.outputs / Artifact.PREPROCESSING_SNAPSHOT,
        PreprocessingSnapshot(
            source_digest="a" * 64,
            workspace_snapshot_digest="b" * 64,
            configuration_fingerprint=CONFIG.fingerprint(),
            files=inventory,
        ),
    )
    monkeypatch.setattr(operations, "executing_snapshot_digest", lambda _: "b" * 64)
    monkeypatch.setattr(preprocess, "executing_snapshot_digest", lambda _: "b" * 64)
    monkeypatch.setattr(operations, "working_source_digest", lambda _: "a" * 64)
    monkeypatch.setattr(preprocess, "working_source_digest", lambda _: "a" * 64)
    monkeypatch.setattr(operations, "verify_snapshot_environment", lambda _: None)
    monkeypatch.setattr(Config, "mode_keys", lambda _self, _mode: (key,))
    monkeypatch.setattr(
        operations.planning, "plan_run", lambda *_: pytest.fail("corrupt input was read")
    )
    files[0].write_bytes(b"corrupted")
    with pytest.raises(CtkError, match="preprocess again"):
        operations.run_plan(paths, CONFIG, ExecutionMode.DEVELOPMENT)
    assert not paths.plan_file(ExecutionMode.DEVELOPMENT, Artifact.PLAN).exists()
    files[0].write_bytes(b"verified input")
    spec = CONFIG.experiments.experiments[key.experiment]

    def mutate_input(*_args: object) -> PlannedRun:
        files[0].write_bytes(b"changed during planning")
        return PlannedRun(
            key=key,
            partition=PartitionKey(
                seed=key.seed,
                salt=key.salt,
                grouping=spec.grouping,
                profile=spec.eligibility,
                selection=spec.partition_selection,
            ),
            targets=(TargetPair(client=ClientId.ANZHI, family="alpha"),),
            status=RunStatus.COMPLETED,
            reason=None,
        )

    monkeypatch.setattr(operations.planning, "plan_run", mutate_input)
    with pytest.raises(CtkError, match="preprocess again"):
        operations.run_plan(paths, CONFIG, ExecutionMode.DEVELOPMENT)
    assert not paths.plan_file(ExecutionMode.DEVELOPMENT, Artifact.PLAN).exists()
    (paths.outputs / Artifact.PREPROCESSING_SNAPSHOT).write_text("invalid", encoding="utf-8")
    with pytest.raises(CtkError, match="preprocess again"):
        operations.run_plan(paths, CONFIG, ExecutionMode.DEVELOPMENT)
    assert not paths.plan_file(ExecutionMode.DEVELOPMENT, Artifact.PLAN).exists()


def test_temporal_planning_checks_inputs_before_preparing_study(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from ctk_android.data.cache import write_record
    from ctk_android.enums import Stage
    from ctk_android.workflows import operations, preprocess

    paths = Paths(tmp_path)
    key = CONFIG.mode_keys(ExecutionMode.TEMPORAL)[0]
    input_name = (
        paths.stage_file(Stage.CLIENTS, Artifact.ASSIGNMENTS).relative_to(paths.root).as_posix()
    )
    recorded = WorkingSourceFile(name=input_name, digest="a" * 64)
    write_record(
        paths.outputs / Artifact.PREPROCESSING_SNAPSHOT,
        PreprocessingSnapshot(
            source_digest="b" * 64,
            workspace_snapshot_digest="c" * 64,
            configuration_fingerprint=CONFIG.fingerprint(),
            files=(recorded,),
        ),
    )
    monkeypatch.setattr(operations, "executing_snapshot_digest", lambda _: "c" * 64)
    monkeypatch.setattr(preprocess, "executing_snapshot_digest", lambda _: "c" * 64)
    monkeypatch.setattr(operations, "working_source_digest", lambda _: "b" * 64)
    monkeypatch.setattr(preprocess, "working_source_digest", lambda _: "b" * 64)
    monkeypatch.setattr(operations, "verify_snapshot_environment", lambda _: None)
    monkeypatch.setattr(Config, "mode_keys", lambda _self, _mode: (key,))
    monkeypatch.setattr(
        operations,
        "temporal_input_inventory",
        lambda *_: (recorded.model_copy(update={"digest": "changed"}),),
    )
    monkeypatch.setattr(
        operations, "prepare_temporal_permissions_locked", lambda *_: pytest.fail("prepared")
    )
    with pytest.raises(CtkError, match="preprocess again"):
        operations.run_plan(paths, CONFIG, ExecutionMode.TEMPORAL)
    assert not paths.plan_file(ExecutionMode.TEMPORAL, Artifact.PLAN).exists()


REPORT_OWNED_PATHS = {
    "analysis_file",
    "statistics_file",
    "report_table_file",
    "report_figure_file",
    "results_file",
    "results_root_file",
    "results_at",
    "results_entry",
    "results_listing",
    "results_name",
}


def _record_executions(monkeypatch: pytest.MonkeyPatch) -> list[RunKey]:
    executed: list[RunKey] = []

    def fake(_paths: Paths, _config: Config, key: RunKey, _overwrite: bool) -> RunReport:
        executed.append(key)
        return RunReport(
            key=key, status=RunStatus.COMPLETED, reused=False, directory=Path(key.experiment)
        )

    monkeypatch.setattr(workflow, "execute_run", fake)
    monkeypatch.setattr(workflow, "require_plans", lambda *_args: None)
    return executed


@pytest.mark.parametrize("experiment", list(CONFIG.experiments.experiments))
def test_run_executes_the_complete_configured_matrix_without_any_caller_input(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, experiment: ExperimentName
) -> None:
    executed = _record_executions(monkeypatch)
    spec = CONFIG.experiments.experiments[experiment]
    expected = [
        RunKey(mode=mode, experiment=experiment, seed=seed, salt=salt)
        for mode in ExecutionMode
        if mode is not ExecutionMode.SMOKE and CONFIG.experiments.runs_in(experiment, mode)
        for seed in CONFIG.seeds_for(experiment, mode)
        for salt in spec.salts
    ]
    if not expected:
        with pytest.raises(CtkError) as raised:
            workflow.run_experiment(Paths(tmp_path), CONFIG, experiment, False)
        assert raised.value.reason is FailureReason.NO_ELIGIBLE_TARGETS
        assert not executed
        return
    reports = workflow.run_experiment(Paths(tmp_path), CONFIG, experiment, False)
    assert executed == expected
    assert [report.key for report in reports] == expected


def test_a_multi_scope_experiment_runs_every_scope_with_its_own_seeds(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    executed = _record_executions(monkeypatch)
    workflow.run_experiment(Paths(tmp_path), CONFIG, ExperimentName.CONTROLLED_EXPOSURE, False)
    by_mode = {mode: [key.seed for key in executed if key.mode is mode] for mode in ExecutionMode}
    assert by_mode[ExecutionMode.DEVELOPMENT] == list(CONFIG.project.seeds.development)
    assert by_mode[ExecutionMode.CONFIRMATORY] == list(CONFIG.project.seeds.confirmatory)
    assert not by_mode[ExecutionMode.SMOKE]


def test_designed_experiments_resolve_their_dedicated_seed_ranges(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    executed = _record_executions(monkeypatch)
    workflow.run_experiment(
        Paths(tmp_path), CONFIG, ExperimentName.EXACT_EFFECTIVE_DOSE_PRIMARY, False
    )
    assert {key.seed for key in executed} == set(CONFIG.project.seeds.exact_dose)
    assert {key.mode for key in executed} == {ExecutionMode.DESIGN_STUDIES}


def test_the_salt_sensitivity_experiment_runs_every_configured_salt(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    executed = _record_executions(monkeypatch)
    workflow.run_experiment(
        Paths(tmp_path), CONFIG, ExperimentName.PARTITION_SALT_SENSITIVITY, False
    )
    salts = CONFIG.experiments.experiments[ExperimentName.PARTITION_SALT_SENSITIVITY].salts
    assert {key.salt for key in executed} == set(salts)
    assert len(executed) == len(salts) * len(CONFIG.project.seeds.confirmatory)


def test_smoke_only_experiments_are_not_runnable_through_run(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    executed = _record_executions(monkeypatch)
    with pytest.raises(CtkError):
        workflow.run_experiment(Paths(tmp_path), CONFIG, ExperimentName.END_TO_END, False)
    assert not executed


def test_run_needs_a_plan_for_every_mode_it_will_execute(tmp_path: Path) -> None:
    with pytest.raises(CtkError) as raised:
        workflow.run_experiment(Paths(tmp_path), CONFIG, ExperimentName.CONTROLLED_EXPOSURE, False)
    assert raised.value.reason is FailureReason.NO_ELIGIBLE_TARGETS
    assert "plan" in f"{raised.value}"


def test_run_never_builds_a_shared_report(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    _record_executions(monkeypatch)

    def forbidden(*_args: object, **_kwargs: object) -> None:
        raise AssertionError("run must not build a shared report")

    monkeypatch.setattr(workflow, "run_mode_report", forbidden)
    workflow.run_experiment(Paths(tmp_path), CONFIG, ExperimentName.NATURAL_SCARCITY, False)


def test_the_run_module_writes_only_run_artifacts_and_reads_plans() -> None:
    accessed = {
        node.attr
        for node in ast.walk(parse(SRC_ROOT / "workflows" / "run.py"))
        if isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Name)
        and node.value.id == "paths"
    }
    assert not accessed & REPORT_OWNED_PATHS


def test_no_experiment_shares_a_run_directory_with_another() -> None:
    directories = {
        Paths(REPO_ROOT).run_dir(key)
        for experiment in CONFIG.experiments.experiments
        for key in CONFIG.experiment_keys(experiment)
    }
    keys = [
        key
        for experiment in CONFIG.experiments.experiments
        for key in CONFIG.experiment_keys(experiment)
    ]
    assert len(directories) == len(keys)


def test_smoke_runs_the_whole_configured_smoke_matrix(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    executed = _record_executions(monkeypatch)
    monkeypatch.setattr(workflow, "run_plan", lambda *_args: [])
    monkeypatch.setattr(workflow, "run_mode_report", lambda *_args: None)
    monkeypatch.setattr(
        workflow.pl, "read_parquet", lambda *_args: workflow.pl.DataFrame({"value": [1.0]})
    )
    workflow.run_smoke(Paths(tmp_path), CONFIG, False)
    assert tuple(executed) == CONFIG.mode_keys(ExecutionMode.SMOKE)
    assert {key.experiment for key in executed} > {ExperimentName.END_TO_END}


@pytest.mark.parametrize("status", [RunStatus.FAILED_VALIDATION, RunStatus.INFEASIBLE])
def test_failed_runs_are_never_reused_as_completed(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, status: RunStatus
) -> None:
    paths = Paths(tmp_path)
    key = CONFIG.campaign_keys(ExperimentName.MATCHED_REPLACEMENT_PRIMARY)[0]
    monkeypatch.setattr(workflow, "require_plans", lambda *_args: None)
    monkeypatch.setattr(
        workflow.planning,
        "planned_targets",
        lambda *_: PlannedTargets(status=RunStatus.INFEASIBLE, targets=()),
    )
    monkeypatch.setattr(workflow, "run_provenance", lambda *_: None)
    monkeypatch.setattr(workflow, "is_reusable", lambda *_: True)
    monkeypatch.setattr(
        workflow.planning, "run_state", lambda *_: RunState(key=key, status=status, intact=True)
    )
    monkeypatch.setattr(
        workflow,
        "_record_infeasible",
        lambda *_: RunReport(
            key=key, status=RunStatus.INFEASIBLE, reused=False, directory=tmp_path
        ),
    )
    report = workflow.execute_run(paths, CONFIG, key, overwrite=False)
    assert report.status is RunStatus.INFEASIBLE
    assert not report.reused


def test_concurrent_process_cannot_enter_same_run(tmp_path: Path) -> None:
    paths = Paths(tmp_path)
    key = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[0]
    lock_file = paths.run_file(key, Artifact.RUN_LOCK)
    lock_file.parent.mkdir(parents=True)
    status = paths.run_file(key, Artifact.STATUS)
    status.write_text("preserved", encoding="utf-8")
    code = (
        "from pathlib import Path\n"
        "from ctk_android.config import load_config\n"
        "from ctk_android.paths import Paths\n"
        "from ctk_android.enums import ExperimentName\n"
        "from ctk_android.types import CtkError\n"
        "from ctk_android.workflows.run import execute_run\n"
        "import sys\n"
        "config = load_config(Paths(Path(sys.argv[1])))\n"
        "key = config.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[0]\n"
        "try:\n"
        "    execute_run(Paths(Path(sys.argv[2])), config, key, False)\n"
        "except CtkError as error:\n"
        "    print(error.reason)\n"
    )
    with FileLock(lock_file, timeout=0):
        child = subprocess.run(
            [sys.executable, "-c", code, str(REPO_ROOT), str(tmp_path)],
            capture_output=True,
            text=True,
            check=True,
            timeout=30,
        )
    assert child.stdout.strip() == FailureReason.RUN_BUSY
    assert status.read_text(encoding="utf-8") == "preserved"
    released = subprocess.run(
        [sys.executable, "-c", code, str(REPO_ROOT), str(tmp_path)],
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    )
    assert released.stdout.strip() == FailureReason.NO_ELIGIBLE_TARGETS
    assert status.read_text(encoding="utf-8") == "preserved"


def test_busy_run_does_not_write_an_infeasible_status(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    def busy(*_args: object, **_kwargs: object) -> RunReport:
        raise CtkError(FailureReason.RUN_BUSY, "already running")

    monkeypatch.setattr(workflow, "execute_run", busy)
    monkeypatch.setattr(workflow, "require_plans", lambda *_args: None)
    with pytest.raises(CtkError) as raised:
        workflow.run_experiment(Paths(tmp_path), CONFIG, ExperimentName.CONTROLLED_EXPOSURE, False)
    assert raised.value.reason is FailureReason.RUN_BUSY
    assert not (tmp_path / "outputs").exists()


def test_distinct_runs_train_concurrently_but_one_run_cannot_be_entered_twice(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    paths = Paths(tmp_path)
    first, second = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[:2]
    monkeypatch.setattr(
        workflow,
        "_execute_run_locked",
        lambda _paths, _config, key, _overwrite: RunReport(
            key=key, status=RunStatus.COMPLETED, reused=False, directory=tmp_path
        ),
    )
    with paths.run_lock(first), paths.workspace_lock():
        with pytest.raises(CtkError) as raised:
            workflow.execute_run(paths, CONFIG, first, overwrite=False)
        assert raised.value.reason is FailureReason.RUN_BUSY
        assert (
            workflow.execute_run(paths, CONFIG, second, overwrite=False).status
            is RunStatus.COMPLETED
        )


@pytest.mark.parametrize(
    "reason", [FailureReason.SCHEMA_MISMATCH, FailureReason.NO_ELIGIBLE_TARGETS]
)
def test_execution_errors_do_not_relabel_existing_evidence_as_infeasible(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, reason: FailureReason
) -> None:
    paths = Paths(tmp_path)
    key = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[0]
    status = paths.run_file(key, Artifact.STATUS)
    status.parent.mkdir(parents=True)
    original = b'{"status":"completed","reason":null}'
    status.write_bytes(original)

    def fail(*_args: object) -> RunReport:
        raise CtkError(reason, "failure before status could be changed safely")

    monkeypatch.setattr(workflow, "execute_run", fail)
    monkeypatch.setattr(workflow, "require_plans", lambda *_args: None)
    with pytest.raises(CtkError) as raised:
        workflow.run_experiment(paths, CONFIG, key.experiment, False)
    assert raised.value.reason is reason
    assert status.read_bytes() == original


@pytest.mark.parametrize(
    "status", [RunStatus.INCOMPLETE, RunStatus.INFEASIBLE, RunStatus.FAILED_VALIDATION]
)
def test_existing_partial_and_failed_runs_are_not_overwritten_implicitly(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, status: RunStatus
) -> None:
    paths = Paths(tmp_path)
    key = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[0]
    monkeypatch.setattr(workflow, "require_plans", lambda *_args: None)
    status_file = paths.run_file(key, Artifact.STATUS)
    status_file.parent.mkdir(parents=True)
    original = f'{{"status":"{status}","reason":null}}'.encode()
    status_file.write_bytes(original)
    monkeypatch.setattr(
        workflow.planning,
        "planned_targets",
        lambda *_: PlannedTargets(status=RunStatus.INFEASIBLE, targets=()),
    )
    monkeypatch.setattr(workflow, "run_provenance", lambda *_: None)
    with pytest.raises(CtkError) as raised:
        workflow.execute_run(paths, CONFIG, key, overwrite=False)
    assert raised.value.reason is FailureReason.SOURCE_STATE
    assert status_file.read_bytes() == original


def test_artifacts_without_a_status_are_not_overwritten(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    paths = Paths(tmp_path)
    key = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[0]
    orphan = paths.run_metric_file(key, Artifact.SUMMARY)
    orphan.parent.mkdir(parents=True)
    orphan.write_bytes(b"preserved partial output")
    monkeypatch.setattr(workflow, "require_plans", lambda *_: None)
    monkeypatch.setattr(
        workflow.planning, "planned_targets", lambda *_: pytest.fail("planning should not be read")
    )
    with pytest.raises(CtkError, match="artifacts without a status"):
        workflow.execute_run(paths, CONFIG, key, overwrite=False)
    assert orphan.read_bytes() == b"preserved partial output"
    assert not paths.run_file(key, Artifact.STATUS).exists()


def test_run_lock_is_released_after_abrupt_process_exit(tmp_path: Path) -> None:
    paths = Paths(tmp_path)
    key = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[0]
    lock_file = paths.run_file(key, Artifact.RUN_LOCK)
    lock_file.parent.mkdir(parents=True)
    child = subprocess.run(
        [
            sys.executable,
            "-c",
            "import os, sys; from filelock import FileLock; lock = FileLock(sys.argv[1]); "
            "lock.acquire(); os._exit(7)",
            str(lock_file),
        ],
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    assert child.returncode == 7
    with FileLock(lock_file, timeout=0):
        assert lock_file.is_file()
