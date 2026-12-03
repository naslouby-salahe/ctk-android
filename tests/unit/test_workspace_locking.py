import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import numpy as np
import polars as pl
import pytest
from filelock import FileLock

from ctk_android.config import Config, load_config
from ctk_android.enums import (
    Artifact,
    Column,
    DatasetName,
    ExecutionMode,
    FailureReason,
    Representation,
    Stage,
    TemporalLayout,
    TemporalPermission,
    ValidationCheck,
)
from ctk_android.paths import Paths
from ctk_android.types import (
    CtkError,
    StudyData,
    TemporalAudit,
    TemporalCandidate,
    TemporalCandidateSpec,
    TemporalPermissionFeatures,
    ValidationRecord,
)
from ctk_android.workflows import operations, preprocess, provisional_report, report
from tests.architecture.source_index import REPO_ROOT

CONFIG = load_config(Paths(REPO_ROOT))


@pytest.mark.parametrize(
    "operation",
    [
        lambda paths, config: preprocess.run_preprocess(paths, config, False),
        lambda paths, config: operations.run_plan(paths, config, ExecutionMode.CONFIRMATORY),
        lambda paths, config: operations.run_temporal_audit(paths, config),
        lambda paths, config: operations.prepare_temporal_permissions(paths, config),
        lambda paths, config: report.run_report(paths, config),
        lambda paths, config: provisional_report.run_provisional_report(paths, config),
    ],
    ids=[
        "preprocess",
        "plan",
        "temporal-audit",
        "temporal-prepare",
        "report",
        "provisional-report",
    ],
)
def test_shared_operations_refuse_to_start_when_workspace_is_busy(
    tmp_path: Path, operation: Callable[[Paths, Config], object], monkeypatch: pytest.MonkeyPatch
) -> None:
    paths = Paths(tmp_path)
    monkeypatch.setattr(paths, "working_source_complete", lambda _: True)
    paths.outputs.mkdir(parents=True)
    with FileLock(paths.training_lock_file(), timeout=0), pytest.raises(CtkError) as raised:
        operation(paths, CONFIG)
    assert raised.value.reason is FailureReason.RUN_BUSY
    assert list(paths.outputs.iterdir()) == [paths.training_lock_file()]


def test_workspace_lock_is_released_when_an_operation_fails(tmp_path: Path) -> None:
    paths = Paths(tmp_path)
    with pytest.raises(CtkError):
        operations.run_temporal_audit(paths, CONFIG)
    with FileLock(paths.training_lock_file(), timeout=0):
        assert paths.training_lock_file().is_file()


def test_temporal_audit_accepts_full_static_population(tmp_path: Path) -> None:
    paths = Paths(tmp_path)
    assignments = paths.stage_file(Stage.CLIENTS, Artifact.ASSIGNMENTS)
    identities = paths.stage_file(Stage.IDENTITY, Artifact.COMPONENTS)
    assignments.parent.mkdir(parents=True)
    identities.parent.mkdir(parents=True)
    pl.DataFrame(
        {Column.ROW: [0], Column.CLIENT: ["anzhi"], Column.YEAR_MONTH: [None], Column.LABEL: [0]},
        schema_overrides={Column.YEAR_MONTH: pl.String},
    ).write_parquet(assignments)
    pl.DataFrame({Column.ROW: [0], Column.COMPONENT: [0]}).write_parquet(identities)
    config = CONFIG.model_copy(
        update={
            "project": CONFIG.project.model_copy(
                update={"temporal_representation": Representation.LAMDA_STATIC}
            )
        }
    )
    audit = operations.run_temporal_audit(paths, config)
    assert audit.clients[Column.REPRESENTATION].to_list() == [Representation.LAMDA_STATIC]
    checks = {item.check: item for item in audit.validations}
    assert not checks[ValidationCheck.TEMPORAL_FEATURE_PROVENANCE].passed


def test_temporal_permission_preparation_requires_checks_and_stable_inputs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    paths = Paths(tmp_path)
    config = CONFIG.model_copy(
        update={
            "project": CONFIG.project.model_copy(
                update={"temporal_representation": Representation.LAMDA_STATIC}
            )
        }
    )
    files = (
        paths.stage_file(Stage.CLIENTS, Artifact.ASSIGNMENTS),
        paths.stage_file(Stage.IDENTITY, Artifact.COMPONENTS),
        paths.cache_file(Artifact.FEATURES),
        paths.lamda_release_files(config.data.lamda_release)[-1],
        paths.source_file(DatasetName.LAMDA, Artifact.INVENTORY),
        paths.source_file(DatasetName.LAMDA, Artifact.FINGERPRINT),
        paths.source_file(DatasetName.ANDROZOO, Artifact.FINGERPRINT),
    )
    for file in files:
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(b"input")
    candidate = TemporalCandidate(
        specification=TemporalCandidateSpec(
            layout=TemporalLayout.SUBSET,
            fit_end="2018-01",
            calibration_end="2019-01",
            clients=("anzhi", "appchina"),
        ),
        evaluated=True,
        selected=True,
        fit_eligible_families=1,
        jointly_evaluable_cells=1,
        validations=(),
    )
    static_warning = ValidationRecord(
        check=ValidationCheck.TEMPORAL_FEATURE_PROVENANCE, passed=False, detail="full features"
    )
    chronology = ValidationRecord(
        check=ValidationCheck.TEMPORAL_CHRONOLOGY, passed=True, detail="valid chronology"
    )
    required = (
        ValidationCheck.TEMPORAL_CLIENT_SUPPORT,
        ValidationCheck.TEMPORAL_FAMILY_COUNT,
        ValidationCheck.TEMPORAL_BUDGET,
        ValidationCheck.TEMPORAL_TEST_COVERAGE,
        ValidationCheck.TEMPORAL_OWN_TEST_COVERAGE,
        ValidationCheck.TEMPORAL_IDENTITY_ISOLATION,
        ValidationCheck.TEMPORAL_ROW_ALIGNMENT,
    )
    checks = tuple(ValidationRecord(check=check, passed=True, detail="valid") for check in required)
    audit = TemporalAudit(
        clients=pl.DataFrame(),
        families=pl.DataFrame({Column.CLIENT: ["anzhi"], Column.FAMILY: ["alpha"]}),
        study=pl.DataFrame({Column.LABEL: [1], Column.FAMILY: ["alpha"]}),
        candidates=(candidate,),
        validations=(static_warning, chronology, *checks),
    )
    monkeypatch.setattr(operations, "_run_temporal_audit_locked", lambda *_: audit)
    projected = TemporalPermissionFeatures(
        study=StudyData(
            table=pl.DataFrame(), features=np.zeros((1, len(TemporalPermission)), dtype=np.uint8)
        ),
        audit=pl.DataFrame({Column.FEATURE_NAME: list(TemporalPermission)}),
    )
    monkeypatch.setattr(
        operations.representations, "temporal_permission_features", lambda *_: projected
    )
    prepared = operations.prepare_temporal_permissions(paths, config)
    assert prepared.protocol == candidate.specification
    assert len(prepared.inputs) == len(files)
    assert len(prepared.targets) == 1
    assert prepared.targets[0].family == "alpha"
    assert all(record.passed for record in prepared.validations)

    invalid = audit.model_copy(
        update={"validations": (chronology.model_copy(update={"passed": False}), *checks)}
    )
    monkeypatch.setattr(operations, "_run_temporal_audit_locked", lambda *_: invalid)
    with pytest.raises(CtkError, match="temporal permission study is not ready"):
        operations.prepare_temporal_permissions(paths, config)

    missing = audit.model_copy(update={"validations": (static_warning, chronology)})
    monkeypatch.setattr(operations, "_run_temporal_audit_locked", lambda *_: missing)
    with pytest.raises(CtkError, match="complete set of protocol checks"):
        operations.prepare_temporal_permissions(paths, config)

    monkeypatch.setattr(operations, "_run_temporal_audit_locked", lambda *_: audit)

    def change_source(*_args: object) -> TemporalPermissionFeatures:
        files[0].write_bytes(b"changed")
        return projected

    monkeypatch.setattr(operations.representations, "temporal_permission_features", change_source)
    with pytest.raises(CtkError) as changed:
        operations.prepare_temporal_permissions(paths, config)
    assert changed.value.reason is FailureReason.SOURCE_STATE


def test_workspace_lock_excludes_another_process(tmp_path: Path) -> None:
    paths = Paths(tmp_path)
    paths.outputs.mkdir(parents=True)
    code = (
        "import sys\n"
        "from pathlib import Path\n"
        "from ctk_android.paths import Paths\n"
        "from ctk_android.types import CtkError\n"
        "try:\n"
        "    with Paths(Path(sys.argv[1])).workspace_lock():\n"
        "        print('acquired')\n"
        "except CtkError as error:\n"
        "    print(error.reason)\n"
    )
    with FileLock(paths.training_lock_file(), timeout=0):
        child = subprocess.run(
            [sys.executable, "-c", code, str(tmp_path)],
            capture_output=True,
            text=True,
            check=True,
            timeout=30,
        )
    assert child.stdout.strip() == FailureReason.RUN_BUSY
