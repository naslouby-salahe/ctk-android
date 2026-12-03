from pathlib import Path

import polars as pl
import pytest

from ctk_android.config import load_config
from ctk_android.data.cache import fingerprint_file, read_record, write_table
from ctk_android.enums import (
    Artifact,
    Column,
    EvidenceClass,
    ExecutionMode,
    ExperimentName,
    FailureReason,
    FileSuffix,
    PromotionBlock,
    PromotionState,
    ReportFigure,
    ReportTable,
    RunStatus,
)
from ctk_android.paths import Paths
from ctk_android.reporting.artifacts import collect_evidence, promote
from ctk_android.reporting.tables import (
    primary_calibration_sensitivity,
)
from ctk_android.types import CtkError, ProvisionalReportManifest, RunKey
from ctk_android.workflows.provisional_report import run_provisional_report
from ctk_android.workflows.report import (
    run_analysis,
    run_mode_report,
)
from tests.architecture.source_index import REPO_ROOT
from tests.conftest import run_is_finished
from tests.synthetic_workspace import clone_study

MODE = ExecutionMode.DEVELOPMENT


def test_report_regenerates_every_table_and_figure_from_saved_evidence(
    synthetic_development: Paths,
) -> None:
    paths = synthetic_development
    config = load_config(paths)
    assert all(run_is_finished(paths, key) for key in config.mode_keys(MODE))
    run_mode_report(paths, config, MODE)
    for table in ReportTable:
        assert paths.report_table_file(MODE, table).stat().st_size > 0
    for figure in ReportFigure:
        for suffix in (FileSuffix.PDF, FileSuffix.PNG):
            assert paths.report_figure_file(MODE, figure, suffix).stat().st_size > 0
    decomposition = pl.read_csv(
        paths.report_table_file(MODE, ReportTable.COLLABORATION_DECOMPOSITION)
    )
    assert {Column.ALPHA, Column.P_HOLM, Column.CI_LOW, Column.CI_HIGH} <= set(
        decomposition.columns
    )
    assert decomposition.height > 0


def test_promotion_is_blocked_outside_confirmatory_mode_and_writes_no_results(
    synthetic_development: Paths,
) -> None:
    paths = synthetic_development
    config = load_config(paths)

    def snapshot() -> dict[str, int]:
        return {
            f"{path}": path.stat().st_mtime_ns
            for path in (paths.root / "results").rglob("*")
            if path.is_file()
        }

    before = snapshot()
    decision = promote(paths, config, MODE)
    assert decision.state is PromotionState.BLOCKED
    assert decision.blocks == (PromotionBlock.NOT_CONFIRMATORY,)
    assert snapshot() == before


def test_runs_made_under_a_different_configuration_are_stale_and_never_analysed(
    synthetic_development: Paths,
) -> None:
    paths = synthetic_development
    config = load_config(paths)
    changed = config.model_copy(
        update={
            "experiments": config.experiments.model_copy(
                update={
                    "training": config.experiments.training.model_copy(
                        update={"local_epochs": config.experiments.training.local_epochs + 1}
                    )
                }
            )
        }
    )
    evidence = collect_evidence(paths, changed, MODE, fairness=False)
    completed = evidence.index.filter(pl.col(Column.STATUS) == RunStatus.COMPLETED).height
    assert completed == 0
    assert evidence.index.filter(pl.col(Column.STATUS) == RunStatus.STALE).height > 0
    with pytest.raises(CtkError) as failure:
        run_analysis(paths, changed, MODE)
    assert failure.value.reason is FailureReason.NO_COMPLETED_RUNS


def test_primary_calibration_sensitivity_uses_saved_scores(synthetic_development: Paths) -> None:
    paths = synthetic_development
    config = load_config(paths)
    seed = config.project.seeds.confirmatory[0]
    index = pl.DataFrame(
        {
            Column.EXPERIMENT: [ExperimentName.CONTROLLED_EXPOSURE],
            Column.STATUS: [RunStatus.COMPLETED],
            Column.SEED: [seed],
            Column.SALT: [0],
        }
    )
    assert run_is_finished(
        paths,
        RunKey(
            mode=ExecutionMode.CONFIRMATORY,
            experiment=ExperimentName.CONTROLLED_EXPOSURE,
            seed=seed,
            salt=0,
        ),
    )
    result = primary_calibration_sensitivity(paths, config, ExecutionMode.CONFIRMATORY, index)
    assert result.height > 0
    assert result[Column.EVIDENCE_CLASS].unique().to_list() == [EvidenceClass.POST_HOC_DIAGNOSTIC]
    assert {"reference_threshold_fpr", "reference_threshold_recall"} <= set(result.columns)


def test_provisional_report_snapshots_source_and_never_promotes_results(
    tmp_path: Path, synthetic_development: Paths
) -> None:
    paths = clone_study(tmp_path, synthetic_development)
    run_analysis(
        synthetic_development, load_config(synthetic_development), ExecutionMode.CONFIRMATORY
    )
    original = synthetic_development.analysis_file(
        ExecutionMode.CONFIRMATORY, Artifact.COLLABORATION_DECOMPOSITION
    )
    frame = pl.read_parquet(original).filter(
        (pl.col(Column.EXPERIMENT) == ExperimentName.CONTROLLED_EXPOSURE)
        & (pl.col(Column.ALPHA) == 0.05)
        & (pl.col(Column.METRIC) == "federation-unseen-recall")
        & (pl.col(Column.LEARNER) == "fedavg")
    )
    source = paths.analysis_file(ExecutionMode.CONFIRMATORY, Artifact.COLLABORATION_DECOMPOSITION)
    assert frame.height > 0
    write_table(frame, source)
    directory = run_provisional_report(paths, load_config(paths))
    manifest = read_record(
        paths.working_file(directory, Artifact.PROVISIONAL_MANIFEST), ProvisionalReportManifest
    )
    assert manifest.evidence_class is EvidenceClass.POST_HOC_DIAGNOSTIC
    assert manifest.input_digest == fingerprint_file(source)
    assert manifest.output_digest == fingerprint_file(
        paths.working_file(directory, Artifact.INFERENCE_SENSITIVITY)
    )
    assert manifest.source_files
    for record in manifest.source_files:
        source_file = paths.root / record.name
        assert fingerprint_file(paths.working_source_file(directory, source_file)) == record.digest
    assert not (tmp_path / "results").exists()


def test_provisional_report_rejects_incomplete_source_snapshot(tmp_path: Path) -> None:
    from ctk_android.types import CtkError

    with pytest.raises(CtkError, match="provisional report requires source files"):
        run_provisional_report(Paths(tmp_path), load_config(Paths(REPO_ROOT)))
    assert not (tmp_path / "outputs").exists()


def test_provisional_report_rejects_missing_evidence_before_creating_output(
    tmp_path: Path, synthetic_preprocessed: Paths
) -> None:
    from ctk_android.types import CtkError

    paths = clone_study(tmp_path, synthetic_preprocessed)
    with pytest.raises(CtkError, match="no completed confirmatory runs"):
        run_provisional_report(paths, load_config(paths))
    assert not paths.working_directory("unused").parent.exists()


def test_provisional_report_rejects_configuration_different_from_snapshot(
    tmp_path: Path, synthetic_preprocessed: Paths
) -> None:
    from ctk_android.enums import Device
    from ctk_android.types import CtkError

    paths = clone_study(tmp_path, synthetic_preprocessed)
    source = paths.analysis_file(ExecutionMode.CONFIRMATORY, Artifact.COLLABORATION_DECOMPOSITION)
    write_table(pl.DataFrame({"value": [1]}), source)
    config = load_config(paths)
    other_device = Device.CPU if config.project.device is not Device.CPU else Device.CUDA
    changed = config.model_copy(
        update={"project": config.project.model_copy(update={"device": other_device})}
    )
    with pytest.raises(CtkError, match="source changed"):
        run_provisional_report(paths, changed)
    assert not list(paths.working_directory("unused").parent.rglob(Artifact.PROVISIONAL_MANIFEST))


def test_provisional_report_requires_every_configuration_file(tmp_path: Path) -> None:
    from ctk_android.enums import ConfigFile
    from ctk_android.types import CtkError

    paths = Paths(tmp_path)
    (tmp_path / "src").symlink_to(REPO_ROOT / "src", target_is_directory=True)
    (tmp_path / "uv.lock").symlink_to(REPO_ROOT / "uv.lock")
    (tmp_path / "pyproject.toml").symlink_to(REPO_ROOT / "pyproject.toml")
    (tmp_path / "configs").mkdir()
    for name in ConfigFile:
        if name is not ConfigFile.STATISTICS:
            paths.config_file(name).symlink_to(Paths(REPO_ROOT).config_file(name))
    with pytest.raises(CtkError, match="provisional report requires source files"):
        run_provisional_report(paths, load_config(Paths(REPO_ROOT)))
    assert not paths.working_directory("unused").parent.exists()
