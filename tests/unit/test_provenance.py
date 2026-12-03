from pathlib import Path

import pytest

from ctk_android import provenance
from ctk_android.paths import Paths
from ctk_android.provenance import sources_are_clean
from tests.architecture.source_index import REPO_ROOT

PATHS = Paths(REPO_ROOT)


def test_source_cleanliness_is_reported_as_a_flag() -> None:
    assert isinstance(sources_are_clean(PATHS), bool)


def test_missing_checkout_is_not_reported_as_clean(tmp_path: Path) -> None:
    assert not sources_are_clean(Paths(tmp_path))


def test_nested_workspace_does_not_inherit_parent_checkout_provenance(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from ctk_android.enums import DetailMessage

    nested = tmp_path / "nested"
    nested.mkdir()
    monkeypatch.setattr(provenance, "_git", lambda _paths, _arguments: str(tmp_path))
    assert provenance.git_revision(Paths(nested)) == DetailMessage.NOT_A_CHECKOUT
    assert not sources_are_clean(Paths(nested))


def test_shared_test_workspace_includes_source_snapshot_inputs(
    tmp_path: Path, synthetic_preprocessed: Paths
) -> None:
    from tests.synthetic_workspace import clone_study

    paths = clone_study(tmp_path, synthetic_preprocessed)
    assert paths.working_source_complete(paths.working_source_files())


def test_failed_git_status_is_not_reported_as_clean(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    import subprocess

    monkeypatch.setattr(provenance, "git_revision", lambda _paths: "a" * 40)
    monkeypatch.setattr(
        provenance.subprocess,
        "run",
        lambda *_args, **_kwargs: subprocess.CompletedProcess([], 1, stdout="", stderr="error"),
    )
    assert not sources_are_clean(Paths(tmp_path))


def test_lockfile_is_included_in_cleanliness_check(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    import subprocess

    monkeypatch.setattr(provenance, "git_revision", lambda _paths: "a" * 40)
    calls: list[list[str]] = []

    def fake_run(arguments: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        calls.append(arguments)
        return subprocess.CompletedProcess(arguments, 0, stdout="", stderr="")

    monkeypatch.setattr(provenance.subprocess, "run", fake_run)
    assert sources_are_clean(Paths(tmp_path))
    assert "uv.lock" in calls[0]


def test_run_source_snapshot_is_verified_and_detects_changes(tmp_path: Path) -> None:
    from ctk_android.enums import ConfigFile, ExecutionMode, ExperimentName
    from ctk_android.types import CtkError, RandomSeed, RunKey

    paths = Paths(tmp_path)
    (tmp_path / "src").mkdir()
    source = tmp_path / "src" / "module.py"
    source.write_text("VALUE = 1\n", encoding="utf-8")
    (tmp_path / "configs").mkdir()
    for name in ConfigFile:
        paths.config_file(name).write_text("value: 1\n", encoding="utf-8")
    (tmp_path / "pyproject.toml").write_text("[project]\n", encoding="utf-8")
    (tmp_path / "uv.lock").write_text("version = 1\n", encoding="utf-8")
    key = RunKey(
        mode=ExecutionMode.SMOKE, experiment=ExperimentName.END_TO_END, seed=RandomSeed(0), salt=0
    )
    snapshot = provenance.capture_run_sources(paths, key)
    assert snapshot is not None
    assert (
        paths.run_source_snapshot_file(key, snapshot.name, source).read_text(encoding="utf-8")
        == "VALUE = 1\n"
    )
    provenance.validate_run_sources(paths, key, snapshot)
    source.write_text("VALUE = 2\n", encoding="utf-8")
    with pytest.raises(CtkError, match="source changed"):
        provenance.validate_run_sources(paths, key, snapshot)


def test_run_source_snapshot_records_unavailable_for_incomplete_workspace(tmp_path: Path) -> None:
    from ctk_android.enums import ExecutionMode, ExperimentName
    from ctk_android.types import RandomSeed, RunKey

    key = RunKey(
        mode=ExecutionMode.SMOKE, experiment=ExperimentName.END_TO_END, seed=RandomSeed(0), salt=0
    )
    assert provenance.capture_run_sources(Paths(tmp_path), key) is None


def test_working_source_digest_tracks_untracked_modules_and_configuration(tmp_path: Path) -> None:
    from ctk_android.enums import ConfigFile

    paths = Paths(tmp_path)
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("value = 1\n", encoding="utf-8")
    (tmp_path / "configs").mkdir()
    for name in ConfigFile:
        paths.config_file(name).write_text("value: 1\n", encoding="utf-8")
    (tmp_path / "pyproject.toml").write_text("[project]\n", encoding="utf-8")
    (tmp_path / "uv.lock").write_text("version = 1\n", encoding="utf-8")
    initial = provenance.working_source_digest(paths)
    assert provenance.working_source_digest(paths) == initial
    module = tmp_path / "src" / "new_module.py"
    module.write_text("value = 2\n", encoding="utf-8")
    assert provenance.working_source_digest(paths) != initial
    module.unlink()
    assert provenance.working_source_digest(paths) == initial
    paths.config_file(next(iter(ConfigFile))).write_text("value: 2\n", encoding="utf-8")
    assert provenance.working_source_digest(paths) != initial


def test_workspace_snapshot_captures_dirty_and_untracked_sources_and_detects_mutation(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    import subprocess
    import sys

    from ctk_android.enums import ConfigFile, DetailMessage
    from ctk_android.types import CtkError

    root = tmp_path / "checkout"
    root.mkdir()
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    source = root / "src" / "module.py"
    source.parent.mkdir()
    source.write_text("value = 1\n", encoding="utf-8")
    (root / "configs").mkdir()
    paths = Paths(root)
    for name in ConfigFile:
        paths.config_file(name).write_text("value: 1\n", encoding="utf-8")
    (root / "pyproject.toml").write_text("[project]\n", encoding="utf-8")
    (root / "uv.lock").write_text("version = 1\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(root), "add", "src/module.py"], check=True)
    source.write_text("value = 2\n", encoding="utf-8")
    source.chmod(0o755)
    untracked = root / "src" / "new_module.py"
    untracked.write_text("value = 3\n", encoding="utf-8")
    monkeypatch.setattr(provenance, "git_revision", lambda _: "a" * 40)
    first = provenance.create_workspace_snapshot(paths)
    second = provenance.create_workspace_snapshot(paths)
    assert first == second
    manifest = provenance.verify_workspace_snapshot(Paths(first))
    assert manifest.inventory.revision == "a" * 40
    assert (first / "src/module.py").read_text(encoding="utf-8") == "value = 2\n"
    assert (first / "src/module.py").stat().st_mode & 0o777 == 0o755
    assert (first / "src/new_module.py").read_text(encoding="utf-8") == "value = 3\n"
    assert "src/module.py" in manifest.inventory.git_status
    assert "src/new_module.py" in manifest.inventory.git_status
    monkeypatch.setattr(provenance, "git_revision", lambda _: DetailMessage.NOT_A_CHECKOUT)
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    with pytest.raises(CtkError, match="snapshot"):
        provenance.verify_executing_snapshot(Paths(first))
    (first / "src/new_module.py").write_text("value = 4\n", encoding="utf-8")
    with pytest.raises(CtkError, match="snapshot"):
        provenance.verify_workspace_snapshot(Paths(first))


def test_workspace_snapshot_rejects_missing_or_extra_sources(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    import subprocess

    from ctk_android.enums import ConfigFile
    from ctk_android.types import CtkError

    root = tmp_path / "checkout"
    root.mkdir()
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    (root / "src").mkdir()
    (root / "src" / "module.py").write_text("value = 1\n", encoding="utf-8")
    (root / "configs").mkdir()
    paths = Paths(root)
    for name in ConfigFile:
        paths.config_file(name).write_text("value: 1\n", encoding="utf-8")
    (root / "pyproject.toml").write_text("[project]\n", encoding="utf-8")
    (root / "uv.lock").write_text("version = 1\n", encoding="utf-8")
    monkeypatch.setattr(provenance, "git_revision", lambda _: "a" * 40)
    snapshot = provenance.create_workspace_snapshot(paths)
    extra = snapshot / "src" / "unexpected.py"
    extra.write_text("value = 2\n", encoding="utf-8")
    with pytest.raises(CtkError, match="snapshot"):
        provenance.verify_workspace_snapshot(Paths(snapshot))
    extra.unlink()
    startup = snapshot / "sitecustomize.py"
    startup.write_text("value = 2\n", encoding="utf-8")
    with pytest.raises(CtkError, match="snapshot"):
        provenance.verify_workspace_snapshot(Paths(snapshot))
    startup.unlink()
    foreign_environment = tmp_path / "foreign-environment"
    foreign_environment.mkdir()
    environment_link = snapshot / ".venv"
    environment_link.symlink_to(foreign_environment, target_is_directory=True)
    with pytest.raises(CtkError, match="snapshot"):
        provenance.verify_workspace_snapshot(Paths(snapshot))
    environment_link.unlink()
    cache = snapshot / "src" / "__pycache__"
    cache.mkdir()
    (cache / "module.pyc").write_bytes(b"untrusted bytecode")
    with pytest.raises(CtkError, match="snapshot"):
        provenance.verify_workspace_snapshot(Paths(snapshot))
    (cache / "module.pyc").unlink()
    cache.rmdir()
    (snapshot / "src" / "module.py").unlink()
    with pytest.raises(CtkError, match="snapshot"):
        provenance.verify_workspace_snapshot(Paths(snapshot))


def test_snapshot_environment_rejects_external_python_paths_and_linked_environment(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    import subprocess
    import sys

    from ctk_android.types import CtkError

    paths = Paths(tmp_path)
    environment = tmp_path / ".venv"
    environment.mkdir()
    (tmp_path / ".python-version").write_text(
        f"{sys.version_info.major}.{sys.version_info.minor}\n", encoding="utf-8"
    )
    monkeypatch.setattr(sys, "prefix", str(environment))
    monkeypatch.delenv("PYTHONPATH", raising=False)
    monkeypatch.delenv("PYTHONHOME", raising=False)
    monkeypatch.setattr(
        provenance.subprocess,
        "run",
        lambda *_args, **_kwargs: subprocess.CompletedProcess([], 0),
    )
    provenance.verify_snapshot_environment(paths)
    monkeypatch.setenv("PYTHONPATH", str(tmp_path / "outside"))
    with pytest.raises(CtkError, match="snapshot environment"):
        provenance.verify_snapshot_environment(paths)
    monkeypatch.delenv("PYTHONPATH")
    monkeypatch.setenv("PYTHONHOME", str(tmp_path / "outside"))
    with pytest.raises(CtkError, match="snapshot environment"):
        provenance.verify_snapshot_environment(paths)
    monkeypatch.delenv("PYTHONHOME")
    environment.rmdir()
    foreign_environment = tmp_path / "outside"
    foreign_environment.mkdir()
    environment.symlink_to(foreign_environment, target_is_directory=True)
    monkeypatch.setattr(sys, "prefix", str(foreign_environment))
    with pytest.raises(CtkError, match="snapshot environment"):
        provenance.verify_snapshot_environment(paths)


def test_reuse_requires_an_exact_source_snapshot(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from ctk_android.enums import ExecutionMode, ExperimentName, RunStatus
    from ctk_android.types import (
        ExecutionRecord,
        RandomSeed,
        RunKey,
        RunManifest,
        RunSourceSnapshot,
    )

    key = RunKey(
        mode=ExecutionMode.SMOKE, experiment=ExperimentName.END_TO_END, seed=RandomSeed(0), salt=0
    )
    paths = Paths(tmp_path)
    legacy = RunManifest.model_construct(key=key, status=RunStatus.COMPLETED, execution=None)
    without_snapshot = legacy.model_copy(
        update={"execution": ExecutionRecord.model_construct(source_snapshot=None)}
    )
    snapshot = RunSourceSnapshot(name="snapshot", source_files=())
    with_snapshot = legacy.model_copy(
        update={"execution": ExecutionRecord.model_construct(source_snapshot=snapshot)}
    )
    recorded = [legacy, without_snapshot, with_snapshot]
    monkeypatch.setattr(provenance, "read_record", lambda *_args: recorded.pop(0))
    verified: list[RunSourceSnapshot | None] = []
    monkeypatch.setattr(
        provenance, "validate_run_sources", lambda _paths, _key, saved: verified.append(saved)
    )

    assert not provenance.run_sources_match(paths, key)
    assert not provenance.run_sources_match(paths, key)
    assert provenance.run_sources_match(paths, key)
    assert verified == [snapshot]
