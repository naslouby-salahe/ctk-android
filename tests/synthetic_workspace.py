import gzip
from pathlib import Path
from typing import Any, cast

import numpy as np
import polars as pl
import scipy.sparse as sp
import yaml

from ctk_android.config import Config, load_config
from ctk_android.enums import (
    AndroZooColumn,
    ConfigFile,
    DatasetName,
    ExecutionMode,
    ExperimentName,
    LamdaColumn,
    SourceFile,
    WorkspaceDirectory,
)
from ctk_android.paths import Paths
from ctk_android.workflows.operations import run_plan
from ctk_android.workflows.preprocess import run_preprocess
from ctk_android.workflows.run import run_experiment
from tests.architecture.source_index import REPO_ROOT
from tests.unit.data.mcndroid_fixture import sha, write_mcndroid

ROWS = 9600
FEATURES = 64
FAMILIES = tuple(f"family-{index}" for index in range(8))
MARKETS = ("play.google.com", "anzhi", "appchina")
FIRST_YEAR = 2018
YEARS = 4
SIGNAL_WIDTH = 4
SEEDS_PER_GROUP = 2
LINKED_ENTRIES = (
    SourceFile.PROJECT_MARKER,
    SourceFile.LOCKFILE,
    WorkspaceDirectory.SOURCE,
)
SHARED_ENTRIES = (*LINKED_ENTRIES, WorkspaceDirectory.CONFIGS, WorkspaceDirectory.DATA)
PLANNED_MODES = (
    ExecutionMode.DEVELOPMENT,
    ExecutionMode.CONFIRMATORY,
    ExecutionMode.PERMUTATION_CONTROL,
    ExecutionMode.DESIGN_STUDIES,
)

Settings = dict[str, Any]


def _permissive_rule() -> Settings:
    return {
        "peer_min_fit": 5,
        "federation_min_test": 2,
        "own_domain_min_test": 1,
        "target_min_remaining_fit": 20,
        "target_min_fit": 2,
    }


def _shrink_data(settings: Settings) -> None:
    settings["expected_rows"] = ROWS
    settings["expected_features"] = FEATURES
    settings["family_selection"] = {"candidate_min_total_support": 5, "set_size": 2}
    settings["eligibility"] = {name: _permissive_rule() for name in settings["eligibility"]}
    settings["natural_scarcity"] = {
        "max_target_share": 0.9,
        "peer_min_fit": 5,
        "own_domain_min_test": 1,
    }


def _shrink_experiments(settings: Settings) -> None:
    settings["budgets"] = {"primary": 160, "low": 120, "smoke": 120}
    settings["training"] = dict(settings["smoke_training"])
    settings["operating"]["min_expected_exceedances"] = 1
    settings["novelty"]["min_known_family_rows"] = 2
    settings["fairness_grids"] = {
        "local_epochs": [2, 3],
        "finetune_epochs": [1, 2],
        "fedprox_mu": [0.01, 0.1],
    }
    settings["dose_levels"] = [0, 1, 10]
    settings["exact_dose_levels"] = [0, 2, 4]
    settings["placebo_min_malware_rows"] = 10
    settings["representation_priority_families"] = [FAMILIES[0]]
    settings["representation_contrast_families"] = [FAMILIES[2]]
    settings["representation_separate_families"] = []


def _shrink_statistics(settings: Settings) -> None:
    settings["bootstrap_resamples"] = 199
    settings["cluster_bootstrap_resamples"] = 99


def _shrink_project(settings: Settings) -> None:
    seeds = settings["seeds"]
    for name, values in seeds.items():
        seeds[name] = values[:SEEDS_PER_GROUP]
    settings["device"] = "cpu"


def _write_configs(root: Path) -> None:
    shrink = {
        ConfigFile.DATA: _shrink_data,
        ConfigFile.EXPERIMENTS: _shrink_experiments,
        ConfigFile.PROJECT: _shrink_project,
        ConfigFile.STATISTICS: _shrink_statistics,
    }
    target = Paths(root)
    (root / WorkspaceDirectory.CONFIGS).mkdir(parents=True)
    for name in ConfigFile:
        text = Paths(REPO_ROOT).config_file(name).read_text(encoding="utf-8")
        settings = cast(Settings, yaml.safe_load(text))
        if name in shrink:
            shrink[name](settings)
        target.config_file(name).write_text(
            yaml.safe_dump(settings, sort_keys=False), encoding="utf-8"
        )


def _write_lamda(paths: Paths, release: str, labels: np.ndarray, families: list[str]) -> None:
    features = np.random.default_rng(7).integers(0, 2, size=(ROWS, FEATURES), dtype=np.uint8)
    for row in np.flatnonzero(labels):
        start = FAMILIES.index(families[row]) * SIGNAL_WIDTH
        features[row, start : start + SIGNAL_WIDTH] = 1
    frame = pl.DataFrame(
        {
            LamdaColumn.HASH: [sha(index) for index in range(ROWS)],
            LamdaColumn.LABEL: labels,
            LamdaColumn.FAMILY: families,
            LamdaColumn.VT_COUNT: labels * 5,
            LamdaColumn.YEAR_MONTH: [
                f"{FIRST_YEAR + (index // 6) % YEARS}-01" for index in range(ROWS)
            ],
            **{f"feat_{index}": features[:, index] for index in range(FEATURES)},
        }
    )
    directory = paths.raw_data(DatasetName.LAMDA) / release
    (directory / "fixture").mkdir(parents=True)
    frame.write_parquet(directory / "fixture" / "small.parquet")
    pl.DataFrame(
        {
            "feature_name": [f"permission-{index}" for index in range(FEATURES)],
            "mapped_name": [f"feat_{index}" for index in range(FEATURES)],
        }
    ).write_csv(directory / SourceFile.LAMDA_FEATURE_MAPPING)


def _write_wide_release(paths: Paths, release: str) -> None:
    raw = paths.raw_data(DatasetName.LAMDA)
    matrices = raw / "NPZ_Version" / f"npz_{release}"
    hashes = raw / release / f"{FIRST_YEAR}"
    matrices.mkdir(parents=True)
    hashes.mkdir(parents=True)
    values = np.random.default_rng(11).integers(0, 2, size=(ROWS, FEATURES), dtype=np.uint8)
    sp.save_npz(matrices / f"{FIRST_YEAR}_X_train.npz", sp.csr_matrix(values))
    pl.DataFrame({LamdaColumn.HASH: [sha(index) for index in range(ROWS)]}).write_parquet(
        hashes / f"{FIRST_YEAR}_train.parquet"
    )


def _write_androzoo(paths: Paths, labels: np.ndarray) -> None:
    metadata = pl.DataFrame(
        {
            AndroZooColumn.SHA256: [sha(index).upper() for index in range(ROWS)],
            AndroZooColumn.PACKAGE: [f"fixture.{index}" for index in range(ROWS)],
            AndroZooColumn.MARKETS: [MARKETS[(index // 2) % len(MARKETS)] for index in range(ROWS)],
            AndroZooColumn.VT_DETECTION: labels * 5,
        }
    )
    archive = paths.androzoo_archive()
    archive.parent.mkdir(parents=True)
    with gzip.open(archive, "wt", encoding="utf-8") as stream:
        stream.write(metadata.write_csv())


def _link(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    target.symlink_to(source, target_is_directory=source.is_dir())


def _write_inputs(root: Path) -> Paths:
    for entry in LINKED_ENTRIES:
        _link(REPO_ROOT / entry, root / entry)
    _write_configs(root)
    paths = Paths(root)
    labels = np.arange(ROWS) % 2
    families = [
        FAMILIES[(index // 24) % len(FAMILIES)] if labels[index] else "benign"
        for index in range(ROWS)
    ]
    config = load_config(paths)
    _write_lamda(paths, config.data.lamda_release, labels, families)
    _write_wide_release(paths, config.experiments.wide_release())
    _write_androzoo(paths, labels)
    members = list(range(ROWS))
    write_mcndroid(root, {"train": members[: ROWS // 2], "test": members[ROWS // 2 :]})
    return paths


def build_preprocessed_study(root: Path) -> Paths:
    paths = _write_inputs(root)
    run_preprocess(paths, load_config(paths), False)
    return paths


def clone_study(root: Path, study: Paths) -> Paths:
    for entry in SHARED_ENTRIES:
        _link(study.root / entry, root / entry)
    paths = Paths(root)
    _link(study.preprocessing, paths.preprocessing)
    return paths


def development_experiments(config: Config) -> tuple[ExperimentName, ...]:
    return tuple(
        dict.fromkeys(key.experiment for key in config.mode_keys(ExecutionMode.DEVELOPMENT))
    )


def run_development_study(paths: Paths) -> None:
    config = load_config(paths)
    for mode in PLANNED_MODES:
        run_plan(paths, config, mode)
    for experiment in development_experiments(config):
        run_experiment(paths, config, experiment, False)
