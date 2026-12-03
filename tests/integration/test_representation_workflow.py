import gzip
import os
from pathlib import Path

import numpy as np
import polars as pl
import pytest

from ctk_android.config import Config, TemporalCutoffs, load_config
from ctk_android.data.cache import fingerprint_file, read_record, write_record
from ctk_android.enums import (
    Artifact,
    BudgetLevel,
    ClientId,
    Column,
    DatasetName,
    Device,
    DiagnosticColumn,
    EligibilityProfile,
    EvidenceClass,
    ExecutionMode,
    ExperimentName,
    PartitionComparisonStatus,
    PromotionBlock,
    PromotionState,
    ResultsDirectory,
    ResultsFile,
    RunStatus,
    Stage,
    TemporalPermission,
    ValidationCheck,
)
from ctk_android.experiment.planning import plan_run, planned_targets
from ctk_android.paths import Paths
from ctk_android.provenance import verify_executing_snapshot
from ctk_android.reporting.artifacts import collect_evidence, temporal_pair_matches
from ctk_android.types import (
    CtkError,
    EligibilityRule,
    InventoryEntry,
    PartitionKey,
    Provenance,
    RandomSeed,
    RunKey,
    RunManifest,
    RunProvenanceDocument,
    SourceFingerprint,
    SourceInventory,
    ValidationDocument,
)
from ctk_android.workflows.operations import run_plan
from ctk_android.workflows.preprocess import (
    representation_keys,
    representation_stages,
    run_preprocess,
)
from ctk_android.workflows.report import run_representation_study, run_temporal_report
from ctk_android.workflows.run import run_experiment
from tests.architecture.source_index import REPO_ROOT
from tests.unit.data.mcndroid_fixture import PRIMARY, write_lamda, write_mcndroid

BASE = load_config(Paths(REPO_ROOT))
LAMDA_ROWS = 2400
OVERLAP = list(range(200, 2200))
MODE = ExecutionMode.DEVELOPMENT
SEEDS = (RandomSeed(1), RandomSeed(2), RandomSeed(3))
SMALL_BUDGET = 100
NAMES = (
    ExperimentName.REPRESENTATION_LAMDA_STATIC,
    ExperimentName.REPRESENTATION_MCNDROID_STATIC,
    ExperimentName.REPRESENTATION_CALL_GRAPH,
    ExperimentName.REPRESENTATION_REPORT_JSON,
)


def _config() -> Config:
    permissive = EligibilityRule(
        peer_min_fit=20,
        federation_min_test=5,
        own_domain_min_test=2,
        target_min_remaining_fit=50,
        target_min_fit=3,
    )
    experiments = BASE.experiments.model_copy(
        update={
            "experiments": {
                name: BASE.experiments.experiments[name].model_copy(update={"modes": (MODE,)})
                for name in NAMES
            },
            "training": BASE.experiments.smoke_training,
            "budgets": {**BASE.experiments.budgets, BudgetLevel.PRIMARY: SMALL_BUDGET},
            "representation_priority_families": (PRIMARY[0],),
            "representation_contrast_families": (PRIMARY[1],),
            "representation_separate_families": (),
        }
    )
    data = BASE.data.model_copy(
        update={"eligibility": {**BASE.data.eligibility, EligibilityProfile.PRIMARY: permissive}}
    )
    seeds = BASE.project.seeds.model_copy(update={"development": SEEDS})
    return BASE.model_copy(
        update={
            "experiments": experiments,
            "data": data,
            "project": BASE.project.model_copy(update={"seeds": seeds}),
        }
    )


CONFIG = _config()


def test_temporal_preprocessing_and_planning_from_small_raw_inputs(tmp_path: Path) -> None:
    snapshot_root = os.environ.get("CTK_SYNTHETIC_SNAPSHOT")
    root = Path(snapshot_root) if snapshot_root else tmp_path
    if snapshot_root:
        assert root.resolve() == REPO_ROOT.resolve()
        assert not (root / "data").exists()
        assert not (root / "outputs").exists()
        verify_executing_snapshot(Paths(root))
    else:
        for name in ("src", "configs", "pyproject.toml", "uv.lock"):
            source = REPO_ROOT / name
            (root / name).symlink_to(source, target_is_directory=source.is_dir())
    paths = Paths(root)
    rows = 4800
    width = 64
    hashes = [f"{index:064x}" for index in range(rows)]
    labels = np.arange(rows) % 2
    years = [f"{2018 + (index // 6) % 4}-01" for index in range(rows)]
    families = [
        f"family-{(index // 24) % 4}" if labels[index] else "benign" for index in range(rows)
    ]
    features = np.random.default_rng(7).integers(0, 2, size=(rows, width), dtype=np.uint8)
    frame = pl.DataFrame(
        {
            "hash": hashes,
            "label": labels,
            "family": families,
            "vt_count": labels * 5,
            "year_month": years,
            **{f"feat_{index}": features[:, index] for index in range(width)},
        }
    )
    release = paths.raw_data(DatasetName.LAMDA) / BASE.data.lamda_release
    (release / "fixture").mkdir(parents=True)
    frame.write_parquet(release / "fixture" / "small.parquet")
    pl.DataFrame(
        {
            Column.FEATURE_NAME: list(TemporalPermission),
            Column.MAPPED_NAME: [f"feat_{index}" for index in range(len(TemporalPermission))],
        }
    ).write_csv(release / "feature_mapping.csv")
    markets = ("play.google.com", "anzhi", "appchina")
    archive = paths.androzoo_archive()
    archive.parent.mkdir(parents=True)
    metadata = pl.DataFrame(
        {
            "sha256": [value.upper() for value in hashes],
            "pkg_name": [f"fixture.{index}" for index in range(rows)],
            "markets": [markets[(index // 2) % 3] for index in range(rows)],
            "vt_detection": labels * 5,
        }
    )
    with gzip.open(archive, "wt", encoding="utf-8") as stream:
        stream.write(metadata.write_csv())
    rule = EligibilityRule(
        peer_min_fit=5,
        federation_min_test=2,
        own_domain_min_test=1,
        target_min_remaining_fit=20,
        target_min_fit=2,
    )
    data = BASE.data.model_copy(
        update={
            "expected_rows": rows,
            "expected_features": width,
            "eligibility": {**BASE.data.eligibility, EligibilityProfile.PRIMARY: rule},
            "family_selection": BASE.data.family_selection.model_copy(
                update={"candidate_min_total_support": 5, "set_size": 2}
            ),
        }
    )
    names = (
        ExperimentName.END_TO_END,
        ExperimentName.TEMPORAL_PERMISSIONS,
        ExperimentName.TEMPORAL_REFERENCE,
    )
    experiments = BASE.experiments.model_copy(
        update={
            "experiments": {
                name: BASE.experiments.experiments[name].model_copy(
                    update={"eligibility": EligibilityProfile.PRIMARY}
                )
                for name in names
            },
            "budgets": {**BASE.experiments.budgets, BudgetLevel.PRIMARY: 80},
            "training": BASE.experiments.smoke_training,
            "operating": BASE.experiments.operating.model_copy(
                update={"primary_alpha": 0.5, "alphas": (0.5,), "min_expected_exceedances": 1}
            ),
        }
    )
    project = BASE.project.model_copy(
        update={
            "seeds": BASE.project.seeds.model_copy(update={"temporal": (340,)}),
            "temporal_cutoffs": TemporalCutoffs(fit_end="2020-01", calibration_end="2021-01"),
            "temporal_alternatives": (),
            "device": Device.CPU,
        }
    )
    config = BASE.model_copy(update={"data": data, "experiments": experiments, "project": project})
    assert run_preprocess(paths, config, False)
    planned = run_plan(paths, config, ExecutionMode.TEMPORAL)
    assert len(planned) == 2
    assert all(run.status is RunStatus.COMPLETED for run in planned)
    if snapshot_root:
        from ctk_android.enums import PartitionEvidenceStatus
        from ctk_android.workflows import campaign
        from ctk_android.workflows.provisional_report import temporal_provisional_report

        chronological = run_experiment(paths, config, ExperimentName.TEMPORAL_PERMISSIONS, False)
        assert len(chronological) == 1
        assert chronological[0].status is RunStatus.COMPLETED
        reference = run_experiment(paths, config, ExperimentName.TEMPORAL_REFERENCE, False)
        assert len(reference) == 1
        assert reference[0].status is RunStatus.COMPLETED
        directory = paths.working_directory("synthetic-temporal-check")
        directory.mkdir(parents=True, exist_ok=True)
        report = temporal_provisional_report(paths, config, directory)
        assert report.completed == report.expected == 2
        assert report.status is PartitionEvidenceStatus.COMPLETE
        assert report.output_digest is not None
        campaign.preflight(
            paths,
            config,
            tuple(run.key for run in planned),
            verify_executing_snapshot(paths).digest,
        )


def _raw_workspace(root: Path) -> Paths:
    for name in ("src", "configs", "pyproject.toml", "uv.lock"):
        source = REPO_ROOT / name
        (root / name).symlink_to(source, target_is_directory=source.is_dir())
    write_lamda(root, LAMDA_ROWS, 24)
    write_mcndroid(root, {"train": OVERLAP[:1500], "test": OVERLAP[1500:]})
    paths = Paths(root)
    for dataset in (DatasetName.LAMDA, DatasetName.ANDROZOO):
        write_record(
            paths.source_file(dataset, Artifact.FINGERPRINT),
            SourceFingerprint(dataset=dataset, fingerprint="a" * 64, file_count=1, total_bytes=1),
        )
    return paths


@pytest.fixture(scope="module")
def workspace(tmp_path_factory: pytest.TempPathFactory) -> Paths:
    return _raw_workspace(tmp_path_factory.mktemp("representation"))


def test_only_the_configured_modes_and_seeds_get_representation_partitions() -> None:
    keys = representation_keys(BASE)
    assert [key.seed for key in keys] == [*BASE.project.seeds.development, *range(330, 340)]
    assert representation_keys(CONFIG) == [
        PartitionKey(seed=seed, salt=0, grouping=key.grouping, profile=key.profile)
        for seed in SEEDS
        for key in keys[:1]
    ]


def test_preprocess_builds_once_then_reuses_and_rebuilds_on_overwrite(tmp_path: Path) -> None:
    workspace = _raw_workspace(tmp_path)
    first = representation_stages(workspace, CONFIG, False)
    assert [report.reused for report in first] == [False] * (1 + len(SEEDS))
    assert first[0].stage is Stage.REPRESENTATION
    again = representation_stages(workspace, CONFIG, False)
    assert all(report.reused for report in again)
    rebuilt = representation_stages(workspace, CONFIG, True)
    assert not any(report.reused for report in rebuilt)
    stored = read_record(workspace.provenance_file(workspace.representation_dir), Provenance)
    assert stored.inputs == first[0].fingerprint


def test_preprocess_needs_the_lamda_stages(tmp_path: Path) -> None:
    paths = Paths(tmp_path)
    with pytest.raises(Exception, match="preprocess"):
        representation_stages(paths, CONFIG, False)


def test_every_representation_shares_the_partition_and_the_planned_targets(
    workspace: Paths,
) -> None:
    representation_stages(workspace, CONFIG, False)
    run_plan(workspace, CONFIG, MODE)
    for seed in SEEDS:
        planned = [
            planned_targets(workspace, RunKey(mode=MODE, experiment=name, seed=seed, salt=0))
            for name in NAMES
        ]
        assert all(item.status is RunStatus.COMPLETED for item in planned)
        assert all(item.targets == planned[0].targets for item in planned)
        assert {pair.family for pair in planned[0].targets} <= set(PRIMARY)
    one = plan_run(workspace, CONFIG, NAMES[0], MODE, SEEDS[0], 0)
    pairs = pl.read_parquet(
        workspace.representation_partition_file(one.partition, Artifact.CONTROLLED_PAIRS)
    )
    assert set(pairs[Column.FAMILY].to_list()) >= {pair.family for pair in one.targets}


def test_runs_analysis_and_promotion_gate_work_end_to_end_on_the_overlap_partition(
    workspace: Paths,
) -> None:
    representation_stages(workspace, CONFIG, False)
    run_plan(workspace, CONFIG, MODE)
    for name in NAMES:
        reports = run_experiment(workspace, CONFIG, name, overwrite=False)
        assert [report.status for report in reports] == [RunStatus.COMPLETED] * len(SEEDS)
    reused = run_experiment(workspace, CONFIG, NAMES[2], overwrite=False)
    assert all(report.reused for report in reused)
    decision = run_representation_study(workspace, CONFIG, MODE)
    assert decision.state is PromotionState.BLOCKED
    assert decision.blocks == (PromotionBlock.NOT_DESIGN_STUDIES,)
    for artifact in (
        Artifact.REPRESENTATION_RUN_INDEX,
        Artifact.REPRESENTATION_SEED_EFFECTS,
        Artifact.REPRESENTATION_EFFECTS,
        Artifact.REPRESENTATION_LEVELS,
        Artifact.REPRESENTATION_ELIGIBILITY,
    ):
        assert workspace.analysis_file(MODE, artifact).is_file(), artifact
    effects = pl.read_parquet(workspace.analysis_file(MODE, Artifact.REPRESENTATION_EFFECTS))
    assert effects["representation"].n_unique() == len(NAMES) - 1
    index = pl.read_parquet(workspace.analysis_file(MODE, Artifact.REPRESENTATION_RUN_INDEX))
    assert set(index[Column.STATUS].to_list()) == {RunStatus.COMPLETED}
    eligibility = pl.read_parquet(
        workspace.analysis_file(MODE, Artifact.REPRESENTATION_ELIGIBILITY)
    )
    assert eligibility.height == len(SEEDS) * len(PRIMARY)


def test_changing_the_prevalence_rule_rebuilds_partitions_and_marks_runs_stale(
    workspace: Paths,
) -> None:
    representation_stages(workspace, CONFIG, False)
    run_plan(workspace, CONFIG, MODE)
    run_experiment(workspace, CONFIG, NAMES[3], overwrite=False)
    fresh = collect_evidence(workspace, CONFIG, MODE, fairness=False, only=(NAMES[3],))
    statuses = dict(
        zip(
            fresh.index[Column.SEED].to_list(),
            fresh.index[Column.STATUS].to_list(),
            strict=True,
        )
    )
    assert statuses[SEEDS[0]] == RunStatus.COMPLETED
    stricter = CONFIG.model_copy(
        update={
            "experiments": CONFIG.experiments.model_copy(
                update={"representation_min_prevalence": 0.2}
            )
        }
    )
    reports = representation_stages(workspace, stricter, False)
    assert reports[0].reused
    assert not any(report.reused for report in reports[1:])
    stale = collect_evidence(workspace, stricter, MODE, fairness=False, only=(NAMES[3],))
    assert RunStatus.STALE in stale.index[Column.STATUS].to_list()


def test_temporal_permissions_use_the_standard_runner_and_bind_the_plan(tmp_path: Path) -> None:
    for name in ("src", "configs", "pyproject.toml", "uv.lock"):
        source = REPO_ROOT / name
        (tmp_path / name).symlink_to(source, target_is_directory=source.is_dir())
    paths = Paths(tmp_path)
    write_lamda(tmp_path, 4800, 64)
    assignments_file = paths.stage_file(Stage.CLIENTS, Artifact.ASSIGNMENTS)
    assignments = pl.read_parquet(assignments_file).with_columns(
        pl.when((pl.col(Column.ROW) // 2) % 3 == 0)
        .then(pl.lit("2019-01"))
        .when((pl.col(Column.ROW) // 2) % 3 == 1)
        .then(pl.lit("2020-01"))
        .otherwise(pl.lit("2021-01"))
        .alias(Column.YEAR_MONTH),
        pl.when(pl.col(Column.CLIENT) == ClientId.ANZHI)
        .then(pl.lit(ClientId.APPCHINA))
        .otherwise(pl.col(Column.CLIENT))
        .alias(Column.CLIENT),
    )
    assignments.write_parquet(assignments_file)
    mapping = paths.lamda_release_files(BASE.data.lamda_release)[-1]
    mapping.parent.mkdir(parents=True, exist_ok=True)
    pl.DataFrame(
        {
            Column.FEATURE_NAME: list(TemporalPermission),
            Column.MAPPED_NAME: [f"feat_{index}" for index in range(len(TemporalPermission))],
        }
    ).write_csv(mapping)
    write_record(
        paths.source_file(DatasetName.LAMDA, Artifact.INVENTORY),
        SourceInventory(
            entries=(
                InventoryEntry(
                    name=mapping.relative_to(paths.raw_data(DatasetName.LAMDA)).as_posix(),
                    stat="test",
                    digest=fingerprint_file(mapping),
                ),
            )
        ),
    )
    for dataset in (DatasetName.LAMDA, DatasetName.ANDROZOO):
        write_record(
            paths.source_file(dataset, Artifact.FINGERPRINT),
            SourceFingerprint(dataset=dataset, fingerprint="c" * 64, file_count=1, total_bytes=1),
        )
    name = ExperimentName.TEMPORAL_PERMISSIONS
    rule = EligibilityRule(
        peer_min_fit=5,
        federation_min_test=2,
        own_domain_min_test=1,
        target_min_remaining_fit=20,
        target_min_fit=2,
    )
    data = BASE.data.model_copy(
        update={
            "expected_features": 64,
            "eligibility": {**BASE.data.eligibility, EligibilityProfile.PRIMARY: rule},
            "family_selection": BASE.data.family_selection.model_copy(
                update={"candidate_min_total_support": 5, "set_size": 2}
            ),
        }
    )
    experiments = BASE.experiments.model_copy(
        update={
            "experiments": {
                name: BASE.experiments.experiments[name],
                ExperimentName.TEMPORAL_REFERENCE: BASE.experiments.experiments[
                    ExperimentName.TEMPORAL_REFERENCE
                ],
            },
            "training": BASE.experiments.smoke_training,
            "budgets": {**BASE.experiments.budgets, BudgetLevel.PRIMARY: 80},
            "operating": BASE.experiments.operating.model_copy(
                update={"primary_alpha": 0.5, "alphas": (0.5,), "min_expected_exceedances": 1}
            ),
        }
    )
    project = BASE.project.model_copy(
        update={
            "seeds": BASE.project.seeds.model_copy(update={"temporal": (340,)}),
            "temporal_cutoffs": TemporalCutoffs(fit_end="2020-01", calibration_end="2021-01"),
            "temporal_alternatives": (),
        }
    )
    config = BASE.model_copy(update={"data": data, "experiments": experiments, "project": project})
    planned = run_plan(paths, config, ExecutionMode.TEMPORAL)
    assert len(planned) == 2
    assert all(run.status is RunStatus.COMPLETED for run in planned)
    reports = run_experiment(paths, config, name, False)
    assert len(reports) == 1
    assert reports[0].status is RunStatus.COMPLETED
    key = reports[0].key
    manifest = read_record(paths.run_file(key, Artifact.MANIFEST), RunManifest)
    assert manifest.evidence_class is EvidenceClass.POST_HOC_DIAGNOSTIC
    assert manifest.temporal is not None
    assert set(manifest.temporal.protocol.clients) == {"appchina", "play.google.com"}
    assert manifest.temporal.family_audit == fingerprint_file(
        paths.run_file(key, Artifact.TEMPORAL_FAMILIES)
    )
    assert manifest.temporal.feature_audit == fingerprint_file(
        paths.run_file(key, Artifact.TEMPORAL_FEATURES)
    )
    assert len(manifest.arms) == 7
    assert run_experiment(paths, config, name, False)[0].reused
    assert run_temporal_report(paths, config).state is PromotionState.PROMOTED
    tradeoff = pl.read_parquet(
        paths.results_file(ResultsDirectory.TEMPORAL, Artifact.TEMPORAL_TRADEOFF)
    )
    assert not tradeoff.is_empty()
    assert tradeoff[Column.EVIDENCE_CLASS].unique().to_list() == [EvidenceClass.POST_HOC_DIAGNOSTIC]
    assert paths.results_file(ResultsDirectory.TEMPORAL, Artifact.OPERATING_CALIBRATION).is_file()
    anchored = pl.read_parquet(
        paths.results_file(ResultsDirectory.TEMPORAL, Artifact.ANCHORED_WORST_CLIENT)
    )
    assert not anchored.is_empty()
    provenance = read_record(
        paths.results_file(ResultsDirectory.TEMPORAL, ResultsFile.RUN_PROVENANCE),
        RunProvenanceDocument,
    )
    original_validations = read_record(paths.run_file(key, Artifact.VALIDATION), ValidationDocument)
    assert provenance.runs[0].validation == original_validations
    assert any(
        check.check is ValidationCheck.OPERATING_POINT_REALISED
        for check in original_validations.validations
    )
    from ctk_android.workflows import run as run_workflow
    from ctk_android.workflows.provisional_report import temporal_provisional_report

    reference_key = next(
        run.key for run in planned if run.key.experiment is ExperimentName.TEMPORAL_REFERENCE
    )
    execute_name = "_execute_run_locked"
    reference = getattr(run_workflow, execute_name)(paths, config, reference_key, False)
    assert reference.status is RunStatus.COMPLETED
    reference_manifest = read_record(paths.run_file(reference.key, Artifact.MANIFEST), RunManifest)
    assert reference_manifest.temporal is not None
    assert reference_manifest.temporal.reference is not None
    assert reference_manifest.execution is not None
    assert manifest.execution is not None
    assert not reference_manifest.execution.sources_clean
    assert not manifest.execution.sources_clean
    assert reference_manifest.execution.workspace_snapshot_digest is None
    assert manifest.execution.workspace_snapshot_digest is None
    assert run_workflow.planning.reference_manifest_matches_plan(
        paths, reference.key, reference_manifest
    )
    assert not temporal_pair_matches(reference_manifest, manifest)
    simulated_digest = "a" * 64
    simulated_reference = reference_manifest.model_copy(
        update={
            "execution": reference_manifest.execution.model_copy(
                update={"workspace_snapshot_digest": simulated_digest}
            )
        }
    )
    simulated_chronological = manifest.model_copy(
        update={
            "execution": manifest.execution.model_copy(
                update={"workspace_snapshot_digest": simulated_digest}
            )
        }
    )
    assert temporal_pair_matches(simulated_reference, simulated_chronological)
    with pytest.raises(CtkError, match="temporal targets"):
        temporal_provisional_report(paths, config, tmp_path)
    from ctk_android.reporting import partition_comparison
    from ctk_android.reporting.partition_comparison import compare_partitions

    prepared = run_workflow.prepare_temporal_permissions_locked(
        paths, config.temporal_permissions()
    )
    randomized = run_workflow.audit_matched_reference(prepared, config, reference.key.seed)
    scored_name = "_scored"
    scored = getattr(partition_comparison, scored_name)
    comparisons = compare_partitions(
        scored(paths, config, reference.key, randomized.audit.study.table),
        scored(paths, config, key, prepared.study.table),
        config.experiments.operating.primary_alpha,
        randomized.identity,
    )
    assert any(
        row[DiagnosticColumn.PARTITION_STATUS] is PartitionComparisonStatus.MATCHED
        for row in comparisons
    )
    family_audit = paths.run_file(key, Artifact.TEMPORAL_FAMILIES)
    original = family_audit.read_bytes()
    family_audit.write_bytes(original + b"changed")
    assert run_temporal_report(paths, config).state is PromotionState.BLOCKED
    with pytest.raises(CtkError):
        run_experiment(paths, config, name, False)
    family_audit.write_bytes(original)
    checkpoint = paths.run_models_file(key, manifest.arms[0])
    original_checkpoint = checkpoint.read_bytes()
    checkpoint.write_bytes(b"modified")
    assert run_temporal_report(paths, config).state is PromotionState.BLOCKED
    with pytest.raises(CtkError):
        run_experiment(paths, config, name, False)
    checkpoint.write_bytes(original_checkpoint)
    write_record(
        paths.source_file(DatasetName.ANDROZOO, Artifact.FINGERPRINT),
        SourceFingerprint(
            dataset=DatasetName.ANDROZOO, fingerprint="d" * 64, file_count=1, total_bytes=1
        ),
    )
    with pytest.raises(CtkError, match="plan"):
        run_experiment(paths, config, name, False)
