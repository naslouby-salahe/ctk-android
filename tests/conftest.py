from collections.abc import Iterator
from pathlib import Path

import pytest

from ctk_android.enums import RunStatus, SourceFile, Stage, WorkspaceDirectory
from ctk_android.experiment import planning
from ctk_android.paths import Paths
from ctk_android.types import RunKey
from tests.architecture.source_index import REPO_ROOT
from tests.isolation import snapshot_evidence
from tests.synthetic_workspace import (
    build_preprocessed_study,
    clone_study,
    run_development_study,
)

SAVED_EVIDENCE = (
    WorkspaceDirectory.PREPROCESSING,
    WorkspaceDirectory.PLANS,
    Stage.RUNS,
)
EVIDENCE_ROOT_ENTRIES = (
    SourceFile.PROJECT_MARKER,
    SourceFile.LOCKFILE,
    WorkspaceDirectory.CONFIGS,
    WorkspaceDirectory.DATA,
    WorkspaceDirectory.SOURCE,
)


def _link(source: Path, target: Path) -> None:
    if source.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        target.symlink_to(source, target_is_directory=source.is_dir())


def run_is_finished(paths: Paths, key: RunKey) -> bool:
    state = planning.run_state(paths, key)
    return state.intact and state.status in (RunStatus.COMPLETED, RunStatus.INFEASIBLE)


def require_finished_runs(paths: Paths, keys: tuple[RunKey, ...]) -> None:
    unfinished = [key for key in keys if not run_is_finished(paths, key)]
    if unfinished or not keys:
        pytest.skip(f"needs {len(keys)} finished runs; {len(unfinished)} are not finished")


@pytest.fixture(scope="module")
def evidence_workspace(tmp_path_factory: pytest.TempPathFactory) -> Paths:
    root = tmp_path_factory.mktemp("evidence")
    for entry in EVIDENCE_ROOT_ENTRIES:
        _link(REPO_ROOT / entry, root / entry)
    for entry in SAVED_EVIDENCE:
        _link(
            REPO_ROOT / WorkspaceDirectory.OUTPUTS / entry,
            root / WorkspaceDirectory.OUTPUTS / entry,
        )
    return Paths(root)


@pytest.fixture(scope="session")
def synthetic_preprocessed(tmp_path_factory: pytest.TempPathFactory) -> Paths:
    return build_preprocessed_study(tmp_path_factory.mktemp("synthetic"))


@pytest.fixture(scope="session")
def synthetic_development(
    tmp_path_factory: pytest.TempPathFactory, synthetic_preprocessed: Paths
) -> Paths:
    paths = clone_study(tmp_path_factory.mktemp("development"), synthetic_preprocessed)
    run_development_study(paths)
    return paths


@pytest.fixture(scope="module")
def preprocessed_workspace(
    tmp_path_factory: pytest.TempPathFactory, synthetic_preprocessed: Paths
) -> Paths:
    return clone_study(tmp_path_factory.mktemp("workspace"), synthetic_preprocessed)


@pytest.fixture
def in_preprocessed_workspace(
    tmp_path: Path, synthetic_preprocessed: Paths, monkeypatch: pytest.MonkeyPatch
) -> Paths:
    paths = clone_study(tmp_path, synthetic_preprocessed)
    monkeypatch.chdir(paths.root)
    return paths


@pytest.fixture(scope="session", autouse=True)
def real_evidence_stays_untouched() -> Iterator[None]:
    before = snapshot_evidence(REPO_ROOT)
    yield
    after = snapshot_evidence(REPO_ROOT)
    created = sorted(set(after) - set(before))
    removed = sorted(set(before) - set(after))
    changed = sorted(name for name in set(before) & set(after) if before[name] != after[name])
    assert not (created), (
        f"tests modified real evidence: created={created[:10]} removed={removed[:10]} "
        f"changed={changed[:10]}"
    )
    assert not (removed), (
        f"tests modified real evidence: created={created[:10]} removed={removed[:10]} "
        f"changed={changed[:10]}"
    )
    assert not (changed), (
        f"tests modified real evidence: created={created[:10]} removed={removed[:10]} "
        f"changed={changed[:10]}"
    )
