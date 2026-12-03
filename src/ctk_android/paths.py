import stat
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from typing import Self

from filelock import FileLock, Timeout

from ctk_android.enums import (
    Artifact,
    CliCommand,
    ConfigFile,
    DatasetName,
    EligibilityProfile,
    ErrorMessage,
    EvidenceFigure,
    ExecutionMode,
    ExperimentName,
    FailureReason,
    FamilySetName,
    FileSuffix,
    FormatSpec,
    Grouping,
    LamdaRelease,
    NameFragment,
    PartitionSelection,
    ReportFigure,
    ReportTable,
    Representation,
    ResultsDirectory,
    ResultsFile,
    SourceFile,
    Stage,
    WorkspaceDirectory,
)
from ctk_android.types import (
    ArmKey,
    CtkError,
    DeviceId,
    Directory,
    EntryName,
    File,
    LamdaReleaseFiles,
    PartitionKey,
    Passed,
    RandomSeed,
    RunKey,
    Salt,
    SourceSnapshotComplete,
)


def _run_name(seed: RandomSeed, salt: Salt) -> EntryName:
    name = f"{NameFragment.SEED}{format(seed, FormatSpec.THREE_DIGITS)}"
    return f"{name}{NameFragment.SALT}{salt}" if salt else name


def chronological_pair(experiment: ExperimentName) -> ExperimentName | None:
    if experiment is ExperimentName.TEMPORAL_REFERENCE:
        return ExperimentName.TEMPORAL_PERMISSIONS
    if experiment is ExperimentName.TEMPORAL_WIDE_REFERENCE:
        return ExperimentName.TEMPORAL_WIDE
    return None


def is_chronological(experiment: ExperimentName) -> Passed:
    return experiment in (ExperimentName.TEMPORAL_PERMISSIONS, ExperimentName.TEMPORAL_WIDE)


def is_temporal(experiment: ExperimentName) -> Passed:
    return is_chronological(experiment) or chronological_pair(experiment) is not None


def _isolated_entry(item: File, device: DeviceId) -> Passed:
    info = item.lstat()
    is_regular = stat.S_ISREG(info.st_mode)
    return (
        (stat.S_ISDIR(info.st_mode) or is_regular)
        and info.st_dev == device
        and not (is_regular and info.st_nlink != 1)
    )


class Paths:
    def __init__(self, root: Directory) -> None:
        self.root = root

    @classmethod
    def discover(cls, start: Directory) -> Self:
        for candidate in (start, *start.parents):
            if (candidate / SourceFile.PROJECT_MARKER).is_file():
                return cls(candidate)
        raise FileNotFoundError(
            ErrorMessage.NO_PROJECT_ROOT.format(marker=SourceFile.PROJECT_MARKER, start=start)
        )

    def working_source_files(self) -> list[File]:
        return sorted(
            [
                *(self.root / WorkspaceDirectory.SOURCE).rglob(SourceFile.PYTHON_GLOB),
                *(self.root / WorkspaceDirectory.CONFIGS).glob(SourceFile.YAML_GLOB),
                self.root / SourceFile.PROJECT_MARKER,
                self.root / SourceFile.LOCKFILE,
            ]
        )

    def working_source_complete(self, sources: list[File]) -> SourceSnapshotComplete:
        source_dir = self.root / WorkspaceDirectory.SOURCE
        config_dir = self.root / WorkspaceDirectory.CONFIGS
        return (
            source_dir.is_dir()
            and config_dir.is_dir()
            and any(source_dir.rglob(SourceFile.PYTHON_GLOB))
            and all((config_dir / name).is_file() for name in ConfigFile)
            and all(source.is_file() for source in sources)
        )

    def working_directory(self, name: EntryName) -> Directory:
        return self.outputs / WorkspaceDirectory.PROVISIONAL / name

    def working_file(self, directory: Directory, artifact: Artifact) -> File:
        return directory / artifact

    def working_source_file(self, directory: Directory, source: File) -> File:
        return directory / WorkspaceDirectory.SOURCE_SNAPSHOT / source.relative_to(self.root)

    def config_file(self, name: ConfigFile) -> File:
        return self.root / WorkspaceDirectory.CONFIGS / name

    def raw_data(self, dataset: DatasetName) -> Directory:
        return self.root / WorkspaceDirectory.DATA / dataset / WorkspaceDirectory.RAW

    def lamda_release_files(self, release: LamdaRelease) -> LamdaReleaseFiles:
        release_dir = self.raw_data(DatasetName.LAMDA) / release
        return [
            *sorted(release_dir.glob(SourceFile.LAMDA_PARQUET_GLOB)),
            release_dir / SourceFile.LAMDA_FEATURE_MAPPING,
        ]

    def androzoo_archive(self) -> File:
        return self.raw_data(DatasetName.ANDROZOO) / SourceFile.ANDROZOO_ARCHIVE

    @property
    def outputs(self) -> Directory:
        return self.root / WorkspaceDirectory.OUTPUTS

    def training_lock_file(self) -> File:
        return self.outputs / Artifact.TRAINING_LOCK

    def validate_snapshot_output_isolation(self) -> None:
        for name in (WorkspaceDirectory.OUTPUTS, WorkspaceDirectory.RESULTS):
            directory = self.root / name
            if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
                raise CtkError(
                    FailureReason.SOURCE_STATE, ErrorMessage.SNAPSHOT_INVALID.format(path=directory)
                )
            if directory.is_dir():
                device = directory.stat().st_dev
                for item in directory.rglob(SourceFile.EVERY_FILE):
                    if not _isolated_entry(item, device):
                        raise CtkError(
                            FailureReason.SOURCE_STATE,
                            ErrorMessage.SNAPSHOT_INVALID.format(path=item),
                        )

    def is_snapshot_workspace(self) -> Passed:
        marker = self.root / SourceFile.SNAPSHOT_MANIFEST
        return (
            self.root.parent.name == WorkspaceDirectory.SNAPSHOTS
            or marker.exists()
            or marker.is_symlink()
        )

    def prepare_snapshot_workspace(self) -> None:
        marker = self.root / SourceFile.SNAPSHOT_MANIFEST
        if marker.is_symlink() or not marker.is_file():
            raise CtkError(
                FailureReason.SOURCE_STATE, ErrorMessage.SNAPSHOT_INVALID.format(path=marker)
            )
        self.validate_snapshot_output_isolation()

    @contextmanager
    def run_lock(self, key: RunKey) -> Generator[None, None, None]:
        if self.is_snapshot_workspace():
            self.prepare_snapshot_workspace()
        lock_file = self.run_file(key, Artifact.RUN_LOCK)
        lock_file.parent.mkdir(parents=True, exist_ok=True)
        lock = FileLock(lock_file, timeout=0)
        try:
            lock.acquire()
        except Timeout as error:
            raise CtkError(
                FailureReason.RUN_BUSY, ErrorMessage.RUN_ALREADY_ACTIVE.format(path=lock_file)
            ) from error
        try:
            yield
        finally:
            lock.release()

    @contextmanager
    def workspace_lock(self) -> Generator[None, None, None]:
        if self.is_snapshot_workspace():
            self.prepare_snapshot_workspace()
        lock_file = self.training_lock_file()
        lock_file.parent.mkdir(parents=True, exist_ok=True)
        lock = FileLock(lock_file, timeout=0)
        try:
            lock.acquire()
        except Timeout as error:
            raise CtkError(
                FailureReason.RUN_BUSY, ErrorMessage.RUN_ALREADY_ACTIVE.format(path=lock_file)
            ) from error
        try:
            yield
        finally:
            lock.release()

    @property
    def preprocessing(self) -> Directory:
        return self.outputs / WorkspaceDirectory.PREPROCESSING

    def provenance_file(self, directory: Directory) -> File:
        return directory / Artifact.PROVENANCE

    def audit_file(self, directory: Directory) -> File:
        return directory / Artifact.AUDIT

    def source_dir(self, dataset: DatasetName) -> Directory:
        return self.preprocessing / Stage.SOURCE_AUDIT / dataset

    def source_file(self, dataset: DatasetName, artifact: Artifact) -> File:
        return self.source_dir(dataset) / artifact

    @property
    def linkage_dir(self) -> Directory:
        return self.preprocessing / Stage.SOURCE_AUDIT / WorkspaceDirectory.LINKAGE

    def linkage_file(self, artifact: Artifact) -> File:
        return self.linkage_dir / artifact

    def stage_dir(self, stage: Stage) -> Directory:
        return self.preprocessing / stage

    def stage_file(self, stage: Stage, artifact: Artifact) -> File:
        return self.stage_dir(stage) / artifact

    def cache_file(self, artifact: Artifact) -> File:
        return self.preprocessing / WorkspaceDirectory.CACHE / artifact

    def family_set_file(self, family_set: FamilySetName) -> File:
        return self.stage_dir(Stage.FAMILIES) / f"{family_set}{FileSuffix.FAMILY_SET}"

    def partition_dir(self, key: PartitionKey) -> Directory:
        name = _run_name(key.seed, key.salt)
        if key.grouping is not Grouping.COMPONENT:
            name += f"{NameFragment.SEPARATOR}{key.grouping}"
        if key.profile is not EligibilityProfile.PRIMARY:
            name += f"{NameFragment.SEPARATOR}{key.profile}"
        if key.selection is not PartitionSelection.ELIGIBILITY_MAXIMUM:
            name += f"{NameFragment.SEPARATOR}{key.selection}"
        return self.stage_dir(Stage.PARTITIONS) / name

    def partition_file(self, key: PartitionKey, artifact: Artifact) -> File:
        return self.partition_dir(key) / artifact

    @property
    def representation_dir(self) -> Directory:
        return self.stage_dir(Stage.REPRESENTATION)

    def representation_file(self, artifact: Artifact) -> File:
        return self.representation_dir / artifact

    def representation_partition_dir(self, key: PartitionKey) -> Directory:
        return self.representation_dir / Stage.PARTITIONS / _run_name(key.seed, key.salt)

    def representation_partition_file(self, key: PartitionKey, artifact: Artifact) -> File:
        return self.representation_partition_dir(key) / artifact

    def partition_dir_for(
        self, key: PartitionKey, representation: Representation | None
    ) -> Directory:
        if representation is None:
            return self.partition_dir(key)
        return self.representation_partition_dir(key)

    def plan_dir(self, mode: ExecutionMode) -> Directory:
        return self.outputs / WorkspaceDirectory.PLANS / mode

    def plan_file(self, mode: ExecutionMode, artifact: Artifact) -> File:
        return self.plan_dir(mode) / artifact

    def results_file(self, directory: ResultsDirectory, name: EntryName) -> File:
        return self.root / WorkspaceDirectory.RESULTS / directory / name

    def results_root_file(self, name: ResultsFile) -> File:
        return self.root / WorkspaceDirectory.RESULTS / name

    def results_name(self, name: ResultsFile) -> EntryName:
        return f"{name}"

    def results_entry(self, directory: ResultsDirectory, name: EntryName) -> EntryName:
        return (Path(directory) / name).as_posix()

    def results_at(self, name: EntryName) -> File:
        return self.root / WorkspaceDirectory.RESULTS / name

    def results_listing(self) -> list[EntryName]:
        results = self.root / WorkspaceDirectory.RESULTS
        return sorted(
            file.relative_to(results).as_posix()
            for file in results.rglob(SourceFile.EVERY_FILE)
            if file.is_file()
        )

    def log_file(self, command: CliCommand) -> File:
        return self.outputs / WorkspaceDirectory.LOGS / f"{command}{FileSuffix.JSONL}"

    def analysis_file(self, mode: ExecutionMode, artifact: Artifact) -> File:
        return self.outputs / WorkspaceDirectory.ANALYSIS / mode / artifact

    def statistics_file(self, mode: ExecutionMode, artifact: Artifact) -> File:
        return self.outputs / WorkspaceDirectory.STATISTICS / mode / artifact

    def report_table_file(self, mode: ExecutionMode, name: ReportTable) -> File:
        directory = self.outputs / WorkspaceDirectory.REPORT / mode / WorkspaceDirectory.TABLES
        return directory / f"{name}{FileSuffix.CSV}"

    def report_figure_file(
        self, mode: ExecutionMode, name: ReportFigure, suffix: FileSuffix
    ) -> File:
        directory = self.outputs / WorkspaceDirectory.REPORT / mode / WorkspaceDirectory.FIGURES
        return directory / f"{name}{suffix}"

    def evidence_figure_file(self, name: EvidenceFigure, suffix: FileSuffix) -> File:
        directory = self.outputs / WorkspaceDirectory.REPORT / ResultsDirectory.EVIDENCE
        return directory / WorkspaceDirectory.FIGURES / f"{name}{suffix}"

    def run_dir(self, key: RunKey) -> Directory:
        return self.outputs / Stage.RUNS / key.mode / key.experiment / _run_name(key.seed, key.salt)

    def run_source_snapshot_file(self, key: RunKey, name: EntryName, source: File) -> File:
        return (
            self.run_dir(key)
            / WorkspaceDirectory.SOURCE_SNAPSHOT
            / name
            / source.relative_to(self.root)
        )

    def run_file(self, key: RunKey, artifact: Artifact) -> File:
        return self.run_dir(key) / artifact

    def run_metric_file(self, key: RunKey, artifact: Artifact) -> File:
        return self.run_dir(key) / WorkspaceDirectory.METRICS / artifact

    def run_scores_file(self, key: RunKey, arm: ArmKey) -> File:
        return self.run_dir(key) / WorkspaceDirectory.SCORES / f"{arm.label()}{FileSuffix.PARQUET}"

    def run_models_file(self, key: RunKey, arm: ArmKey) -> File:
        return self.run_dir(key) / WorkspaceDirectory.MODELS / f"{arm.label()}{FileSuffix.TORCH}"

    def run_artifact_files(self, key: RunKey, arms: tuple[ArmKey, ...]) -> tuple[File, ...]:
        extra: tuple[Artifact, ...] = ()
        if chronological_pair(key.experiment) is not None:
            extra = (
                Artifact.TEMPORAL_FAMILIES,
                Artifact.TEMPORAL_FEATURES,
                Artifact.TEMPORAL_REFERENCE_CLIENTS,
                Artifact.TEMPORAL_REFERENCE_TARGETS,
                Artifact.TEMPORAL_REFERENCE_ROLES,
                Artifact.TEMPORAL_SOURCE_ROLES,
            )
        elif is_chronological(key.experiment):
            extra = (Artifact.TEMPORAL_FAMILIES, Artifact.TEMPORAL_FEATURES)
        elif key.experiment in (
            ExperimentName.MATCHED_REPLACEMENT_PRIMARY,
            ExperimentName.MATCHED_REPLACEMENT_REPLICATION,
        ):
            extra = (Artifact.REPLACEMENT_DIAGNOSTICS,)
        elif key.experiment in (
            ExperimentName.PLACEBO_ROBUST_PRIMARY,
            ExperimentName.PLACEBO_ROBUST_REPLICATION,
        ):
            extra = (Artifact.PLACEBO_PAIRS,)
        return (
            *(
                self.run_file(key, artifact)
                for artifact in (
                    Artifact.EXPOSURE,
                    Artifact.NOVELTY,
                    Artifact.THRESHOLDS,
                    Artifact.TRAINING,
                    Artifact.VALIDATION,
                    *extra,
                )
            ),
            *(
                self.run_metric_file(key, artifact)
                for artifact in (
                    Artifact.SUMMARY,
                    Artifact.CLIENT_METRICS,
                    Artifact.FAMILY_METRICS,
                    Artifact.DISCRIMINATION,
                    Artifact.OPERATING_POINTS,
                )
            ),
            *(self.run_scores_file(key, arm) for arm in arms),
            *(self.run_models_file(key, arm) for arm in arms),
        )
