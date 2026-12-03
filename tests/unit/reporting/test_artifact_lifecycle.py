from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import polars as pl
import pytest

import ctk_android.reporting.artifacts as artifacts
from ctk_android.config import load_config
from ctk_android.data.cache import write_record, write_table
from ctk_android.enums import (
    Artifact,
    Column,
    DatasetName,
    EvidenceClass,
    ExecutionMode,
    ExecutionRevisionLabel,
    PromotionBlock,
    PromotionState,
    ResultsDirectory,
    ResultsFile,
    RunStatus,
    Stage,
    StudyName,
)
from ctk_android.paths import Paths
from ctk_android.types import (
    CodeProvenance,
    DesignPromotion,
    ExecutionRecord,
    ManifestEntry,
    PromotedOutput,
    ResultsManifest,
    RunManifest,
    RunProvenanceDocument,
    RunValidationProvenance,
    SourceFingerprint,
)
from tests.architecture.source_index import REPO_ROOT


def _typed_callback(callback: Callable[..., Any]) -> Callable[..., Any]:
    return callback


CONFIG = load_config(Paths(REPO_ROOT))


@pytest.mark.parametrize(
    ("revisions", "expected"),
    [
        (("a" * 40, "a" * 40), "a" * 40),
        (("a" * 40, "b" * 40), ExecutionRevisionLabel.MULTIPLE),
        (("a" * 40, None), ExecutionRevisionLabel.NOT_RECORDED),
        ((), ExecutionRevisionLabel.NOT_RECORDED),
    ],
)
def test_code_provenance_uses_recorded_execution_revisions(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    revisions: tuple[str | None, ...],
    expected: str,
) -> None:
    records = tuple(
        RunValidationProvenance.model_construct(
            manifest=RunManifest.model_construct(
                execution=ExecutionRecord.model_construct(revision=revision)
                if revision is not None
                else None
            )
        )
        for revision in revisions
    )
    monkeypatch.setattr(
        artifacts,
        "_run_provenance",
        _typed_callback(lambda *_args: RunProvenanceDocument(runs=records)),
    )
    code_function = "_code"
    code = getattr(artifacts, code_function)(
        Paths(tmp_path), pl.DataFrame(), ExecutionMode.CONFIRMATORY
    )
    assert code.execution_revision == expected


def _index(*statuses: RunStatus) -> pl.DataFrame:
    return pl.DataFrame({Column.STATUS: list(statuses)}, schema={Column.STATUS: pl.String})


def test_study_blocks_collect_all_run_and_provenance_failures(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    paths = Paths(tmp_path)
    mode = ExecutionMode.DESIGN_STUDIES
    write_table(
        _index(RunStatus.FAILED_VALIDATION, RunStatus.INCOMPLETE),
        paths.analysis_file(mode, Artifact.RUN_INDEX),
    )
    monkeypatch.setattr(artifacts, "_stale_runs", _typed_callback(lambda *_args: True))

    blocks_name = "_study_blocks"
    blocks = getattr(artifacts, blocks_name)(paths, CONFIG, mode)

    assert set(blocks) == {
        PromotionBlock.VALIDATION_FAILED,
        PromotionBlock.RUNS_INCOMPLETE,
        PromotionBlock.PROVENANCE_STALE,
    }


def test_artifact_copy_and_csv_write_return_digest_entries(tmp_path: Path) -> None:
    paths = Paths(tmp_path)
    source = tmp_path / "source.parquet"
    pl.DataFrame({Column.VALUE: [1.0]}).write_parquet(source)
    copied = paths.results_file(ResultsDirectory.EVIDENCE, Artifact.PAIRED_EFFECTS)
    csv_target = paths.results_file(ResultsDirectory.TABLES, ResultsFile.SEED_STATUS)

    copy_name = "_copy"
    write_csv_name = "_write_csv"
    copy_entry = getattr(artifacts, copy_name)(source, copied, EvidenceClass.CONFIRMATORY_SEEDS)
    csv_entry = getattr(artifacts, write_csv_name)(
        pl.DataFrame({Column.VALUE: [1.0]}), csv_target, EvidenceClass.POST_CONFIRMATORY
    )

    assert copied.is_file()
    assert csv_target.is_file()
    assert copy_entry.digest
    assert copy_entry.evidence_class is EvidenceClass.CONFIRMATORY_SEEDS
    assert csv_entry.evidence_class is EvidenceClass.POST_CONFIRMATORY
    assert copy_entry.name != csv_entry.name


def test_hidden_family_promotion_blocks_when_manifest_is_absent_or_runs_are_incomplete(
    tmp_path: Path,
) -> None:
    paths = Paths(tmp_path)
    blocked = artifacts.promote_hidden_family(paths, ExecutionMode.CONFIRMATORY, _index())
    assert blocked.state is PromotionState.BLOCKED
    assert blocked.blocks == (PromotionBlock.NOT_CONFIRMATORY,)

    write_record(
        paths.results_root_file(ResultsFile.MANIFEST),
        ResultsManifest(mode=ExecutionMode.CONFIRMATORY, files=()),
    )
    incomplete = artifacts.promote_hidden_family(
        paths, ExecutionMode.CONFIRMATORY, _index(RunStatus.INCOMPLETE)
    )
    assert incomplete.state is PromotionState.BLOCKED
    assert incomplete.blocks == (PromotionBlock.RUNS_INCOMPLETE,)


def test_hidden_family_promotion_copies_each_table_and_merges_manifest(tmp_path: Path) -> None:
    paths = Paths(tmp_path)
    mode = ExecutionMode.CONFIRMATORY
    write_record(
        paths.results_root_file(ResultsFile.MANIFEST),
        ResultsManifest(mode=mode, files=()),
    )
    for artifact in artifacts.hidden_family_files():
        write_table(pl.DataFrame({Column.VALUE: [1.0]}), paths.analysis_file(mode, artifact))

    decision = artifacts.promote_hidden_family(paths, mode, _index(RunStatus.COMPLETED))

    manifest = artifacts.ResultsManifest.model_validate_json(
        paths.results_root_file(ResultsFile.MANIFEST).read_text(encoding="utf-8")
    )
    assert decision.state is PromotionState.PROMOTED
    assert len(manifest.files) == 2 * len(artifacts.hidden_family_files())
    assert all(entry.evidence_class is EvidenceClass.POST_CONFIRMATORY for entry in manifest.files)


def test_promotion_rejects_non_confirmatory_modes_before_reading_results(tmp_path: Path) -> None:
    decision = artifacts.promote(Paths(tmp_path), CONFIG, ExecutionMode.DEVELOPMENT)
    assert decision.state is PromotionState.BLOCKED
    assert decision.blocks == (PromotionBlock.NOT_CONFIRMATORY,)


def test_primary_promotion_writes_and_manifests_code_provenance(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    paths = Paths(tmp_path)
    mode = ExecutionMode.CONFIRMATORY
    index = pl.DataFrame(
        {
            Column.STATUS: [RunStatus.COMPLETED],
            Column.EXPERIMENT: ["end-to-end"],
            Column.SEED: [0],
            Column.SALT: [0],
        }
    )
    write_table(index, paths.analysis_file(mode, Artifact.RUN_INDEX))
    monkeypatch.setattr(artifacts, "promotion_blocks", _typed_callback(lambda *_args: ()))
    monkeypatch.setattr(artifacts, "evidence_files", _typed_callback(lambda: []))
    monkeypatch.setattr(artifacts, "statistics_files", _typed_callback(lambda: []))
    monkeypatch.setattr(artifacts, "ReportTable", ())
    monkeypatch.setattr(artifacts, "ReportFigure", ())
    monkeypatch.setattr(
        artifacts,
        "_code",
        _typed_callback(
            lambda *_args: CodeProvenance(
                execution_revision="rev1", analysis_revision="rev2", analysis_sources_clean=True
            )
        ),
    )
    monkeypatch.setattr(
        artifacts,
        "_entry",
        _typed_callback(
            lambda _path, evidence: ManifestEntry(
                name="provenance.json", digest="a" * 64, evidence_class=evidence
            )
        ),
    )
    monkeypatch.setattr(
        artifacts,
        "_run_provenance",
        _typed_callback(lambda *_args: RunProvenanceDocument(runs=())),
    )

    records: list[tuple[Path, object]] = []
    monkeypatch.setattr(
        artifacts,
        "write_record",
        _typed_callback(lambda path, record: records.append((path, record))),
    )
    fingerprint = SourceFingerprint(
        dataset=DatasetName.LAMDA, fingerprint="a" * 64, file_count=0, total_bytes=0
    )

    def read_record(_path: Path, record_type: type[object]) -> object:
        if record_type is RunManifest:
            return SimpleNamespace(environment=None)
        assert record_type is SourceFingerprint
        return fingerprint

    monkeypatch.setattr(artifacts, "read_record", _typed_callback(read_record))

    decision = artifacts.promote(paths, CONFIG, mode)

    code_path = paths.results_file(ResultsDirectory.PROVENANCE, ResultsFile.CODE)
    assert decision.state is PromotionState.PROMOTED
    assert any(path == code_path for path, _record in records)
    assert not code_path.exists()


def test_large_family_promotion_copies_typed_and_csv_artifacts(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    paths = Paths(tmp_path)
    mode = ExecutionMode.DESIGN_STUDIES
    index = _index(RunStatus.COMPLETED)
    write_table(index, paths.analysis_file(mode, Artifact.RUN_INDEX))
    artifacts_to_copy = (
        Artifact.LARGE_FAMILY_CTK,
        Artifact.LARGE_FAMILY_SEED_CTK,
        Artifact.LARGE_FAMILY_SUMMARY,
        Artifact.LARGE_FAMILY_STABILITY,
        Artifact.LARGE_FAMILY_STABILITY_SEEDS,
        Artifact.LARGE_FAMILY_STABILITY_SUMMARY,
    )
    for artifact in artifacts_to_copy:
        write_table(pl.DataFrame({Column.VALUE: [1.0]}), paths.analysis_file(mode, artifact))
    write_table(
        pl.DataFrame({Column.FAMILY: ["family"]}),
        paths.stage_file(Stage.FAMILIES, Artifact.LARGE_SELECTION),
    )
    monkeypatch.setattr(artifacts, "_study_blocks", _typed_callback(lambda *_args, **_kwargs: ()))
    monkeypatch.setattr(artifacts, "record_study", _typed_callback(lambda *_args: None))
    monkeypatch.setattr(
        artifacts,
        "_run_provenance",
        _typed_callback(lambda *_args: RunProvenanceDocument(runs=())),
    )
    monkeypatch.setattr(
        artifacts,
        "_code",
        _typed_callback(
            lambda *_args: CodeProvenance(
                execution_revision="rev1", analysis_revision="rev2", analysis_sources_clean=True
            )
        ),
    )

    decision = artifacts.promote_large_family(paths, CONFIG, mode)

    manifest = ResultsManifest.model_validate_json(
        paths.results_file(ResultsDirectory.DESIGN_STUDIES, ResultsFile.MANIFEST).read_text(
            encoding="utf-8"
        )
    )
    assert decision.state is PromotionState.PROMOTED
    assert len(manifest.files) == 17
    assert all(entry.evidence_class is EvidenceClass.PROSPECTIVE_STUDY for entry in manifest.files)


@pytest.mark.parametrize("promoter", ["design", "diagnostics"])
def test_design_study_promoters_record_requested_outputs(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, promoter: str
) -> None:
    paths = Paths(tmp_path)
    mode = ExecutionMode.DESIGN_STUDIES
    index_artifact = Artifact.DOSE_RUN_INDEX
    output_artifact = Artifact.DOSE_EFFECTS
    write_table(_index(RunStatus.COMPLETED), paths.analysis_file(mode, index_artifact))
    write_table(pl.DataFrame({Column.VALUE: [1.0]}), paths.analysis_file(mode, output_artifact))
    monkeypatch.setattr(artifacts, "_study_blocks", _typed_callback(lambda *_args, **_kwargs: ()))
    monkeypatch.setattr(artifacts, "record_study", _typed_callback(lambda *_args: None))
    monkeypatch.setattr(
        artifacts,
        "_run_provenance",
        _typed_callback(lambda *_args: RunProvenanceDocument(runs=())),
    )
    monkeypatch.setattr(
        artifacts,
        "_code",
        _typed_callback(
            lambda *_args: CodeProvenance(
                execution_revision="rev1", analysis_revision="rev2", analysis_sources_clean=False
            )
        ),
    )
    request = DesignPromotion(
        study=StudyName.EXACT_DOSE,
        experiments=(),
        index_artifact=index_artifact,
        code_file=ResultsFile.DOSE_CODE,
        artifacts=(output_artifact,),
        outputs=(
            PromotedOutput(
                artifact=output_artifact, evidence_class=EvidenceClass.POST_CONFIRMATORY
            ),
        ),
    )
    promote = (
        artifacts.promote_design_study if promoter == "design" else artifacts.promote_diagnostics
    )

    decision = promote(paths, CONFIG, mode, request)

    manifest = ResultsManifest.model_validate_json(
        paths.results_file(ResultsDirectory.DESIGN_STUDIES, ResultsFile.MANIFEST).read_text(
            encoding="utf-8"
        )
    )
    assert decision.state is PromotionState.PROMOTED
    assert len(manifest.files) == (5 if promoter == "design" else 6)
    expected_evidence = (
        EvidenceClass.PROSPECTIVE_STUDY if promoter == "design" else EvidenceClass.POST_CONFIRMATORY
    )
    expected_classes = {expected_evidence}
    if promoter == "diagnostics":
        expected_classes.update(
            (EvidenceClass.POST_HOC_DIAGNOSTIC, EvidenceClass.PROSPECTIVE_STUDY)
        )
    assert {entry.evidence_class for entry in manifest.files} == expected_classes
