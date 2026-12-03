from pathlib import Path

from ctk_android.config import load_config
from ctk_android.data.cache import read_record, write_record
from ctk_android.enums import (
    Artifact,
    DatasetName,
    EvidenceClass,
    ExecutionMode,
    ResultsFile,
    StudyName,
)
from ctk_android.paths import Paths
from ctk_android.reporting.artifacts import record_study
from ctk_android.types import (
    CodeProvenance,
    ManifestEntry,
    SourceFingerprint,
    StudyRegistry,
    StudyRequest,
)
from tests.architecture.source_index import REPO_ROOT

CONFIG = load_config(Paths(REPO_ROOT))
MODE = ExecutionMode.DESIGN_STUDIES
DIGEST = "a" * 64
CODE = CodeProvenance(execution_revision="x", analysis_revision="y", analysis_sources_clean=True)


def _workspace(root: Path) -> Paths:
    paths = Paths(root)
    for dataset in (DatasetName.LAMDA, DatasetName.ANDROZOO):
        write_record(
            paths.source_file(dataset, Artifact.FINGERPRINT),
            SourceFingerprint(dataset=dataset, fingerprint=DIGEST, file_count=1, total_bytes=1),
        )
    write_record(
        paths.representation_file(Artifact.FINGERPRINT),
        SourceFingerprint(
            dataset=DatasetName.MCNDROID, fingerprint="b" * 64, file_count=1, total_bytes=1
        ),
    )
    return paths


def _request(study: StudyName, name: str) -> StudyRequest:
    return StudyRequest(
        study=study,
        mode=MODE,
        experiments=CONFIG.experiments.large_family_experiments,
        evidence_class=EvidenceClass.PROSPECTIVE_STUDY,
        code=CODE,
        artifacts=(
            ManifestEntry(name=name, digest=DIGEST, evidence_class=EvidenceClass.PROSPECTIVE_STUDY),
        ),
    )


def test_each_study_keeps_one_entry_replaced_on_repromotion(tmp_path: Path) -> None:
    paths = _workspace(tmp_path)
    record_study(paths, CONFIG, _request(StudyName.REPRESENTATION, "first"))
    record_study(paths, CONFIG, _request(StudyName.EXACT_DOSE, "dose"))
    record_study(paths, CONFIG, _request(StudyName.REPRESENTATION, "second"))
    record = read_record(paths.results_root_file(ResultsFile.STUDY_PROVENANCE), StudyRegistry)
    assert [study.name for study in record.studies] == [
        StudyName.EXACT_DOSE,
        StudyName.REPRESENTATION,
    ]
    dose, representation = record.studies
    assert representation.artifacts[0].name == "second"
    assert representation.data.mcndroid_inventory == "b" * 64
    assert dose.data.mcndroid_inventory is None
    assert dose.seeds == tuple(
        sorted(
            {
                seed
                for experiment in CONFIG.experiments.large_family_experiments
                for seed in CONFIG.seeds_for(experiment, MODE)
            }
        )
    )


def test_diagnostic_study_is_recorded(tmp_path: Path) -> None:
    paths = _workspace(tmp_path)
    record_study(paths, CONFIG, _request(StudyName.DIAGNOSTICS, "diagnostic"))
    record = read_record(paths.results_root_file(ResultsFile.STUDY_PROVENANCE), StudyRegistry)
    assert len(record.studies[0].run_fingerprints) == len(
        CONFIG.experiments.large_family_experiments
    )
