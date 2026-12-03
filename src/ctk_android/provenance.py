import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path
from uuid import uuid4

from pydantic import ValidationError

from ctk_android import logs
from ctk_android.data.cache import fingerprint_file, fingerprint_model, read_record, write_record
from ctk_android.enums import (
    Artifact,
    CommandTimeout,
    DetailMessage,
    EnvironmentVariable,
    ErrorMessage,
    FailureReason,
    GitArgument,
    LogEvent,
    LogField,
    RunStatus,
    Separator,
    SourceFile,
    TextEncoding,
    UvArgument,
    WorkspaceDirectory,
)
from ctk_android.paths import Paths
from ctk_android.types import (
    AllowPythonCache,
    Clean,
    CtkError,
    Directory,
    File,
    Fingerprint,
    GitArguments,
    GitOutput,
    Message,
    Reusable,
    RunKey,
    RunManifest,
    RunSourceSnapshot,
    SnapshotFile,
    SnapshotInventory,
    WorkingSourceFile,
    WorkspaceSnapshot,
)


def _git(paths: Paths, arguments: GitArguments) -> GitOutput:
    completed = subprocess.run(
        [GitArgument.GIT, GitArgument.DIRECTORY, f"{paths.root}", *arguments],
        capture_output=True,
        text=True,
        check=False,
    )
    return GitOutput(completed.stdout.strip())


def git_revision(paths: Paths) -> Message:
    top = _git(paths, [GitArgument.REV_PARSE, GitArgument.SHOW_TOPLEVEL])
    if not top or Path(top).resolve() != paths.root.resolve():
        return DetailMessage.NOT_A_CHECKOUT
    return _git(paths, [GitArgument.REV_PARSE, GitArgument.HEAD]) or DetailMessage.NOT_A_CHECKOUT


@logs.step
def sources_are_clean(paths: Paths) -> Clean:
    if git_revision(paths) == DetailMessage.NOT_A_CHECKOUT:
        return False
    tracked = [
        WorkspaceDirectory.SOURCE,
        WorkspaceDirectory.CONFIGS,
        SourceFile.PROJECT_MARKER,
        SourceFile.LOCKFILE,
    ]
    completed = subprocess.run(
        [
            GitArgument.GIT,
            GitArgument.DIRECTORY,
            f"{paths.root}",
            GitArgument.STATUS,
            GitArgument.PORCELAIN,
            GitArgument.PATHSPEC,
            *tracked,
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    return completed.returncode == 0 and not completed.stdout.strip()


def working_source_digest(paths: Paths) -> Fingerprint:
    files = paths.working_source_files()
    if not paths.working_source_complete(files):
        raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.CAMPAIGN_SOURCE_INCOMPLETE)
    inventory = [
        (file.relative_to(paths.root).as_posix(), fingerprint_file(file)) for file in files
    ]
    return hashlib.sha256(json.dumps(inventory).encode()).hexdigest()


def _snapshot_scopes() -> tuple[Message, ...]:
    return (
        WorkspaceDirectory.SOURCE,
        WorkspaceDirectory.CONFIGS,
        WorkspaceDirectory.TESTS,
        WorkspaceDirectory.TYPINGS,
        WorkspaceDirectory.QUALITY,
        SourceFile.PROJECT_MARKER,
        SourceFile.LOCKFILE,
        SourceFile.PYTHON_VERSION,
        SourceFile.GITIGNORE,
        SourceFile.README,
        SourceFile.LICENSE,
        SourceFile.CITATION,
    )


def _snapshot_git(paths: Paths, arguments: GitArguments) -> GitOutput:
    result = subprocess.run(
        [GitArgument.GIT, GitArgument.DIRECTORY, f"{paths.root}", *arguments],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise CtkError(
            FailureReason.SOURCE_STATE, ErrorMessage.SNAPSHOT_GIT_FAILED.format(path=paths.root)
        )
    return GitOutput(result.stdout)


def _checkout_files(paths: Paths) -> tuple[File, ...]:
    listing = _snapshot_git(
        paths,
        [
            GitArgument.LS_FILES,
            GitArgument.CACHED,
            GitArgument.OTHERS,
            GitArgument.EXCLUDE_STANDARD,
            GitArgument.NULL,
            GitArgument.PATHSPEC,
            *_snapshot_scopes(),
        ],
    )
    files = tuple(sorted(paths.root / name for name in listing.split(Separator.NULL) if name))
    if (
        not paths.working_source_complete(paths.working_source_files())
        or not set(paths.working_source_files()) <= set(files)
        or any(not file.is_file() or file.is_symlink() for file in files)
        or _snapshot_files(paths.root, allow_python_cache=True) != files
    ):
        raise CtkError(
            FailureReason.SOURCE_STATE, ErrorMessage.SNAPSHOT_INVALID.format(path=paths.root)
        )
    return files


def _directory_files(path: Directory, allow_python_cache: AllowPythonCache) -> list[File]:
    files: list[File] = []
    for item in path.rglob(SourceFile.EVERY_FILE):
        cached = WorkspaceDirectory.PYTHON_CACHE in item.relative_to(path).parts
        if cached and allow_python_cache:
            continue
        if cached or item.is_symlink():
            raise CtkError(
                FailureReason.SOURCE_STATE, ErrorMessage.SNAPSHOT_INVALID.format(path=item)
            )
        if item.is_file():
            files.append(item)
    return files


def _snapshot_files(root: Directory, allow_python_cache: AllowPythonCache) -> tuple[File, ...]:
    files: list[File] = []
    for scope in _snapshot_scopes():
        path = root / scope
        if path.is_symlink():
            raise CtkError(
                FailureReason.SOURCE_STATE, ErrorMessage.SNAPSHOT_INVALID.format(path=path)
            )
        if path.is_dir():
            files.extend(_directory_files(path, allow_python_cache))
        elif path.is_file():
            files.append(path)
    return tuple(sorted(files))


def _snapshot_entries(root: Directory, files: tuple[File, ...]) -> tuple[SnapshotFile, ...]:
    return tuple(
        SnapshotFile(
            name=file.relative_to(root).as_posix(),
            digest=fingerprint_file(file),
            mode=stat.S_IMODE(file.stat().st_mode),
        )
        for file in files
    )


@logs.step
def verify_workspace_snapshot(paths: Paths) -> WorkspaceSnapshot:
    try:
        manifest = paths.root / SourceFile.SNAPSHOT_MANIFEST
        if manifest.is_symlink() or paths.root.is_symlink():
            raise CtkError(
                FailureReason.SOURCE_STATE, ErrorMessage.SNAPSHOT_INVALID.format(path=paths.root)
            )
        snapshot = read_record(manifest, WorkspaceSnapshot)
        allowed_root = {
            *_snapshot_scopes(),
            SourceFile.SNAPSHOT_MANIFEST,
            WorkspaceDirectory.DATA,
            WorkspaceDirectory.OUTPUTS,
            WorkspaceDirectory.RESULTS,
            WorkspaceDirectory.VENV,
        }
        files = _snapshot_files(paths.root, allow_python_cache=False)
        if (
            snapshot.digest != fingerprint_model(snapshot.inventory)
            or paths.root.name != snapshot.digest
            or any(item.name not in allowed_root for item in paths.root.iterdir())
            or (paths.root / WorkspaceDirectory.VENV).is_symlink()
            or not paths.working_source_complete(paths.working_source_files())
            or _snapshot_entries(paths.root, files) != snapshot.inventory.files
        ):
            raise CtkError(
                FailureReason.SOURCE_STATE, ErrorMessage.SNAPSHOT_INVALID.format(path=paths.root)
            )
        return snapshot
    except (OSError, ValidationError) as error:
        raise CtkError(
            FailureReason.SOURCE_STATE, ErrorMessage.SNAPSHOT_INVALID.format(path=paths.root)
        ) from error


@logs.step
def verify_executing_snapshot(paths: Paths) -> WorkspaceSnapshot:
    snapshot = verify_workspace_snapshot(paths)
    source_root = (paths.root / WorkspaceDirectory.SOURCE).resolve()
    package = SourceFile.PACKAGE_NAME
    loaded = [
        module
        for name, module in tuple(sys.modules.items())
        if name == package or name.startswith(f"{package}{Separator.DOT}")
    ]
    if (
        git_revision(paths) != DetailMessage.NOT_A_CHECKOUT
        or not sys.dont_write_bytecode
        or not loaded
        or any(
            not isinstance(module_file := getattr(module, SourceFile.MODULE_FILE, None), str)
            or not Path(module_file).resolve().is_relative_to(source_root)
            for module in loaded
        )
    ):
        raise CtkError(
            FailureReason.SOURCE_STATE, ErrorMessage.SNAPSHOT_INVALID.format(path=paths.root)
        )
    return snapshot


def executing_snapshot_digest(paths: Paths) -> Fingerprint | None:
    manifest = paths.root / SourceFile.SNAPSHOT_MANIFEST
    if manifest.is_file() or manifest.is_symlink():
        return verify_executing_snapshot(paths).digest
    if paths.is_snapshot_workspace():
        raise CtkError(
            FailureReason.SOURCE_STATE, ErrorMessage.SNAPSHOT_INVALID.format(path=manifest)
        )
    return None


@logs.step
def verify_snapshot_environment(paths: Paths) -> None:
    environment_path = paths.root / WorkspaceDirectory.VENV
    python_version = paths.root / SourceFile.PYTHON_VERSION
    try:
        expected_version = python_version.read_text(encoding=TextEncoding.UTF8).strip()
    except OSError as error:
        raise CtkError(
            FailureReason.SOURCE_STATE,
            ErrorMessage.SNAPSHOT_ENVIRONMENT.format(path=environment_path),
        ) from error
    actual_version = f"{sys.version_info.major}{Separator.DOT}{sys.version_info.minor}"
    if (
        environment_path.is_symlink()
        or not environment_path.is_dir()
        or any(
            os.environ.get(name)
            for name in (EnvironmentVariable.PYTHONPATH, EnvironmentVariable.PYTHONHOME)
        )
        or Directory(sys.prefix).resolve() != environment_path.resolve()
        or actual_version != expected_version
    ):
        raise CtkError(
            FailureReason.SOURCE_STATE,
            ErrorMessage.SNAPSHOT_ENVIRONMENT.format(path=environment_path),
        )
    environment = dict(os.environ)
    environment.pop(EnvironmentVariable.UV_PROJECT_ENVIRONMENT, None)
    try:
        result = subprocess.run(
            [
                UvArgument.UV,
                UvArgument.SYNC,
                UvArgument.LOCKED,
                UvArgument.CHECK,
                UvArgument.OFFLINE,
                UvArgument.NO_CONFIG,
            ],
            cwd=paths.root,
            env=environment,
            capture_output=True,
            check=False,
            timeout=CommandTimeout.ENVIRONMENT_CHECK,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise CtkError(
            FailureReason.SOURCE_STATE,
            ErrorMessage.SNAPSHOT_ENVIRONMENT.format(path=environment_path),
        ) from error
    if result.returncode:
        raise CtkError(
            FailureReason.SOURCE_STATE,
            ErrorMessage.SNAPSHOT_ENVIRONMENT.format(path=environment_path),
        )


@logs.step
def create_workspace_snapshot(paths: Paths) -> Directory:
    if git_revision(paths) == DetailMessage.NOT_A_CHECKOUT:
        raise CtkError(
            FailureReason.SOURCE_STATE, ErrorMessage.SNAPSHOT_GIT_FAILED.format(path=paths.root)
        )
    files = _checkout_files(paths)
    status = _snapshot_git(
        paths,
        [GitArgument.STATUS, GitArgument.PORCELAIN, GitArgument.NULL, GitArgument.ALL_UNTRACKED],
    )
    inventory = SnapshotInventory(
        revision=git_revision(paths),
        branch=_snapshot_git(paths, [GitArgument.BRANCH, GitArgument.SHOW_CURRENT]).strip()
        or GitArgument.HEAD,
        git_status=status,
        files=_snapshot_entries(paths.root, files),
    )
    snapshot = WorkspaceSnapshot(digest=fingerprint_model(inventory), inventory=inventory)
    parent = paths.root.parent / WorkspaceDirectory.SNAPSHOTS
    if parent.is_symlink():
        raise CtkError(
            FailureReason.SOURCE_STATE, ErrorMessage.SNAPSHOT_INVALID.format(path=parent)
        )
    parent.mkdir(parents=True, exist_ok=True)
    target = parent / snapshot.digest
    if target.exists():
        if verify_workspace_snapshot(Paths(target)) != snapshot:
            raise CtkError(
                FailureReason.SOURCE_STATE, ErrorMessage.SNAPSHOT_EXISTS.format(path=target)
            )
        return target
    with tempfile.TemporaryDirectory(dir=parent) as temporary:
        staging = Directory(temporary) / snapshot.digest
        staging.mkdir()
        for source in files:
            destination = staging / source.relative_to(paths.root)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
        write_record(staging / SourceFile.SNAPSHOT_MANIFEST, snapshot)
        if (
            _checkout_files(paths) != files
            or _snapshot_entries(paths.root, files) != inventory.files
            or _snapshot_git(
                paths,
                [
                    GitArgument.STATUS,
                    GitArgument.PORCELAIN,
                    GitArgument.NULL,
                    GitArgument.ALL_UNTRACKED,
                ],
            )
            != status
            or git_revision(paths) != inventory.revision
            or (
                _snapshot_git(paths, [GitArgument.BRANCH, GitArgument.SHOW_CURRENT]).strip()
                or GitArgument.HEAD
            )
            != inventory.branch
        ):
            raise CtkError(FailureReason.SOURCE_STATE, ErrorMessage.CAMPAIGN_SOURCE_CHANGED)
        verify_workspace_snapshot(Paths(staging))
        staging.rename(target)
    return target


@logs.step
def capture_run_sources(paths: Paths, key: RunKey) -> RunSourceSnapshot | None:
    sources = paths.working_source_files()
    if not paths.working_source_complete(sources):
        return None
    name = uuid4().hex
    inventory: list[WorkingSourceFile] = []
    for source in sources:
        digest = fingerprint_file(source)
        target = paths.run_source_snapshot_file(key, name, source)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        if fingerprint_file(source) != digest or fingerprint_file(target) != digest:
            raise CtkError(
                FailureReason.SOURCE_STATE,
                ErrorMessage.SOURCE_CHANGED_DURING_SNAPSHOT.format(path=source),
            )
        inventory.append(
            WorkingSourceFile(name=source.relative_to(paths.root).as_posix(), digest=digest)
        )
    snapshot = RunSourceSnapshot(name=name, source_files=tuple(inventory))
    validate_run_sources(paths, key, snapshot)
    return snapshot


@logs.step
def validate_run_sources(paths: Paths, key: RunKey, snapshot: RunSourceSnapshot | None) -> None:
    if snapshot is None:
        return
    sources = paths.working_source_files()
    names = tuple(source.relative_to(paths.root).as_posix() for source in sources)
    if names != tuple(item.name for item in snapshot.source_files):
        raise CtkError(
            FailureReason.SOURCE_STATE,
            ErrorMessage.SOURCE_CHANGED_DURING_SNAPSHOT.format(path=paths.root),
        )
    for source, item in zip(sources, snapshot.source_files, strict=True):
        target = paths.run_source_snapshot_file(key, snapshot.name, source)
        if fingerprint_file(source) != item.digest or fingerprint_file(target) != item.digest:
            raise CtkError(
                FailureReason.SOURCE_STATE,
                ErrorMessage.SOURCE_CHANGED_DURING_SNAPSHOT.format(path=source),
            )


def run_sources_match(paths: Paths, key: RunKey) -> Reusable:
    try:
        manifest = read_record(paths.run_file(key, Artifact.MANIFEST), RunManifest)
        if manifest.key != key or manifest.status is not RunStatus.COMPLETED:
            return False
        if manifest.execution is None or manifest.execution.source_snapshot is None:
            return False
        validate_run_sources(paths, key, manifest.execution.source_snapshot)
    except (CtkError, OSError, ValidationError) as error:
        logs.warning(
            LogEvent.CHECK_REJECTED,
            {
                LogField.EXPERIMENT: key.experiment,
                LogField.SEED: key.seed,
                LogField.ERROR: f"{error}",
            },
        )
        return False
    return True
