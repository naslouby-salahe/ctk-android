from ctk_android.config import load_config
from ctk_android.enums import ExecutionMode, ExperimentName
from ctk_android.paths import Paths
from tests.architecture.source_index import REPO_ROOT

CONFIG = load_config(Paths(REPO_ROOT))
SEEDS = CONFIG.project.seeds


def test_permutation_control_seeds_are_fresh_and_disjoint_from_every_earlier_role() -> None:
    earlier = {*SEEDS.smoke, *SEEDS.development, *SEEDS.confirmatory}
    assert SEEDS.permutation_control
    assert not earlier & set(SEEDS.permutation_control)
    assert SEEDS.for_mode(ExecutionMode.PERMUTATION_CONTROL) == SEEDS.permutation_control


def test_only_declared_experiments_run_in_permutation_control_mode() -> None:
    experiments = CONFIG.experiments
    assert experiments.runs_in(
        ExperimentName.FAMILY_PERMUTATION_CONTROL, ExecutionMode.PERMUTATION_CONTROL
    )
    assert not experiments.runs_in(
        ExperimentName.CONTROLLED_EXPOSURE, ExecutionMode.PERMUTATION_CONTROL
    )


def test_permutation_control_does_not_change_an_original_experiment_run_fingerprint() -> None:
    spec = CONFIG.experiments.experiments[ExperimentName.FAMILY_PERMUTATION_CONTROL]
    assert CONFIG.run_fingerprint(
        spec, ExecutionMode.PERMUTATION_CONTROL
    ) == CONFIG.run_fingerprint(spec, ExecutionMode.CONFIRMATORY)
    assert ExecutionMode.PERMUTATION_CONTROL not in spec.modes
