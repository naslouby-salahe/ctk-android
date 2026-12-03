import re

import numpy as np
import polars as pl
import scipy.sparse as sp
from pydantic import ValidationError

from ctk_android import logs
from ctk_android.config import Config
from ctk_android.data import cache, partitions, preparation
from ctk_android.enums import (
    Artifact,
    Column,
    DatasetName,
    DetailMessage,
    ErrorMessage,
    ExperimentDesign,
    FailureReason,
    FeatureNaming,
    LamdaColumn,
    LibraryOption,
    LogEvent,
    LogField,
    McNdroidDirectory,
    McNdroidFile,
    McNdroidKey,
    McNdroidSplit,
    Pattern,
    RecordField,
    Representation,
    RowBlock,
    SourceFile,
    SplitRole,
    Stage,
    TemporalFeatureSet,
    TemporalPermission,
    ValidationCheck,
)
from ctk_android.logs import Stopwatch
from ctk_android.paths import Paths
from ctk_android.types import (
    AssignmentsTable,
    BinaryMatrix,
    CsrFiles,
    CsrMatrix,
    CtkError,
    Directory,
    ExperimentSpec,
    FamilyName,
    FeatureColumn,
    FeatureCount,
    FeatureMatrix,
    File,
    Fingerprint,
    HalfPrecision,
    IdentitiesTable,
    McNdroidShard,
    OverlapManifest,
    PackageSeries,
    PartitionKey,
    PartitionResult,
    Passed,
    PositionArray,
    RunKey,
    RunManifest,
    Sha256Series,
    ShaBlock,
    SourceInventory,
    SourceScan,
    StudyData,
    Table,
    TemporalPermissionFeatures,
    TemporalPreparedStudy,
    TemporalWideManifest,
    TransformRule,
    ValidationRecord,
    WorkingSourceFile,
)


def overlap_table(assignments: AssignmentsTable, hashes: list[Sha256Series]) -> AssignmentsTable:
    present = assignments[Column.SHA256]
    for shas in hashes:
        present = present.filter(present.is_in(shas.implode()))
    return (
        assignments.filter(pl.col(Column.SHA256).is_in(present.implode()))
        .rename({Column.ROW: Column.SOURCE_ROW})
        .with_row_index(Column.ROW)
    )


def restrict_identities(identities: IdentitiesTable, overlap: AssignmentsTable) -> IdentitiesTable:
    kept = identities.filter(pl.col(Column.ROW).is_in(overlap[Column.SOURCE_ROW].implode())).drop(
        Column.ROW
    )
    dense = [
        (pl.col(column).rank(LibraryOption.RANK_DENSE).cast(pl.Int64) - 1).alias(column)
        for column in (Column.PACKAGE_ID, Column.FEATURE_ID, Column.COMPONENT)
    ]
    return kept.with_columns(*dense).with_row_index(Column.ROW)


def binary_rows(matrix: CsrMatrix, positions: PositionArray) -> BinaryMatrix:
    out = np.empty((positions.size, matrix.shape[1]), dtype=np.uint8)
    for start in range(0, positions.size, RowBlock.STANDARDISATION):
        stop = start + RowBlock.STANDARDISATION
        out[start:stop] = matrix[positions[start:stop]].toarray()
    return out


def csr_files(paths: Paths, representation: Representation) -> CsrFiles:
    if representation is Representation.CALL_GRAPH:
        return CsrFiles(
            data=paths.representation_file(Artifact.GRAPH_DATA),
            indices=paths.representation_file(Artifact.GRAPH_INDICES),
            indptr=paths.representation_file(Artifact.GRAPH_INDPTR),
        )
    return CsrFiles(
        data=paths.representation_file(Artifact.JSON_DATA),
        indices=paths.representation_file(Artifact.JSON_INDICES),
        indptr=paths.representation_file(Artifact.JSON_INDPTR),
    )


def save_csr(files: CsrFiles, matrix: CsrMatrix, half: HalfPrecision) -> None:
    files.data.parent.mkdir(parents=True, exist_ok=True)
    np.save(files.data, matrix.data.astype(np.float16 if half else np.float32))
    np.save(files.indices, matrix.indices.astype(np.int32))
    np.save(files.indptr, matrix.indptr.astype(np.int64))


def load_csr(files: CsrFiles, width: FeatureCount) -> CsrMatrix:
    indptr = np.load(files.indptr)
    return sp.csr_matrix(
        (np.load(files.data).astype(np.float32), np.load(files.indices), indptr),
        shape=(indptr.size - 1, width),
    )


def signed_log(matrix: CsrMatrix) -> CsrMatrix:
    transformed = matrix.copy()
    transformed.data = np.sign(matrix.data) * np.log1p(np.abs(matrix.data))
    return transformed


@logs.step
def save_aligned_representation(
    paths: Paths, kind: Representation, order: Sha256Series
) -> FeatureCount:
    block = load_wanted(paths, kind, order)
    positions = alignment(block, order, kind)
    width = block.matrix.shape[1]
    if kind is Representation.MCNDROID_STATIC:
        cache.save_features(
            paths.representation_file(Artifact.MCNDROID_STATIC_FEATURES),
            binary_rows(block.matrix, positions),
        )
    elif kind is Representation.CALL_GRAPH:
        save_csr(csr_files(paths, kind), block.matrix[positions], half=False)
    elif kind is Representation.REPORT_JSON:
        save_csr(csr_files(paths, kind), signed_log(block.matrix[positions]), half=True)
    else:
        raise CtkError(
            FailureReason.SCHEMA_MISMATCH,
            ErrorMessage.UNKNOWN_REPRESENTATION.format(representation=kind),
        )
    return width


@logs.step
def build_namespace(paths: Paths) -> OverlapManifest:
    watch = Stopwatch()
    assignments = pl.read_parquet(paths.stage_file(Stage.CLIENTS, Artifact.ASSIGNMENTS))
    overlap = overlap_table(assignments, [kind_hashes(paths, kind) for kind in kinds()])
    if overlap.height == 0:
        raise CtkError(FailureReason.NO_ELIGIBLE_TARGETS, ErrorMessage.OVERLAP_EMPTY)
    order = overlap[Column.SHA256]
    identities = restrict_identities(
        pl.read_parquet(paths.stage_file(Stage.IDENTITY, Artifact.COMPONENTS)), overlap
    )
    cache.write_table(overlap, paths.representation_file(Artifact.OVERLAP))
    cache.write_table(identities, paths.representation_file(Artifact.COMPONENTS))
    lamda = cache.load_binary_matrix(paths.cache_file(Artifact.FEATURES))
    cache.save_features(
        paths.representation_file(Artifact.LAMDA_STATIC_FEATURES),
        np.ascontiguousarray(lamda[overlap[Column.SOURCE_ROW].to_numpy()]),
    )
    static_width = save_aligned_representation(paths, Representation.MCNDROID_STATIC, order)
    graph_width = save_aligned_representation(paths, Representation.CALL_GRAPH, order)
    report_width = save_aligned_representation(paths, Representation.REPORT_JSON, order)
    manifest = OverlapManifest(
        lamda_rows=assignments.height,
        rows=overlap.height,
        malware_rows=overlap.filter(pl.col(Column.LABEL) == 1).height,
        benign_rows=overlap.filter(pl.col(Column.LABEL) == 0).height,
        lamda_features=lamda.shape[1],
        static_features=static_width,
        graph_features=graph_width,
        json_columns_total=report_width,
    )
    cache.write_record(paths.representation_file(Artifact.OVERLAP_MANIFEST), manifest)
    logs.info(
        LogEvent.REPRESENTATION_BUILT,
        {
            LogField.ROWS: manifest.rows,
            LogField.FEATURES: manifest.json_columns_total,
            LogField.SECONDS: watch.seconds(),
        },
    )
    return manifest


@logs.step
def build_seed_partition(
    paths: Paths,
    config: Config,
    key: PartitionKey,
    universe: tuple[FamilyName, ...],
) -> PartitionResult:
    overlap = pl.read_parquet(paths.representation_file(Artifact.OVERLAP))
    identities = pl.read_parquet(paths.representation_file(Artifact.COMPONENTS))
    return partitions.build_partition(
        preparation.classify_labels(overlap, config.data),
        identities,
        preparation.grouping_ids(identities, key.grouping),
        universe,
        key,
        config.data,
    )


@logs.step
def write_seed_partition(paths: Paths, key: PartitionKey, result: PartitionResult) -> None:
    def target(artifact: Artifact) -> File:
        return paths.representation_partition_file(key, artifact)

    rows = pl.read_parquet(paths.representation_file(Artifact.COMPONENTS))[Column.ROW]
    cache.write_table(
        pl.DataFrame({Column.ROW: rows, Column.ROLE: result.roles}),
        target(Artifact.ASSIGNMENTS),
    )
    cache.write_table(result.controlled, target(Artifact.CONTROLLED_PAIRS))
    cache.write_table(result.natural, target(Artifact.NATURAL_PAIRS))


@logs.step
def load_representation_features(paths: Paths, representation: Representation) -> FeatureMatrix:
    if representation is Representation.LAMDA_STATIC:
        return cache.load_binary_matrix(paths.representation_file(Artifact.LAMDA_STATIC_FEATURES))
    if representation is Representation.MCNDROID_STATIC:
        return cache.load_binary_matrix(
            paths.representation_file(Artifact.MCNDROID_STATIC_FEATURES)
        )
    manifest = cache.read_record(
        paths.representation_file(Artifact.OVERLAP_MANIFEST), OverlapManifest
    )
    width = (
        manifest.graph_features
        if representation is Representation.CALL_GRAPH
        else manifest.json_columns_total
    )
    return load_csr(csr_files(paths, representation), width)


def _temporal_permissions() -> PackageSeries:
    return pl.Series(list(TemporalPermission), dtype=pl.String)


def _verified_mapping_digest(paths: Paths, mapping_file: File) -> Fingerprint:
    try:
        inventory = cache.read_record(
            paths.source_file(DatasetName.LAMDA, Artifact.INVENTORY), SourceInventory
        )
    except (OSError, ValidationError) as error:
        raise CtkError(
            FailureReason.SCHEMA_MISMATCH,
            ErrorMessage.TEMPORAL_PERMISSION_MAPPING.format(path=mapping_file),
        ) from error
    mapping_digest = cache.fingerprint_file(mapping_file)
    mapping_name = mapping_file.relative_to(paths.raw_data(DatasetName.LAMDA)).as_posix()
    recorded = [entry.digest for entry in inventory.entries if entry.name == mapping_name]
    if recorded != [mapping_digest]:
        raise CtkError(
            FailureReason.SCHEMA_MISMATCH,
            ErrorMessage.TEMPORAL_PERMISSION_MAPPING.format(path=mapping_file),
        )
    return mapping_digest


def _permission_feature_names(mapping_file: File) -> list[FeatureColumn]:
    mapping = pl.read_csv(mapping_file)
    required = {Column.FEATURE_NAME, Column.MAPPED_NAME}
    if not required <= set(mapping.columns):
        raise CtkError(
            FailureReason.SCHEMA_MISMATCH,
            ErrorMessage.TEMPORAL_PERMISSION_MAPPING.format(path=mapping_file),
        )
    permissions = _temporal_permissions()
    selected = mapping.filter(pl.col(Column.FEATURE_NAME).is_in(permissions.implode()))
    names = selected[Column.FEATURE_NAME].to_list()
    mapped = selected[Column.MAPPED_NAME].to_list()
    if (
        len(names) != len(TemporalPermission)
        or len(set(names)) != len(TemporalPermission)
        or len(set(mapped)) != len(TemporalPermission)
        or any(
            not isinstance(name, str) or re.fullmatch(Pattern.FEATURE_COLUMN, name) is None
            for name in mapped
        )
    ):
        raise CtkError(
            FailureReason.SCHEMA_MISMATCH,
            ErrorMessage.TEMPORAL_PERMISSION_MAPPING.format(path=mapping_file),
        )
    mapping_by_name = dict(zip(names, mapped, strict=True))
    return [mapping_by_name[permission] for permission in TemporalPermission]


@logs.step
def temporal_permission_features(
    paths: Paths, config: Config, study: Table
) -> TemporalPermissionFeatures:
    mapping_file = paths.lamda_release_files(config.data.lamda_release)[-1]
    feature_file = paths.cache_file(Artifact.FEATURES)
    if (
        not mapping_file.is_file()
        or not feature_file.is_file()
        or not {Column.REPRESENTATION_ROW, Column.ROLE, Column.FEATURE_ID, Column.COMPONENT}
        <= set(study.columns)
        or Column.SOURCE_FEATURE_ID in study.columns
        or study[Column.REPRESENTATION_ROW].null_count()
        or not study[Column.REPRESENTATION_ROW].dtype.is_integer()
        or study[Column.ROLE].null_count()
        or study.filter(~pl.col(Column.ROLE).is_in(list(SplitRole))).height
    ):
        raise CtkError(
            FailureReason.SCHEMA_MISMATCH,
            ErrorMessage.TEMPORAL_PERMISSION_MAPPING.format(path=mapping_file),
        )
    mapping_digest = _verified_mapping_digest(paths, mapping_file)
    ordered = _permission_feature_names(mapping_file)
    permissions = _temporal_permissions()
    columns = (
        pl.Series(ordered, dtype=pl.String)
        .str.strip_prefix(FeatureNaming.PREFIX)
        .cast(pl.Int64)
        .to_numpy()
    )
    feature_digest = cache.fingerprint_file(feature_file)
    features = cache.load_binary_matrix(feature_file)
    rows = study[Column.REPRESENTATION_ROW].to_numpy()
    if (
        features.ndim != 2
        or features.dtype != np.dtype(np.uint8)
        or features.shape[1] != config.data.expected_features
        or (columns >= features.shape[1]).any()
        or (rows < 0).any()
        or (rows >= features.shape[0]).any()
        or np.unique(rows).size != rows.size
    ):
        raise CtkError(
            FailureReason.SCHEMA_MISMATCH,
            ErrorMessage.TEMPORAL_PERMISSION_MAPPING.format(path=mapping_file),
        )
    matrix = features[np.ix_(rows, columns)]
    if (matrix > 1).any():
        raise CtkError(
            FailureReason.SCHEMA_MISMATCH,
            ErrorMessage.TEMPORAL_PERMISSION_MAPPING.format(path=mapping_file),
        )
    if (
        cache.fingerprint_file(mapping_file) != mapping_digest
        or cache.fingerprint_file(feature_file) != feature_digest
    ):
        raise CtkError(
            FailureReason.SOURCE_STATE,
            ErrorMessage.SOURCE_CHANGED_DURING_SNAPSHOT.format(path=feature_file),
        )
    fit = study[Column.ROLE].to_numpy() == SplitRole.FIT
    audit = pl.DataFrame(
        {
            Column.FEATURE_NAME: permissions,
            Column.MAPPED_NAME: ordered,
            Column.FIT_ROWS: [fit.sum().item()] * len(ordered),
            Column.FIT_PRESENT: matrix[fit].sum(axis=0),
            Column.FEATURE_MAPPING_SHA256: [mapping_digest] * len(ordered),
            Column.FEATURE_MATRIX_SHA256: [feature_digest] * len(ordered),
            Column.FEATURE_DEFINITION: [DetailMessage.TEMPORAL_PERMISSION_REFERENCE] * len(ordered),
        }
    )
    projected = study.with_columns(
        pl.col(Column.FEATURE_ID).alias(Column.SOURCE_FEATURE_ID),
        pl.Series(Column.FEATURE_ID, preparation.feature_identities(matrix)),
    )
    return TemporalPermissionFeatures(
        study=StudyData(table=projected, features=matrix), audit=audit
    )


def transform_rule(spec: ExperimentSpec, config: Config) -> TransformRule | None:
    if (
        spec.representation in (Representation.CALL_GRAPH, Representation.REPORT_JSON)
        or spec.temporal_features is TemporalFeatureSet.STATIC_WIDE
    ):
        return TransformRule(min_prevalence=config.experiments.representation_min_prevalence)
    return None


def temporal_wide_files(paths: Paths) -> CsrFiles:
    directory = paths.stage_dir(Stage.TEMPORAL_WIDE)
    return CsrFiles(
        data=directory / Artifact.TEMPORAL_WIDE_DATA,
        indices=directory / Artifact.TEMPORAL_WIDE_INDICES,
        indptr=directory / Artifact.TEMPORAL_WIDE_INDPTR,
    )


@logs.step
def temporal_wide_sources(paths: Paths, config: Config) -> tuple[File, ...]:
    root = paths.raw_data(DatasetName.LAMDA)
    release = config.experiments.wide_release()
    matrices = sorted(root.glob(SourceFile.LAMDA_NPZ_GLOB.format(release=release)))
    hashes: list[File] = []
    for matrix in matrices:
        year, _, split = matrix.stem.partition(FeatureNaming.NPZ_SPLIT_SEPARATOR)
        hashes.append(
            root / SourceFile.LAMDA_SPLIT_PARQUET.format(release=release, year=year, split=split)
        )
    return (*matrices, *hashes)


@logs.step
def build_temporal_wide(paths: Paths, config: Config) -> TemporalWideManifest:
    assignments = pl.read_parquet(paths.stage_file(Stage.CLIENTS, Artifact.ASSIGNMENTS))
    wanted = assignments.select(
        pl.col(Column.SHA256).str.to_lowercase(),
        pl.col(Column.ROW).alias(Column.REPRESENTATION_ROW),
    )
    sources = temporal_wide_sources(paths, config)
    half = len(sources) // 2
    blocks: list[CsrMatrix] = []
    rows: list[PositionArray] = []
    for matrix, hashes in zip(sources[:half], sources[half:], strict=True):
        listed = pl.read_parquet(hashes, columns=[LamdaColumn.HASH])
        found = (
            listed.select(pl.col(LamdaColumn.HASH).str.to_lowercase().alias(Column.SHA256))
            .with_row_index(Column.SOURCE_ROW)
            .join(wanted, on=Column.SHA256)
        )
        block = sp.csr_matrix(sp.load_npz(matrix))
        if block.shape[0] != listed.height:
            raise CtkError(
                FailureReason.SCHEMA_MISMATCH,
                ErrorMessage.TEMPORAL_WIDE_ALIGNMENT.format(path=matrix),
            )
        selected = block[found[Column.SOURCE_ROW].to_numpy()]
        blocks.append(sp.csr_matrix(selected > 0, dtype=np.float32))
        rows.append(found[Column.REPRESENTATION_ROW].to_numpy())
    order = np.concatenate(rows) if rows else np.empty(0, dtype=np.int64)
    expected = np.sort(assignments[Column.ROW].to_numpy())
    if not np.array_equal(np.sort(order), expected):
        raise CtkError(
            FailureReason.SCHEMA_MISMATCH,
            ErrorMessage.TEMPORAL_WIDE_ALIGNMENT.format(path=paths.raw_data(DatasetName.LAMDA)),
        )
    stacked = sp.csr_matrix(sp.vstack(blocks))[np.argsort(order)]
    save_csr(temporal_wide_files(paths), stacked, half=False)
    manifest = TemporalWideManifest(
        release=config.experiments.wide_release(),
        rows=stacked.shape[0],
        features=stacked.shape[1],
        sources=tuple(
            WorkingSourceFile(
                name=file.relative_to(paths.raw_data(DatasetName.LAMDA)).as_posix(),
                digest=cache.fingerprint_file(file),
            )
            for file in sources
        ),
    )
    cache.write_record(
        paths.stage_file(Stage.TEMPORAL_WIDE, Artifact.TEMPORAL_WIDE_MANIFEST), manifest
    )
    return manifest


def _temporal_wide_manifest(paths: Paths) -> TemporalWideManifest:
    return cache.read_record(
        paths.stage_file(Stage.TEMPORAL_WIDE, Artifact.TEMPORAL_WIDE_MANIFEST),
        TemporalWideManifest,
    )


def load_temporal_wide(paths: Paths, study: StudyData) -> StudyData:
    matrix = load_csr(temporal_wide_files(paths), _temporal_wide_manifest(paths).features)
    return StudyData(
        table=study.table, features=matrix[study.table[Column.REPRESENTATION_ROW].to_numpy()]
    )


@logs.step
def temporal_feature_record(
    paths: Paths, spec: ExperimentSpec, prepared: TemporalPreparedStudy
) -> TemporalPreparedStudy:
    if spec.temporal_features is TemporalFeatureSet.PERMISSIONS:
        return prepared
    manifest = _temporal_wide_manifest(paths)
    wide = ValidationRecord(
        check=ValidationCheck.TEMPORAL_FIXED_FEATURES,
        passed=True,
        detail=DetailMessage.TEMPORAL_WIDE_FEATURES.format(
            features=manifest.features, release=manifest.release
        ),
    )
    return prepared.model_copy(
        update={
            RecordField.FEATURES: pl.DataFrame(
                [manifest.model_dump(exclude={RecordField.SOURCES})]
            ),
            RecordField.VALIDATIONS: tuple(
                wide if record.check is wide.check else record for record in prepared.validations
            ),
        }
    )


def run_input_files(paths: Paths, config: Config, key: RunKey) -> tuple[File, ...]:
    spec = config.experiments.experiments[key.experiment]
    partition = PartitionKey(
        seed=key.seed,
        salt=key.salt,
        grouping=spec.grouping,
        profile=spec.eligibility,
        selection=spec.partition_selection,
    )
    files = [
        paths.plan_file(key.mode, artifact)
        for artifact in (Artifact.PLAN, Artifact.RUN_MATRIX, Artifact.FAMILY_ASSIGNMENTS)
    ]
    if spec.design in (ExperimentDesign.TEMPORAL_PERMISSIONS, ExperimentDesign.TEMPORAL_REFERENCE):
        files.extend(cache.temporal_input_files(paths, config))
        if spec.temporal_features is TemporalFeatureSet.STATIC_WIDE:
            wide = temporal_wide_files(paths)
            files.extend(
                (
                    paths.stage_file(Stage.TEMPORAL_WIDE, Artifact.TEMPORAL_WIDE_MANIFEST),
                    wide.data,
                    wide.indices,
                    wide.indptr,
                )
            )
    elif spec.representation is None:
        files.extend(
            (
                paths.stage_file(Stage.CLIENTS, Artifact.ASSIGNMENTS),
                paths.stage_file(Stage.IDENTITY, Artifact.COMPONENTS),
                paths.partition_file(partition, Artifact.ASSIGNMENTS),
                paths.cache_file(Artifact.FEATURES),
                paths.source_file(DatasetName.LAMDA, Artifact.FINGERPRINT),
                paths.source_file(DatasetName.ANDROZOO, Artifact.FINGERPRINT),
            )
        )
    else:
        files.extend(
            (
                paths.representation_file(Artifact.OVERLAP),
                paths.representation_file(Artifact.COMPONENTS),
                paths.representation_partition_file(partition, Artifact.ASSIGNMENTS),
                paths.source_file(DatasetName.LAMDA, Artifact.FINGERPRINT),
                paths.source_file(DatasetName.ANDROZOO, Artifact.FINGERPRINT),
                paths.representation_file(Artifact.FINGERPRINT),
            )
        )
        if spec.representation in (Representation.LAMDA_STATIC, Representation.MCNDROID_STATIC):
            feature = (
                Artifact.LAMDA_STATIC_FEATURES
                if spec.representation is Representation.LAMDA_STATIC
                else Artifact.MCNDROID_STATIC_FEATURES
            )
            files.append(paths.representation_file(feature))
        else:
            csr = csr_files(paths, spec.representation)
            files.extend(
                (
                    paths.representation_file(Artifact.OVERLAP_MANIFEST),
                    csr.data,
                    csr.indices,
                    csr.indptr,
                )
            )
    missing = next((file for file in files if not file.is_file()), None)
    if missing is not None:
        raise CtkError(
            FailureReason.SCHEMA_MISMATCH, ErrorMessage.REPRESENTATION_MISSING.format(path=missing)
        )
    return tuple(files)


def run_input_inventory(paths: Paths, config: Config, key: RunKey) -> tuple[WorkingSourceFile, ...]:
    return tuple(
        WorkingSourceFile(
            name=file.relative_to(paths.root).as_posix(), digest=cache.fingerprint_file(file)
        )
        for file in run_input_files(paths, config, key)
    )


@logs.step
def run_inputs_match(paths: Paths, config: Config, key: RunKey, manifest: RunManifest) -> Passed:
    if not manifest.inputs or not manifest.outputs:
        return False
    try:
        return manifest.inputs == run_input_inventory(paths, config, key)
    except (OSError, CtkError) as error:
        logs.warning(
            LogEvent.CHECK_REJECTED,
            {
                **{LogField.EXPERIMENT: key.experiment, LogField.SEED: key.seed},
                LogField.ERROR: f"{error}",
            },
        )
        return False


@logs.step
def load_experiment_study(
    paths: Paths, config: Config, spec: ExperimentSpec, key: PartitionKey
) -> StudyData:
    offset = config.experiments.permutation_seed_offset
    if spec.representation is None:
        return partitions.load_lamda_study(paths, key, config.data, spec.family_labels, offset)
    if not paths.representation_file(Artifact.OVERLAP).is_file():
        raise CtkError(
            FailureReason.SCHEMA_MISMATCH,
            ErrorMessage.REPRESENTATION_MISSING.format(path=paths.representation_dir),
        )
    table = partitions.study_table(
        pl.read_parquet(paths.representation_file(Artifact.OVERLAP)),
        pl.read_parquet(paths.representation_file(Artifact.COMPONENTS)),
        pl.read_parquet(paths.representation_partition_file(key, Artifact.ASSIGNMENTS)),
        key,
        config.data,
        spec.family_labels,
        offset,
    )
    return StudyData(table=table, features=load_representation_features(paths, spec.representation))


@logs.step
def namespace_validations(paths: Paths, manifest: OverlapManifest) -> list[ValidationRecord]:
    counts = [
        cache.load_binary_matrix(paths.representation_file(Artifact.LAMDA_STATIC_FEATURES)).shape[
            0
        ],
        cache.load_binary_matrix(
            paths.representation_file(Artifact.MCNDROID_STATIC_FEATURES)
        ).shape[0],
        *(
            np.load(csr_files(paths, kind).indptr).size - 1
            for kind in (Representation.CALL_GRAPH, Representation.REPORT_JSON)
        ),
    ]
    overlap = pl.read_parquet(paths.representation_file(Artifact.OVERLAP))
    identities = pl.read_parquet(paths.representation_file(Artifact.COMPONENTS))
    unique = overlap[Column.SHA256].n_unique()
    aligned = (
        all(count == manifest.rows for count in counts)
        and unique == manifest.rows
        and identities[Column.SHA256].equals(overlap[Column.SHA256])
    )
    return [
        ValidationRecord(
            check=ValidationCheck.REPRESENTATION_ROWS_ALIGNED,
            passed=aligned,
            detail=DetailMessage.REPRESENTATION_ALIGNED.format(
                representations=len(counts), rows=manifest.rows, unique=unique
            ),
        )
    ]


def kinds() -> tuple[Representation, ...]:
    return (
        Representation.MCNDROID_STATIC,
        Representation.REPORT_JSON,
        Representation.CALL_GRAPH,
    )


def _kind_directory(kind: Representation) -> McNdroidDirectory:
    if kind is Representation.MCNDROID_STATIC:
        return McNdroidDirectory.STATIC
    if kind is Representation.REPORT_JSON:
        return McNdroidDirectory.REPORT_JSON
    if kind is Representation.CALL_GRAPH:
        return McNdroidDirectory.CALL_GRAPH
    raise CtkError(
        FailureReason.SCHEMA_MISMATCH,
        ErrorMessage.UNKNOWN_REPRESENTATION.format(representation=kind),
    )


def _base(paths: Paths, kind: Representation) -> Directory:
    return (
        paths.raw_data(DatasetName.MCNDROID)
        / _kind_directory(kind)
        / McNdroidDirectory.PROCESSED
        / McNdroidDirectory.BASELINE_YEAR
    )


def shards(paths: Paths, kind: Representation) -> list[McNdroidShard]:
    base = _base(paths, kind)
    found: list[McNdroidShard] = []
    for year in sorted(entry for entry in base.iterdir() if entry.is_dir()):
        directory = year / year.name if kind is Representation.REPORT_JSON else year
        for split in McNdroidSplit:
            if kind is Representation.CALL_GRAPH:
                matrix = directory / McNdroidFile.GRAPH_MATRIX.format(split=split)
                meta = matrix
            else:
                matrix = directory / McNdroidFile.SPARSE_MATRIX.format(split=split)
                meta = directory / McNdroidFile.SPARSE_META.format(split=split)
            if matrix.is_file() and meta.is_file():
                found.append(McNdroidShard(matrix=matrix, meta=meta))
    if not found:
        raise CtkError(
            FailureReason.SCHEMA_MISMATCH,
            ErrorMessage.NO_MCNDROID_FILES.format(kind=kind, path=base),
        )
    return found


def source_files(paths: Paths) -> list[File]:
    return sorted(
        path
        for kind in kinds()
        for shard in shards(paths, kind)
        for path in {shard.matrix, shard.meta}
    )


def fingerprint_sources(paths: Paths, known: SourceInventory) -> SourceScan:
    return preparation.fingerprint_files(
        DatasetName.MCNDROID, paths.raw_data(DatasetName.MCNDROID), source_files(paths), known
    )


def _hashes(shard: McNdroidShard) -> Sha256Series:
    with np.load(shard.meta, allow_pickle=True) as archive:
        key = McNdroidKey.HASH if McNdroidKey.HASH in archive.files else McNdroidKey.HASHES
        return pl.Series(archive[key].astype(str).tolist(), dtype=pl.String)


def kind_hashes(paths: Paths, kind: Representation) -> Sha256Series:
    return pl.concat([_hashes(shard) for shard in shards(paths, kind)])


def _sparse_rows(shard: McNdroidShard, kind: Representation) -> CsrMatrix:
    with np.load(shard.matrix, allow_pickle=True) as archive:
        if kind is Representation.CALL_GRAPH:
            return sp.csr_matrix(archive[McNdroidKey.GRAPH_X].astype(np.float32))
        return sp.csr_matrix(
            (
                archive[McNdroidKey.DATA].astype(np.float32),
                archive[McNdroidKey.INDICES],
                archive[McNdroidKey.INDPTR],
            ),
            shape=tuple(archive[McNdroidKey.SHAPE]),
        )


@logs.step
def load_wanted(paths: Paths, kind: Representation, wanted: Sha256Series) -> ShaBlock:
    blocks: list[CsrMatrix] = []
    kept: list[Sha256Series] = []
    for shard in shards(paths, kind):
        hashes = _hashes(shard)
        mask = hashes.is_in(wanted.implode()).to_numpy()
        if mask.any():
            blocks.append(_sparse_rows(shard, kind)[np.flatnonzero(mask)])
            kept.append(hashes.filter(pl.Series(mask)))
    return ShaBlock(shas=pl.concat(kept), matrix=sp.vstack(blocks, format=LibraryOption.SPARSE_CSR))


@logs.step
def alignment(block: ShaBlock, order: Sha256Series, kind: Representation) -> PositionArray:
    index = pl.DataFrame(
        {Column.SHA256: block.shas, Column.ROW_POSITION: np.arange(block.shas.len())}
    )
    positions = pl.DataFrame({Column.SHA256: order}).join(
        index, on=Column.SHA256, how=LibraryOption.JOIN_LEFT
    )[Column.ROW_POSITION]
    if positions.null_count():
        raise CtkError(
            FailureReason.SCHEMA_MISMATCH,
            ErrorMessage.ALIGNMENT_MISSING.format(count=positions.null_count(), kind=kind),
        )
    return positions.to_numpy()
