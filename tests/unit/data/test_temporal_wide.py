from pathlib import Path

import numpy as np
import polars as pl
import pytest
import scipy.sparse as sp
import yaml
from pydantic import ValidationError

from ctk_android.config import load_config
from ctk_android.data import representations
from ctk_android.enums import (
    Artifact,
    Column,
    ConfigFile,
    DatasetName,
    ExperimentName,
    Stage,
    TemporalFeatureSet,
)
from ctk_android.paths import Paths
from ctk_android.types import CtkError, ExperimentSpec, StudyData
from tests.architecture.source_index import REPO_ROOT
from tests.unit.data.mcndroid_fixture import sha

CONFIG = load_config(Paths(REPO_ROOT))
RELEASE = CONFIG.experiments.wide_release()


def _write_part(
    paths: Paths, year: str, split: str, apps: list[str], values: list[list[int]]
) -> None:
    raw = paths.raw_data(DatasetName.LAMDA)
    matrices = raw / "NPZ_Version" / f"npz_{RELEASE}"
    hashes = raw / RELEASE / year
    matrices.mkdir(parents=True, exist_ok=True)
    hashes.mkdir(parents=True, exist_ok=True)
    sp.save_npz(matrices / f"{year}_X_{split}.npz", sp.csr_matrix(np.array(values)))
    pl.DataFrame({"hash": apps}).write_parquet(hashes / f"{year}_{split}.parquet")


def _workspace(root: Path, apps: list[str]) -> Paths:
    paths = Paths(root)
    assignments = paths.stage_file(Stage.CLIENTS, Artifact.ASSIGNMENTS)
    assignments.parent.mkdir(parents=True)
    pl.DataFrame({Column.ROW: range(len(apps)), Column.SHA256: apps}).write_parquet(assignments)
    return paths


def test_wide_matrix_follows_assignment_order_and_is_binary(tmp_path: Path) -> None:
    paths = _workspace(tmp_path, [sha(1), sha(2), sha(3)])
    _write_part(paths, "2013", "train", [sha(3).upper(), sha(9)], [[0, 5, 0], [1, 1, 1]])
    _write_part(paths, "2014", "test", [sha(2), sha(1)], [[0, 0, 2], [7, 0, 0]])

    manifest = representations.build_temporal_wide(paths, CONFIG)

    assert (manifest.rows, manifest.features) == (3, 3)
    assert len(manifest.sources) == 4
    study = StudyData(
        table=pl.DataFrame({Column.REPRESENTATION_ROW: [2, 0]}),
        features=np.zeros((2, 1), dtype=np.uint8),
    )
    loaded = representations.load_temporal_wide(paths, study)
    assert loaded.table.equals(study.table)
    assert sp.issparse(loaded.features)
    assert loaded.features.toarray().tolist() == [[0, 1, 0], [1, 0, 0]]


def test_wide_matrix_rejects_an_app_without_static_features(tmp_path: Path) -> None:
    paths = _workspace(tmp_path, [sha(1), sha(2)])
    _write_part(paths, "2013", "train", [sha(1)], [[1, 0]])

    with pytest.raises(CtkError):
        representations.build_temporal_wide(paths, CONFIG)


def test_wide_experiments_learn_their_vocabulary_from_training_rows() -> None:
    wide = CONFIG.experiments.experiments[ExperimentName.TEMPORAL_WIDE]
    narrow = CONFIG.experiments.experiments[ExperimentName.TEMPORAL_PERMISSIONS]

    rule = representations.transform_rule(wide, CONFIG)

    assert rule is not None
    assert rule.min_prevalence == CONFIG.experiments.representation_min_prevalence
    assert representations.transform_rule(narrow, CONFIG) is None


def test_wide_experiments_differ_from_permission_experiments_only_in_features() -> None:
    experiments = CONFIG.experiments.experiments
    for wide, narrow in (
        (ExperimentName.TEMPORAL_WIDE, ExperimentName.TEMPORAL_PERMISSIONS),
        (ExperimentName.TEMPORAL_WIDE_REFERENCE, ExperimentName.TEMPORAL_REFERENCE),
    ):
        assert experiments[wide].temporal_features is TemporalFeatureSet.STATIC_WIDE
        assert (
            experiments[wide].model_copy(
                update={"temporal_features": TemporalFeatureSet.PERMISSIONS}
            )
            == experiments[narrow]
        )
        assert CONFIG.campaign_keys(wide) == tuple(
            key.model_copy(update={"experiment": wide}) for key in CONFIG.campaign_keys(narrow)
        )


def test_only_temporal_experiments_may_use_wide_features() -> None:
    controlled = CONFIG.experiments.experiments[ExperimentName.CONTROLLED_EXPOSURE]

    payload_with_wide_features = controlled.model_dump() | {
        "temporal_features": TemporalFeatureSet.STATIC_WIDE
    }
    with pytest.raises(ValidationError):
        ExperimentSpec.model_validate(payload_with_wide_features)


def test_saved_configurations_without_the_wide_release_still_load(tmp_path: Path) -> None:
    saved = Paths(tmp_path)
    for name in ConfigFile:
        target = saved.config_file(name)
        target.parent.mkdir(parents=True, exist_ok=True)
        payload = yaml.safe_load(Paths(REPO_ROOT).config_file(name).read_text())
        if name is ConfigFile.EXPERIMENTS:
            del payload["temporal_wide_release"]
            payload["experiments"] = {
                experiment: spec
                for experiment, spec in payload["experiments"].items()
                if spec.get("temporal_features") != TemporalFeatureSet.STATIC_WIDE
            }
        target.write_text(yaml.safe_dump(payload))

    assert load_config(saved).experiments.temporal_wide_release is None


def test_wide_experiments_require_a_declared_release() -> None:
    payload = CONFIG.experiments.model_dump() | {"temporal_wide_release": None}

    experiments_schema = type(CONFIG.experiments)
    with pytest.raises(ValidationError):
        experiments_schema.model_validate(payload)
