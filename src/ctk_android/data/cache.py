import hashlib

import numpy as np
import polars as pl
from pydantic import BaseModel, ValidationError

from ctk_android import logs
from ctk_android.config import Config
from ctk_android.enums import (
    Artifact,
    ByteBlock,
    Column,
    DatasetName,
    ErrorMessage,
    ExperimentDesign,
    FailureReason,
    LibraryOption,
    LogEvent,
    LogField,
    Separator,
    Stage,
    TextEncoding,
)
from ctk_android.paths import Paths
from ctk_android.types import (
    BinaryMatrix,
    CtkError,
    DataFingerprints,
    File,
    Fingerprint,
    LabelValues,
    NeedsMcndroidData,
    PartitionKey,
    Predicate,
    Provenance,
    Records,
    Reusable,
    RunInputs,
    RunKey,
    SourceFingerprint,
    Table,
    TargetPair,
    TemporalInputFingerprint,
    WorkingSourceFile,
)


def fingerprint_file(path: File) -> Fingerprint:
    digest = hashlib.sha256()
    with path.open(LibraryOption.READ_BINARY) as handle:
        while chunk := handle.read(ByteBlock.HASH_CHUNK):
            digest.update(chunk)
    return digest.hexdigest()


def combine_fingerprints(*parts: Fingerprint) -> Fingerprint:
    return hashlib.sha256(Separator.NEWLINE.join(parts).encode()).hexdigest()


def fingerprint_model(model: BaseModel) -> Fingerprint:
    return hashlib.sha256(model.model_dump_json().encode()).hexdigest()


def fingerprint_table(table: Table) -> Fingerprint:
    return hashlib.sha256(table.write_csv().encode()).hexdigest()


def write_provenance(file: File, provenance: Provenance) -> None:
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(provenance.model_dump_json(indent=2), encoding=TextEncoding.UTF8)


def is_reusable(file: File, expected: Provenance) -> Reusable:
    if not file.is_file():
        return False
    try:
        stored = Provenance.model_validate_json(file.read_text(encoding=TextEncoding.UTF8))
    except ValidationError:
        logs.warning(
            LogEvent.CACHE_INVALIDATED,
            {LogField.PATH: file.as_posix()},
        )
        return False
    return stored == expected


def save_features(path: File, features: BinaryMatrix) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    np.save(path, features, allow_pickle=False)


def load_binary_matrix(path: File) -> BinaryMatrix:
    return np.load(path, mmap_mode=LibraryOption.MMAP_READ, allow_pickle=False)


def write_record(path: File, record: BaseModel) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(record.model_dump_json(indent=2), encoding=TextEncoding.UTF8)


def read_record[Record: BaseModel](path: File, model: type[Record]) -> Record:
    return model.model_validate_json(path.read_text(encoding=TextEncoding.UTF8))


def write_table(frame: Table, path: File) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.write_parquet(path)


def normalise_arm_columns(frame: Table) -> Table:
    typed = {Column.DOSE: pl.Int64, Column.PARAMETER: pl.String, Column.TUNING_VALUE: pl.Float64}
    missing = [
        name for name in typed if name not in frame.columns and Column.CONDITION in frame.columns
    ]
    padded = frame.with_columns(*(pl.lit(None, dtype=typed[name]).alias(name) for name in missing))
    return padded.cast({name: dtype for name, dtype in typed.items() if name in padded.columns})


def records_to_frame(rows: Records) -> Table:
    if not rows:
        return pl.DataFrame()
    return normalise_arm_columns(
        pl.DataFrame([row.model_dump() for row in rows], infer_schema_length=None)
    )


def temporal_input_files(paths: Paths, config: Config) -> tuple[File, ...]:
    return (
        paths.stage_file(Stage.CLIENTS, Artifact.ASSIGNMENTS),
        paths.stage_file(Stage.IDENTITY, Artifact.COMPONENTS),
        paths.cache_file(Artifact.FEATURES),
        paths.lamda_release_files(config.data.lamda_release)[-1],
        paths.source_file(DatasetName.LAMDA, Artifact.INVENTORY),
        paths.source_file(DatasetName.LAMDA, Artifact.FINGERPRINT),
        paths.source_file(DatasetName.ANDROZOO, Artifact.FINGERPRINT),
    )


@logs.step
def temporal_input_inventory(paths: Paths, config: Config) -> tuple[WorkingSourceFile, ...]:
    files = temporal_input_files(paths, config)
    missing = next((file for file in files if not file.is_file()), None)
    if missing is not None:
        raise CtkError(
            FailureReason.SCHEMA_MISMATCH, ErrorMessage.REPRESENTATION_MISSING.format(path=missing)
        )
    return tuple(
        WorkingSourceFile(
            name=file.relative_to(paths.root).as_posix(), digest=fingerprint_file(file)
        )
        for file in files
    )


def temporal_input_fingerprint(paths: Paths, config: Config) -> Fingerprint:
    return fingerprint_model(
        TemporalInputFingerprint(
            config=config.fingerprint(), inputs=temporal_input_inventory(paths, config)
        )
    )


def run_provenance(
    paths: Paths, config: Config, key: RunKey, targets: tuple[TargetPair, ...]
) -> Provenance:
    spec = config.experiments.experiments[key.experiment]
    partition_key = PartitionKey(
        seed=key.seed,
        salt=key.salt,
        grouping=spec.grouping,
        profile=spec.eligibility,
        selection=spec.partition_selection,
    )
    if spec.design in (ExperimentDesign.TEMPORAL_PERMISSIONS, ExperimentDesign.TEMPORAL_REFERENCE):
        partition = Provenance(
            stage=Stage.PARTITIONS,
            inputs=temporal_input_fingerprint(paths, config),
        )
    else:
        partition_file = paths.provenance_file(
            paths.partition_dir_for(partition_key, spec.representation)
        )
        try:
            partition = read_record(partition_file, Provenance)
        except (ValidationError, FileNotFoundError) as error:
            raise CtkError(
                FailureReason.SCHEMA_MISMATCH,
                ErrorMessage.STALE_PREPROCESSING.format(path=partition_file),
            ) from error
    inputs = RunInputs(
        key=key,
        partition=partition,
        config=config.run_fingerprint(spec, key.mode),
        targets=targets,
    )
    return Provenance(stage=Stage.RUNS, inputs=fingerprint_model(inputs))


@logs.step
def data_fingerprints(paths: Paths, reads_mcndroid: NeedsMcndroidData) -> DataFingerprints:
    return DataFingerprints(
        lamda=read_record(
            paths.source_file(DatasetName.LAMDA, Artifact.FINGERPRINT), SourceFingerprint
        ).fingerprint,
        androzoo=read_record(
            paths.source_file(DatasetName.ANDROZOO, Artifact.FINGERPRINT), SourceFingerprint
        ).fingerprint,
        mcndroid_inventory=read_record(
            paths.representation_file(Artifact.FINGERPRINT), SourceFingerprint
        ).fingerprint
        if reads_mcndroid
        else None,
    )


def is_one_of(column: Column, values: LabelValues) -> Predicate:
    return pl.col(column).is_in(pl.Series(values, dtype=pl.String).implode())
