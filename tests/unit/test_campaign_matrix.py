from pathlib import Path

import pytest
from pydantic import ValidationError

from ctk_android.config import load_config
from ctk_android.data.cache import write_record, write_table
from ctk_android.enums import (
    Artifact,
    CompletionState,
    Device,
    ExecutionMode,
    ExperimentName,
    FamilySetName,
    Grouping,
    RunStatus,
    Stage,
)
from ctk_android.experiment import planning
from ctk_android.paths import Paths
from ctk_android.types import (
    EnvironmentRecord,
    ExperimentSpec,
    PartitionKey,
    Provenance,
    RunKey,
    RunManifest,
    RunStatusDocument,
)
from tests.architecture.source_index import REPO_ROOT

CONFIG = load_config(Paths(REPO_ROOT))
MATCHED_EXPERIMENTS = {
    ExperimentName.MATCHED_REPLACEMENT_PRIMARY,
    ExperimentName.MATCHED_REPLACEMENT_REPLICATION,
}
NEW_EXPERIMENTS = MATCHED_EXPERIMENTS | {
    ExperimentName.PARTITION_OUTCOME_INDEPENDENT,
    ExperimentName.TEMPORAL_PERMISSIONS,
    ExperimentName.TEMPORAL_REFERENCE,
    ExperimentName.LOCAL_HEAVY_BLEND,
    ExperimentName.FOCAL_FAMILY_ABSENCE,
    ExperimentName.TEMPORAL_WIDE,
    ExperimentName.TEMPORAL_WIDE_REFERENCE,
}
FROZEN_RUNS_PER_MODE = {
    ExecutionMode.SMOKE: 11,
    ExecutionMode.DEVELOPMENT: 65,
    ExecutionMode.CONFIRMATORY: 140,
    ExecutionMode.PERMUTATION_CONTROL: 10,
    ExecutionMode.DESIGN_STUDIES: 120,
}


@pytest.mark.parametrize(("mode", "runs"), list(FROZEN_RUNS_PER_MODE.items()))
def test_each_scope_keeps_its_frozen_run_count(mode: ExecutionMode, runs: int) -> None:
    keys = tuple(key for key in CONFIG.mode_keys(mode) if key.experiment not in NEW_EXPERIMENTS)
    assert len(keys) == runs
    assert len(set(keys)) == runs
    assert all(key.mode is mode for key in keys)


def test_the_campaign_is_every_scope_except_smoke() -> None:
    campaign = [
        key
        for name in CONFIG.experiments.experiments
        if name not in NEW_EXPERIMENTS
        for key in CONFIG.campaign_keys(name)
    ]
    assert len(campaign) == sum(
        runs for mode, runs in FROZEN_RUNS_PER_MODE.items() if mode is not ExecutionMode.SMOKE
    )
    assert not [key for key in campaign if key.mode is ExecutionMode.SMOKE]


def test_the_campaign_and_the_per_mode_plans_enumerate_the_same_runs() -> None:
    by_experiment = {
        key.model_dump_json()
        for name in CONFIG.experiments.experiments
        for key in CONFIG.experiment_keys(name)
    }
    by_mode = {key.model_dump_json() for mode in ExecutionMode for key in CONFIG.mode_keys(mode)}
    assert by_experiment == by_mode


def test_seeds_and_salts_come_from_the_configuration_only() -> None:
    keys = CONFIG.campaign_keys(ExperimentName.PARTITION_SALT_SENSITIVITY)
    assert {key.salt for key in keys} == {1, 2, 3}
    assert {key.seed for key in keys} == set(CONFIG.project.seeds.confirmatory)
    dose = CONFIG.campaign_keys(ExperimentName.EXACT_EFFECTIVE_DOSE_PRIMARY)
    assert {key.seed for key in dose} == set(CONFIG.project.seeds.exact_dose)
    controls = CONFIG.campaign_keys(ExperimentName.PLACEBO_ROBUST_PRIMARY)
    assert {key.seed for key in controls} == set(CONFIG.project.seeds.placebo_controls)
    representation = CONFIG.campaign_keys(ExperimentName.REPRESENTATION_CALL_GRAPH)
    assert {key.seed for key in representation if key.mode is ExecutionMode.DESIGN_STUDIES} == set(
        CONFIG.project.seeds.representation
    )
    temporal = CONFIG.campaign_keys(ExperimentName.TEMPORAL_PERMISSIONS)
    assert {key.seed for key in temporal} == set(CONFIG.project.seeds.temporal)
    assert {key.mode for key in temporal} == {ExecutionMode.TEMPORAL}
    reference = CONFIG.campaign_keys(ExperimentName.TEMPORAL_REFERENCE)
    assert {(key.seed, key.salt) for key in reference} == {(key.seed, key.salt) for key in temporal}


def test_temporal_configuration_cannot_silently_change_its_protocol() -> None:
    spec = CONFIG.experiments.experiments[ExperimentName.TEMPORAL_PERMISSIONS]
    assert spec.family_set is FamilySetName.TEMPORAL_FIT
    for changes in (
        {"family_set": FamilySetName.PRIMARY},
        {"grouping": Grouping.PACKAGE_ONLY},
        {"modes": (ExecutionMode.DESIGN_STUDIES,)},
        {"learners": ()},
    ):
        altered_protocol = {**spec.model_dump(), **changes}
        with pytest.raises(ValidationError, match="fixed protocol"):
            ExperimentSpec.model_validate(altered_protocol)
    reference = CONFIG.experiments.experiments[ExperimentName.TEMPORAL_REFERENCE]
    salted_reference = {**reference.model_dump(), "salts": (1,)}
    with pytest.raises(ValidationError, match="fixed protocol"):
        ExperimentSpec.model_validate(salted_reference)


def test_status_reports_every_campaign_experiment_as_missing_before_any_run(
    tmp_path: Path,
) -> None:
    status = planning.campaign_status(Paths(tmp_path), CONFIG)
    assert {item.experiment for item in status.experiments} == {
        name for name in CONFIG.experiments.experiments if CONFIG.experiments.campaign_modes(name)
    }
    assert ExperimentName.END_TO_END not in {item.experiment for item in status.experiments}
    assert status.total.expected == sum(item.counts.expected for item in status.experiments)
    assert status.total.missing == status.total.expected
    assert status.total.completed == 0
    assert status.total.state is CompletionState.INCOMPLETE
    assert not (tmp_path / "outputs").exists()


def _write_run(paths: Paths, key: RunKey, status: RunStatus, complete: bool) -> None:
    write_record(
        paths.run_file(key, Artifact.STATUS), RunStatusDocument(status=status, reason=None)
    )
    if complete:
        spec = CONFIG.experiments.experiments[key.experiment]
        write_record(
            paths.run_file(key, Artifact.MANIFEST),
            RunManifest(
                key=key,
                partition=PartitionKey(
                    seed=key.seed,
                    salt=key.salt,
                    grouping=spec.grouping,
                    profile=spec.eligibility,
                    selection=spec.partition_selection,
                ),
                targets=(),
                arms=(),
                budget=1,
                training="a" * 64,
                config="b" * 64,
                provenance=Provenance(stage=Stage.RUNS, inputs="c" * 64),
                environment=EnvironmentRecord(
                    python="test",
                    platform="test",
                    torch="test",
                    numpy="test",
                    polars="test",
                    scikit_learn="test",
                    device=Device.CPU,
                ),
                status=status,
            ),
        )
        for file in (
            paths.run_file(key, Artifact.VALIDATION),
            paths.provenance_file(paths.run_dir(key)),
        ):
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text("{}", encoding="utf-8")
        import polars as pl

        write_table(pl.DataFrame(), paths.run_metric_file(key, Artifact.SUMMARY))


def test_status_distinguishes_completed_failed_invalid_and_missing_runs(tmp_path: Path) -> None:
    paths = Paths(tmp_path)
    experiment = ExperimentName.NATURAL_SCARCITY
    keys = CONFIG.campaign_keys(experiment)
    _write_run(paths, keys[0], RunStatus.COMPLETED, complete=True)
    _write_run(paths, keys[1], RunStatus.FAILED_VALIDATION, complete=True)
    _write_run(paths, keys[2], RunStatus.COMPLETED, complete=False)
    paths.run_file(keys[3], Artifact.STATUS).parent.mkdir(parents=True)
    paths.run_file(keys[3], Artifact.STATUS).write_text("not json", encoding="utf-8")
    _write_run(paths, keys[4], RunStatus.INFEASIBLE, complete=False)

    status = planning.campaign_status(paths, CONFIG)
    counts = next(item.counts for item in status.experiments if item.experiment is experiment)
    assert counts.expected == len(keys)
    assert (counts.completed, counts.failed, counts.invalid, counts.infeasible) == (1, 1, 2, 1)
    assert counts.missing == len(keys) - 5
    assert counts.state is CompletionState.ATTENTION
    assert status.total.state is CompletionState.ATTENTION


def test_matched_replacement_adds_two_isolated_controls() -> None:
    keys = [key for name in MATCHED_EXPERIMENTS for key in CONFIG.campaign_keys(name)]
    assert len(keys) == 2 * len(CONFIG.project.seeds.placebo_controls)
    assert all(key.mode is ExecutionMode.DESIGN_STUDIES for key in keys)
    assert len(set(keys)) == len(keys)


def test_local_heavy_blend_has_separate_development_and_confirmation_runs() -> None:
    keys = CONFIG.campaign_keys(ExperimentName.LOCAL_HEAVY_BLEND)
    assert {key.seed for key in keys if key.mode is ExecutionMode.DEVELOPMENT} == set(
        CONFIG.project.seeds.development
    )
    assert {key.seed for key in keys if key.mode is ExecutionMode.CONFIRMATORY} == set(
        CONFIG.project.seeds.personalization_confirmatory
    )
    assert set(CONFIG.project.seeds.personalization_confirmatory).isdisjoint(
        CONFIG.project.seeds.confirmatory
    )


def test_matched_control_requires_composition_artifact_to_be_complete(tmp_path: Path) -> None:
    paths = Paths(tmp_path)
    key = CONFIG.campaign_keys(ExperimentName.MATCHED_REPLACEMENT_PRIMARY)[0]
    _write_run(paths, key, RunStatus.COMPLETED, complete=True)
    assert not planning.run_state(paths, key).intact
    artifact = paths.run_file(key, Artifact.REPLACEMENT_DIAGNOSTICS)
    artifact.write_bytes(b"diagnostic")
    assert planning.run_state(paths, key).intact


def test_independent_partition_sensitivity_uses_original_seeds_in_design_studies() -> None:
    keys = CONFIG.campaign_keys(ExperimentName.PARTITION_OUTCOME_INDEPENDENT)
    assert {key.mode for key in keys} == {ExecutionMode.DESIGN_STUDIES}
    assert {key.seed for key in keys} == set(CONFIG.project.seeds.confirmatory)
    assert {key.salt for key in keys} == {0}
