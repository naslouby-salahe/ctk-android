from pathlib import Path

import numpy as np
import polars as pl
import pytest

from ctk_android.config import load_config
from ctk_android.data.partitions import assign_roles, study_table
from ctk_android.enums import Column, EligibilityProfile, FamilyLabelSource, Grouping, SplitRole
from ctk_android.paths import Paths
from ctk_android.types import PartitionKey, RandomSeed
from tests.architecture.source_index import REPO_ROOT

CONFIG = load_config(Paths(REPO_ROOT)).data
KEY = PartitionKey(
    seed=RandomSeed(3), salt=0, grouping=Grouping.COMPONENT, profile=EligibilityProfile.PRIMARY
)
GROUPS = np.random.default_rng(0).integers(0, 400, size=6000).astype(np.int64)
GROUP_TOLERANCE = 0.05


@pytest.mark.parametrize("grouping", list(Grouping))
@pytest.mark.parametrize("labels", list(FamilyLabelSource))
def test_projected_identities_preserve_study_table(
    grouping: Grouping, labels: FamilyLabelSource
) -> None:
    assignments = pl.DataFrame(
        {
            Column.ROW: [0, 1, 2, 3],
            Column.SHA256: ["a", "b", "c", "d"],
            Column.PACKAGE: ["p", "q", "r", "s"],
            Column.CLIENT: ["a", "a", "b", "b"],
            Column.LABEL: [0, 1, 1, 0],
            Column.FAMILY: ["", "alpha", "beta", ""],
        }
    )
    identities = pl.DataFrame(
        {
            Column.ROW: [0, 1, 2, 3],
            Column.SHA256: ["a", "b", "c", "d"],
            Column.PACKAGE_ID: [0, 1, 2, 2],
            Column.FEATURE_ID: [0, 1, 1, 2],
            Column.COMPONENT: [0, 1, 1, 1],
        }
    )
    projected = identities.drop(Column.SHA256)
    roles = pl.DataFrame({Column.ROW: [0, 1, 2, 3], Column.ROLE: ["fit", "fit", "test", "test"]})
    key = KEY.model_copy(update={"grouping": grouping})
    original = study_table(assignments, identities, roles, key, CONFIG, labels, RandomSeed(1))
    reduced_assignments = assignments.select(Column.ROW, Column.LABEL, Column.FAMILY, Column.CLIENT)
    reduced = study_table(reduced_assignments, projected, roles, key, CONFIG, labels, RandomSeed(1))
    assert reduced.equals(original.select(reduced.columns))


def test_a_group_is_never_split_across_roles() -> None:
    roles = assign_roles(GROUPS, KEY, 0, CONFIG)
    frame = pl.DataFrame({"group": GROUPS, "role": roles})
    per_group = frame.group_by("group").agg(pl.col("role").n_unique().alias("roles"))
    assert per_group["roles"].max() == 1


def test_role_proportions_follow_the_configured_split() -> None:
    roles = assign_roles(GROUPS, KEY, 0, CONFIG)
    share = roles.value_counts().with_columns(pl.col("count") / GROUPS.size)
    expected = {
        SplitRole.FIT: CONFIG.partition.fit,
        SplitRole.CALIBRATION: CONFIG.partition.calibration,
        SplitRole.TEST: CONFIG.partition.test,
    }
    for row in share.iter_rows(named=True):
        assert abs(row["count"] - expected[SplitRole(row["role"])]) < GROUP_TOLERANCE


def test_roles_are_deterministic_and_seed_dependent() -> None:
    first = assign_roles(GROUPS, KEY, 0, CONFIG)
    assert first.equals(assign_roles(GROUPS, KEY, 0, CONFIG))
    other = PartitionKey(
        seed=RandomSeed(4), salt=0, grouping=Grouping.COMPONENT, profile=EligibilityProfile.PRIMARY
    )
    assert not first.equals(assign_roles(GROUPS, other, 0, CONFIG))


def test_matched_temporal_reference_preserves_population_features_and_identity_groups() -> None:
    from ctk_android.data.partitions import matched_temporal_reference
    from ctk_android.types import StudyData

    components = np.repeat(np.arange(300), 2)
    chronological_roles = (
        [SplitRole.FIT] * 180 + [SplitRole.CALIBRATION] * 120 + [SplitRole.TEST] * 300
    )
    table = pl.DataFrame(
        {
            Column.COMPONENT: components,
            Column.ROLE: chronological_roles,
            Column.ROW: np.arange(600),
            Column.CLIENT: ["market"] * 600,
        }
    )
    features = np.arange(1200, dtype=np.float32).reshape(600, 2)
    study = StudyData(table=table, features=features)
    reference = matched_temporal_reference(study, KEY, CONFIG)
    assert reference.table.drop(Column.ROLE).equals(table.drop(Column.ROLE))
    assert reference.features is study.features
    assert reference.table.equals(matched_temporal_reference(study, KEY, CONFIG).table)
    other = KEY.model_copy(update={"seed": RandomSeed(4)})
    assert not reference.table[Column.ROLE].equals(
        matched_temporal_reference(study, other, CONFIG).table[Column.ROLE]
    )
    assert not reference.table[Column.ROLE].equals(table[Column.ROLE])
    assert (
        reference.table.group_by(Column.COMPONENT)
        .agg(pl.col(Column.ROLE).n_unique())
        .select(pl.col(Column.ROLE).max())
        .item()
        == 1
    )
    assert [reference.table.filter(pl.col(Column.ROLE) == role).height for role in SplitRole] == [
        360,
        120,
        120,
    ]


def test_matched_temporal_reference_rejects_cross_role_identities() -> None:
    from ctk_android.data.partitions import matched_temporal_reference
    from ctk_android.types import CtkError, StudyData

    study = StudyData(
        table=pl.DataFrame(
            {
                Column.COMPONENT: [0, 0, 1],
                Column.ROLE: list(SplitRole),
                Column.ROW: [0, 1, 2],
                Column.CLIENT: ["market"] * 3,
            }
        ),
        features=np.zeros((3, 2), dtype=np.float32),
    )
    with pytest.raises(CtkError, match="aligned, isolated"):
        matched_temporal_reference(study, KEY, CONFIG)


def test_reference_audit_checks_fixed_targets_and_absent_family_budget(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from ctk_android.config import Config
    from ctk_android.data.cache import read_record
    from ctk_android.data.partitions import audit_temporal_reference, temporal_protocol_checks
    from ctk_android.enums import (
        Artifact,
        BudgetLevel,
        ClientId,
        ExecutionMode,
        ExperimentName,
        ExposureCondition,
        Learner,
        RunStatus,
        Stage,
        TemporalLayout,
        TemporalPermission,
        ValidationCheck,
    )
    from ctk_android.experiment import planning
    from ctk_android.types import (
        ArmKey,
        CtkError,
        PlannedTargets,
        PlanSummary,
        Provenance,
        RunKey,
        RunManifest,
        RunStatusDocument,
        StudyData,
        TargetPair,
        TemporalCandidateSpec,
        TemporalPreparedStudy,
        TemporalReferenceClientSupport,
        TemporalReferenceTargetSupport,
        ValidationRecord,
        WorkingSourceFile,
    )
    from ctk_android.workflows import operations
    from ctk_android.workflows import run as run_workflow
    from ctk_android.workflows.operations import audit_matched_reference

    config = load_config(Paths(REPO_ROOT))
    rule = config.data.eligibility[EligibilityProfile.PRIMARY].model_copy(
        update={
            "target_min_fit": 1,
            "peer_min_fit": 1,
            "federation_min_test": 1,
            "target_min_remaining_fit": 1,
            "own_domain_min_test": 2,
        }
    )
    data = config.data.model_copy(
        update={"eligibility": {**config.data.eligibility, EligibilityProfile.PRIMARY: rule}}
    )
    experiments = config.experiments.model_copy(
        update={
            "training": config.experiments.training.model_copy(update={"min_rows_per_class": 1}),
            "operating": config.experiments.operating.model_copy(
                update={"alphas": (0.5,), "min_expected_exceedances": 1}
            ),
            "budgets": {**config.experiments.budgets, BudgetLevel.PRIMARY: 3},
        }
    )
    config = config.model_copy(update={"data": data, "experiments": experiments})
    rows: list[tuple[ClientId, SplitRole, int, str | None]] = []
    for client in (ClientId.ANZHI, ClientId.APPCHINA):
        rows.extend(
            (client, role, label, family)
            for role, label, family in (
                (SplitRole.FIT, 0, None),
                (SplitRole.FIT, 0, None),
                (SplitRole.FIT, 1, "alpha"),
                (SplitRole.FIT, 1, "other"),
                (SplitRole.CALIBRATION, 0, None),
                (SplitRole.CALIBRATION, 0, None),
                (SplitRole.TEST, 0, None),
                (SplitRole.TEST, 1, "alpha"),
                (SplitRole.TEST, 1, "alpha"),
                (SplitRole.TEST, 1, "other"),
            )
        )
    table = pl.DataFrame(
        rows, schema=[Column.CLIENT, Column.ROLE, Column.LABEL, Column.FAMILY], orient="row"
    )
    study = StudyData(table=table, features=np.zeros((len(rows), 10), dtype=np.uint8))
    target = TargetPair(client=ClientId.ANZHI, family="alpha")
    audit = audit_temporal_reference(study, (target,), config)
    assert audit.ready
    assert audit.clients[Column.FIT_BENIGN].to_list() == [2, 2]
    assert audit.clients[Column.FIT_MALWARE].to_list() == [1, 1]
    assert audit.clients[Column.CALIBRATION_BENIGN].to_list() == [2, 2]
    assert audit.targets[Column.PEER_FIT_ROWS].to_list() == [1]
    assert audit.targets[Column.FEDERATION_TEST_ROWS].to_list() == [4]
    assert audit.targets[Column.TARGET_TEST_ROWS].to_list() == [2]
    assert audit.targets[Column.TEMPORAL_OWN_EVALUABLE][0]
    stricter_rule = rule.model_copy(update={"own_domain_min_test": 3})
    stricter_data = data.model_copy(
        update={"eligibility": {**data.eligibility, EligibilityProfile.PRIMARY: stricter_rule}}
    )
    no_own = audit_temporal_reference(
        study, (target,), config.model_copy(update={"data": stricter_data})
    )
    assert not no_own.ready
    assert not no_own.targets[Column.TEMPORAL_OWN_EVALUABLE][0]
    missing = audit_temporal_reference(
        study, (target, TargetPair(client=ClientId.APPCHINA, family="missing")), config
    )
    assert missing.targets.height == 2
    assert not missing.ready
    assert missing.targets[Column.ELIGIBLE].to_list() == [True, False]
    aligned = table.with_row_index(Column.ROW).with_columns(
        pl.col(Column.ROW).alias(Column.REPRESENTATION_ROW),
        pl.col(Column.ROW).alias(Column.COMPONENT),
    )
    prepared = TemporalPreparedStudy(
        study=StudyData(table=aligned, features=study.features),
        targets=(target,),
        protocol=TemporalCandidateSpec(
            layout=TemporalLayout.MARKET,
            fit_end="2018-01",
            calibration_end="2019-01",
            clients=(ClientId.ANZHI, ClientId.APPCHINA),
        ),
        families=pl.DataFrame({Column.CLIENT: [target.client], Column.FAMILY: [target.family]}),
        features=pl.DataFrame({Column.FEATURE_NAME: list(TemporalPermission)}),
        validations=tuple(
            ValidationRecord(check=check, passed=True, detail="valid")
            for check in temporal_protocol_checks()
        ),
        config=config.temporal_permissions().fingerprint(),
        inputs=(WorkingSourceFile(name="input", digest="a" * 64),),
    )
    reference = audit_matched_reference(prepared, config, RandomSeed(3))
    assert {record.check for record in reference.audit.validations} == {
        ValidationCheck.REFERENCE_POPULATION,
        ValidationCheck.REFERENCE_GROUP_ISOLATION,
        ValidationCheck.REFERENCE_FEATURES,
        ValidationCheck.REFERENCE_SUPPORT,
    }
    assert ValidationCheck.TEMPORAL_CHRONOLOGY not in {
        record.check for record in reference.audit.validations
    }
    clients = tuple(
        TemporalReferenceClientSupport.model_validate(row)
        for row in reference.audit.clients.to_dicts()
    )
    targets = tuple(
        TemporalReferenceTargetSupport.model_validate(row)
        for row in reference.audit.targets.select(
            Column.CLIENT,
            Column.FAMILY,
            Column.TARGET_FIT_ROWS,
            Column.PEER_FIT_ROWS,
            Column.FEDERATION_TEST_ROWS,
            Column.TARGET_TEST_ROWS,
            Column.ELIGIBLE,
            Column.TEMPORAL_OWN_EVALUABLE,
        ).to_dicts()
    )
    assert len(clients) == 2
    assert len(targets) == 1
    planned = planning.plan_run(
        Paths(REPO_ROOT),
        config,
        ExperimentName.TEMPORAL_REFERENCE,
        ExecutionMode.TEMPORAL,
        RandomSeed(3),
        0,
        prepared,
        reference,
    )
    assert planned.targets == prepared.targets
    assert planned.status is (
        RunStatus.COMPLETED if reference.audit.ready else RunStatus.INFEASIBLE
    )
    with pytest.raises(CtkError, match="temporal"):
        planning.plan_run(
            Paths(REPO_ROOT),
            config,
            ExperimentName.TEMPORAL_REFERENCE,
            ExecutionMode.TEMPORAL,
            RandomSeed(4),
            0,
            prepared,
            reference,
        )
    first = reference.identity
    assert first == audit_matched_reference(prepared, config, RandomSeed(3)).identity
    other = audit_matched_reference(prepared, config, RandomSeed(4)).identity
    assert first.population_digest == other.population_digest
    assert first.chronological_assignment_digest == other.chronological_assignment_digest
    assert first.randomized_assignment_digest != other.randomized_assignment_digest
    changed = prepared.model_copy(
        update={"inputs": (WorkingSourceFile(name="input", digest="b" * 64),)}
    )
    assert (
        first.input_digest
        != audit_matched_reference(changed, config, RandomSeed(3)).identity.input_digest
    )
    modified_features = np.zeros((len(rows), 10), dtype=np.uint8)
    modified_features[0, 0] = 1
    altered = prepared.model_copy(
        update={"study": StudyData(table=aligned, features=modified_features)}
    )
    assert (
        first.feature_digest
        != audit_matched_reference(altered, config, RandomSeed(3)).identity.feature_digest
    )
    bad_config = prepared.model_copy(update={"config": "bad"})
    with pytest.raises(CtkError, match="permission matrix and configuration"):
        audit_matched_reference(bad_config, config, RandomSeed(3))
    without_validations = prepared.model_copy(update={"validations": ()})
    with pytest.raises(CtkError, match="permission matrix and configuration"):
        audit_matched_reference(without_validations, config, RandomSeed(3))
    without_targets = prepared.model_copy(update={"targets": ()})
    with pytest.raises(CtkError, match="permission matrix and configuration"):
        audit_matched_reference(without_targets, config, RandomSeed(3))
    modified_features[0, 0] = 2
    with pytest.raises(CtkError, match="permission matrix and configuration"):
        audit_matched_reference(altered, config, RandomSeed(3))
    keys = (
        RunKey(
            mode=ExecutionMode.TEMPORAL,
            experiment=ExperimentName.TEMPORAL_PERMISSIONS,
            seed=RandomSeed(3),
            salt=0,
        ),
        RunKey(
            mode=ExecutionMode.TEMPORAL,
            experiment=ExperimentName.TEMPORAL_REFERENCE,
            seed=RandomSeed(3),
            salt=0,
        ),
    )
    monkeypatch.setattr(Config, "mode_keys", lambda *_: keys)
    monkeypatch.setattr(operations, "executing_snapshot_digest", lambda *_: None)
    monkeypatch.setattr(operations, "working_source_digest", lambda *_: "a" * 64)
    monkeypatch.setattr(operations, "temporal_input_inventory", lambda *_: prepared.inputs)
    monkeypatch.setattr(operations, "prepare_temporal_permissions_locked", lambda *_: prepared)
    paths = Paths(tmp_path)
    planned_runs = operations.run_plan(paths, config, ExecutionMode.TEMPORAL)
    summary = read_record(paths.plan_file(ExecutionMode.TEMPORAL, Artifact.PLAN), PlanSummary)
    assert len(planned_runs) == 2
    assert len(summary.temporal_references) == 1
    assert summary.temporal_references[0].identity == first
    assert summary.temporal_references[0].feasible == reference.audit.ready
    assert len(summary.temporal_references[0].clients) == 2
    assert len(summary.temporal_references[0].targets) == 1
    assert summary.temporal_references[0].validations == reference.audit.validations
    ready_reference = reference.model_copy(
        update={"audit": reference.audit.model_copy(update={"ready": True})}
    )
    saved_reference = planning.temporal_reference_plan(ready_reference)
    monkeypatch.setattr(
        planning,
        "read_record",
        lambda *_: summary.model_copy(update={"temporal_references": (saved_reference,)}),
    )
    monkeypatch.setattr(
        planning,
        "planned_targets",
        lambda *_: PlannedTargets(status=RunStatus.COMPLETED, targets=prepared.targets),
    )
    planning.require_temporal_reference_plan(paths, keys[1], ready_reference)
    monkeypatch.setattr(run_workflow, "prepare_temporal_permissions_locked", lambda *_: prepared)
    monkeypatch.setattr(run_workflow, "audit_matched_reference", lambda *_: ready_reference)
    chosen_temporal, chosen_reference = run_workflow.prepare_temporal_for_run(
        paths, config, keys[1], prepared.targets
    )
    assert chosen_reference is not None
    assert chosen_temporal is prepared
    assert chosen_reference is ready_reference
    assert chosen_reference.audit.study.table[Column.ROLE].equals(
        ready_reference.audit.study.table[Column.ROLE]
    )
    with pytest.raises(CtkError, match="temporal targets"):
        run_workflow.prepare_temporal_for_run(paths, config, keys[1], ())
    stale = ready_reference.model_copy(
        update={"identity": ready_reference.identity.model_copy(update={"feature_digest": "stale"})}
    )
    with pytest.raises(CtkError, match="plan"):
        planning.require_temporal_reference_plan(paths, keys[1], stale)
    changed_audit = ready_reference.model_copy(
        update={
            "audit": ready_reference.audit.model_copy(
                update={"clients": ready_reference.audit.clients.head(1)}
            )
        }
    )
    with pytest.raises(CtkError, match="plan"):
        planning.require_temporal_reference_plan(paths, keys[1], changed_audit)
    provenance = Provenance(stage=Stage.RUNS, inputs="a" * 64)
    monkeypatch.setattr(planning, "require_temporal_reference_plan", lambda *_: None)
    monkeypatch.setattr(run_workflow, "audit_matched_reference", audit_matched_reference)
    monkeypatch.setattr(run_workflow, "run_provenance", lambda *_: provenance)
    for file in paths.run_artifact_files(keys[1], ()):
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(b"synthetic")
    recorded = run_workflow.write_temporal_provenance(
        paths, config, keys[1], prepared.targets, provenance, prepared, (), reference
    )
    assert recorded.reference == reference.identity
    assert recorded.reference_validations == reference.audit.validations
    assert recorded.validations == prepared.validations
    assert recorded.reference_client_audit
    assert recorded.reference_target_audit
    assert len(recorded.outputs) == len(paths.run_artifact_files(keys[1], ()))
    changed_features = np.zeros((len(rows), 10), dtype=np.uint8)
    changed_features[0, 0] = 1
    changed_preparation = prepared.model_copy(
        update={"study": StudyData(table=aligned, features=changed_features)}
    )
    with pytest.raises(CtkError, match="temporal targets"):
        run_workflow.write_temporal_provenance(
            paths, config, keys[1], prepared.targets, provenance, changed_preparation, (), reference
        )
    arms = (
        *(
            ArmKey(learner=learner, condition=condition, dose=None)
            for learner in (Learner.CENTRAL, Learner.FEDAVG)
            for condition in (
                ExposureCondition.PEER_PRESENT,
                ExposureCondition.FAMILY_ABSENT_EVERYWHERE,
                ExposureCondition.FULL_EXPOSURE,
            )
        ),
        ArmKey(learner=Learner.LOCAL, condition=ExposureCondition.PEER_PRESENT, dose=None),
    )
    for file in paths.run_artifact_files(keys[1], arms):
        file.parent.mkdir(parents=True, exist_ok=True)
        if not file.exists():
            file.write_bytes(b"synthetic")
    recorded = run_workflow.write_temporal_provenance(
        paths, config, keys[1], prepared.targets, provenance, prepared, arms, reference
    )
    paths.run_file(keys[1], Artifact.STATUS).write_bytes(b"status")
    paths.run_file(keys[1], Artifact.MANIFEST).write_bytes(b"manifest")
    paths.provenance_file(paths.run_dir(keys[1])).write_bytes(b"provenance")
    manifest = RunManifest.model_construct(
        key=keys[1],
        status=RunStatus.COMPLETED,
        arms=arms,
        targets=prepared.targets,
        temporal=recorded,
        outputs=recorded.outputs,
        inputs=prepared.inputs,
    )
    monkeypatch.setattr(
        planning,
        "read_record",
        lambda _file, record_type: (
            RunStatusDocument(status=RunStatus.COMPLETED, reason=None)
            if record_type is RunStatusDocument
            else summary.model_copy(update={"temporal_references": (saved_reference,)})
            if record_type is PlanSummary
            else manifest
        ),
    )
    assert not planning.run_state(paths, keys[1]).intact
    recorded = recorded.model_copy(
        update={
            "reference_validations": tuple(
                record.model_copy(update={"passed": True})
                for record in recorded.reference_validations
            )
        }
    )
    manifest = manifest.model_copy(update={"temporal": recorded})
    saved_reference = saved_reference.model_copy(
        update={"validations": recorded.reference_validations}
    )
    assert planning.run_state(paths, keys[1]).intact
    assert planning.reference_manifest_matches_plan(paths, keys[1], manifest)
    wrong_key = keys[1].model_copy(update={"salt": 1})
    assert not planning.reference_manifest_matches_plan(paths, wrong_key, manifest)
    assert not planning.reference_manifest_matches_plan(
        paths, keys[1], manifest.model_copy(update={"key": wrong_key})
    )
    changed_inputs = recorded.model_copy(update={"inputs": ()})
    assert not planning.reference_manifest_matches_plan(
        paths, keys[1], manifest.model_copy(update={"temporal": changed_inputs})
    )
    assert not planning.reference_manifest_matches_plan(
        paths, keys[1], manifest.model_copy(update={"inputs": ()})
    )
    roles_file = paths.run_file(keys[1], Artifact.TEMPORAL_SOURCE_ROLES)
    roles_bytes = roles_file.read_bytes()
    pl.read_parquet(roles_file).with_columns(
        pl.lit(SplitRole.TEST).alias(Column.ROLE)
    ).write_parquet(roles_file)
    assert not planning.reference_manifest_matches_plan(paths, keys[1], manifest)
    roles_file.write_bytes(roles_bytes)
    paths.run_file(keys[1], Artifact.TEMPORAL_REFERENCE_CLIENTS).write_bytes(b"tampered")
    assert not planning.run_state(paths, keys[1]).intact
    assert not planning.reference_manifest_matches_plan(paths, keys[1], manifest)


def test_temporal_partition_quarantines_crossing_and_invalid_identity_groups() -> None:
    from ctk_android.config import TemporalCutoffs
    from ctk_android.data.partitions import temporal_partition
    from ctk_android.enums import TemporalRole

    assignments = pl.DataFrame(
        {
            Column.ROW: list(range(9)),
            Column.YEAR_MONTH: [
                "2019-12",
                "2020-01",
                "2020-12",
                "2021-01",
                "2019-11",
                "2021-02",
                None,
                "2020-13",
                "2018-01",
            ],
        }
    )
    identities = pl.DataFrame(
        {Column.ROW: list(range(8)), Column.COMPONENT: [0, 1, 2, 3, 4, 4, 5, 6]}
    )
    cutoffs = TemporalCutoffs(fit_end="2020-01", calibration_end="2021-01")
    result = temporal_partition(assignments, identities, cutoffs).sort(Column.ROW)
    assert result[Column.TEMPORAL_ROLE].to_list() == [
        SplitRole.FIT,
        SplitRole.CALIBRATION,
        SplitRole.CALIBRATION,
        SplitRole.TEST,
        TemporalRole.QUARANTINE,
        TemporalRole.QUARANTINE,
        TemporalRole.QUARANTINE,
        TemporalRole.QUARANTINE,
        TemporalRole.QUARANTINE,
    ]


def test_temporal_cutoffs_reject_invalid_or_unordered_months() -> None:
    from pydantic import ValidationError

    from ctk_android.config import TemporalCutoffs

    with pytest.raises(ValidationError):
        TemporalCutoffs(fit_end="2020-13", calibration_end="2021-01")
    with pytest.raises(ValidationError):
        TemporalCutoffs(fit_end="2021-01", calibration_end="2021-01")


def test_temporal_partition_rejects_duplicate_identity_rows() -> None:
    from ctk_android.config import TemporalCutoffs
    from ctk_android.data.partitions import temporal_partition

    assignments = pl.DataFrame({Column.ROW: [0], Column.YEAR_MONTH: ["2019-01"]})
    identities = pl.DataFrame({Column.ROW: [0, 0], Column.COMPONENT: [1, 2]})
    with pytest.raises(ValueError, match="identity rows must be unique"):
        temporal_partition(
            assignments,
            identities,
            TemporalCutoffs(fit_end="2020-01", calibration_end="2021-01"),
        )


def test_temporal_layout_selects_a_supported_merged_market_subset() -> None:
    from ctk_android.config import load_config
    from ctk_android.data.partitions import temporal_layout_audit
    from ctk_android.enums import BudgetLevel, ClientId, Market, TemporalLayout

    full = load_config(Paths(REPO_ROOT))
    operating = full.experiments.operating.model_copy(
        update={"alphas": (0.5,), "min_expected_exceedances": 1}
    )
    experiments = full.experiments.model_copy(
        update={
            "operating": operating,
            "budgets": {**full.experiments.budgets, BudgetLevel.PRIMARY: 2},
        }
    )
    project = full.project.model_copy(update={"temporal_alternatives": ()})
    config = full.model_copy(update={"experiments": experiments, "project": project})
    rows: list[tuple[ClientId, str, int]] = []
    for client in (ClientId.PLAY_EARLY, ClientId.APPCHINA, ClientId.ANZHI):
        rows.extend((client, "2019-01", label) for label in (0, 0, 1, 1))
    for client in (ClientId.PLAY_LATE, ClientId.APPCHINA):
        rows.extend((client, "2020-01", 0) for _ in range(2))
        rows.extend((client, "2021-01", label) for label in (0, 1))
    rows.extend((ClientId.ANZHI, "2021-01", label) for label in (0, 1))
    frame = pl.DataFrame(
        rows, schema=[Column.CLIENT, Column.YEAR_MONTH, Column.LABEL], orient="row"
    ).with_row_index(Column.ROW)
    identities = frame.select(Column.ROW).with_columns(pl.col(Column.ROW).alias(Column.COMPONENT))
    audit = temporal_layout_audit(frame, identities, config)
    chosen = audit.filter(pl.col(Column.TEMPORAL_SELECTED))
    assert set(chosen[Column.TEMPORAL_CLIENT]) == {Market.GOOGLE_PLAY, ClientId.APPCHINA}
    assert set(chosen[Column.TEMPORAL_SELECTED_LAYOUT]) == {TemporalLayout.SUBSET}
    assert (
        audit.filter(pl.col(Column.TEMPORAL_LAYOUT) == TemporalLayout.ORIGINAL)[
            Column.TEMPORAL_SELECTED
        ].sum()
        == 0
    )


def test_temporal_layout_reports_infeasible_when_all_dates_are_invalid() -> None:
    from ctk_android.data.partitions import temporal_layout_audit
    from ctk_android.enums import ClientId, TemporalLayout

    config = load_config(Paths(REPO_ROOT))
    assignments = pl.DataFrame(
        {
            Column.ROW: [0],
            Column.CLIENT: [ClientId.ANZHI],
            Column.YEAR_MONTH: [None],
            Column.LABEL: [0],
        },
        schema_overrides={Column.YEAR_MONTH: pl.String},
    )
    identities = pl.DataFrame({Column.ROW: [0], Column.COMPONENT: [0]})
    result = temporal_layout_audit(assignments, identities, config)
    assert result[Column.TEMPORAL_SELECTED_LAYOUT].to_list() == [TemporalLayout.INFEASIBLE]
    assert result[Column.TEMPORAL_QUARANTINED_ROWS].to_list() == [1]


def test_temporal_families_are_selected_without_using_test_family_labels() -> None:
    from ctk_android.data.partitions import temporal_family_audit
    from ctk_android.enums import ClientId, TemporalLayout

    full = load_config(Paths(REPO_ROOT))
    rule = full.data.eligibility[EligibilityProfile.PRIMARY].model_copy(
        update={
            "target_min_fit": 2,
            "peer_min_fit": 2,
            "federation_min_test": 1,
            "own_domain_min_test": 1,
        }
    )
    selection = full.data.family_selection.model_copy(
        update={"candidate_min_total_support": 4, "set_size": 1}
    )
    data = full.data.model_copy(
        update={
            "eligibility": {**full.data.eligibility, EligibilityProfile.PRIMARY: rule},
            "family_selection": selection,
        }
    )
    config = full.model_copy(update={"data": data})
    rows: list[tuple[ClientId, str, int, str]] = []
    for client in (ClientId.ANZHI, ClientId.APPCHINA):
        rows.extend((client, "2019-01", 1, "alpha") for _ in range(3))
        rows.extend((client, "2019-01", 1, "beta") for _ in range(2))
    rows.append((ClientId.ANZHI, "2021-01", 1, "alpha"))
    assignments = pl.DataFrame(
        rows, schema=[Column.CLIENT, Column.YEAR_MONTH, Column.LABEL, Column.FAMILY], orient="row"
    ).with_row_index(Column.ROW)
    identities = assignments.select(Column.ROW).with_columns(
        pl.col(Column.ROW).alias(Column.COMPONENT),
        pl.col(Column.ROW).alias(Column.FEATURE_ID),
    )
    clients = pl.DataFrame(
        {
            Column.TEMPORAL_CLIENT: [ClientId.ANZHI, ClientId.APPCHINA],
            Column.TEMPORAL_SELECTED: [True, True],
            Column.TEMPORAL_LAYOUT: [TemporalLayout.ORIGINAL, TemporalLayout.ORIGINAL],
            Column.TEMPORAL_FIT_END: ["2020-01", "2020-01"],
            Column.TEMPORAL_CALIBRATION_END: ["2021-01", "2021-01"],
        }
    )
    first = temporal_family_audit(assignments, identities, clients, config)
    changed = assignments.with_columns(
        pl.when(pl.col(Column.YEAR_MONTH) == "2021-01")
        .then(pl.lit("beta"))
        .otherwise(pl.col(Column.FAMILY))
        .alias(Column.FAMILY)
    )
    second = temporal_family_audit(changed, identities, clients, config)
    assert first[Column.FAMILY].to_list() == second[Column.FAMILY].to_list() == ["alpha"]
    assert first[Column.TEMPORAL_EVALUABLE].to_list() == [True]
    assert second[Column.TEMPORAL_EVALUABLE].to_list() == [False]


def test_temporal_study_merges_play_clients_and_keeps_representation_row_alignment() -> None:
    from ctk_android.data.partitions import temporal_study_table
    from ctk_android.enums import ClientId, TemporalClientId, TemporalLayout

    assignments = pl.DataFrame(
        {
            Column.ROW: [0, 1, 2, 3],
            Column.CLIENT: [
                ClientId.PLAY_EARLY,
                ClientId.PLAY_LATE,
                ClientId.ANZHI,
                ClientId.ANZHI,
            ],
            Column.YEAR_MONTH: ["2019-01", "2021-01", "2019-01", "2021-01"],
        }
    )
    identities = pl.DataFrame(
        {
            Column.ROW: [0, 1, 2, 3],
            Column.COMPONENT: [0, 1, 2, 3],
            Column.FEATURE_ID: [10, 11, 12, 13],
        }
    )
    clients = pl.DataFrame(
        {
            Column.TEMPORAL_CLIENT: [TemporalClientId.GOOGLE_PLAY.value, ClientId.ANZHI.value],
            Column.TEMPORAL_SELECTED: [True, True],
            Column.TEMPORAL_LAYOUT: [TemporalLayout.MARKET, TemporalLayout.MARKET],
            Column.TEMPORAL_FIT_END: ["2020-01", "2020-01"],
            Column.TEMPORAL_CALIBRATION_END: ["2021-01", "2021-01"],
        }
    )
    result = temporal_study_table(assignments, identities, clients)
    assert result[Column.ROW].to_list() == [0, 1, 2, 3]
    assert result[Column.REPRESENTATION_ROW].to_list() == [0, 1, 2, 3]
    assert result[Column.FEATURE_ID].to_list() == [10, 11, 12, 13]
    assert result[Column.CLIENT].to_list() == [
        TemporalClientId.GOOGLE_PLAY,
        TemporalClientId.GOOGLE_PLAY,
        ClientId.ANZHI,
        ClientId.ANZHI,
    ]
    assert result[Column.ROLE].to_list() == [
        SplitRole.FIT,
        SplitRole.TEST,
        SplitRole.FIT,
        SplitRole.TEST,
    ]


def test_temporal_study_rejects_missing_feature_identity() -> None:
    from ctk_android.data.partitions import temporal_study_table
    from ctk_android.enums import ClientId, TemporalLayout
    from ctk_android.types import CtkError

    assignments = pl.DataFrame(
        {
            Column.ROW: [0],
            Column.CLIENT: [ClientId.ANZHI],
            Column.YEAR_MONTH: ["2019-01"],
        }
    )
    identities = pl.DataFrame({Column.ROW: [0], Column.COMPONENT: [0], Column.FEATURE_ID: [None]})
    clients = pl.DataFrame(
        {
            Column.TEMPORAL_CLIENT: [ClientId.ANZHI.value],
            Column.TEMPORAL_SELECTED: [True],
            Column.TEMPORAL_LAYOUT: [TemporalLayout.ORIGINAL],
            Column.TEMPORAL_FIT_END: ["2020-01"],
            Column.TEMPORAL_CALIBRATION_END: ["2021-01"],
        }
    )
    with pytest.raises(CtkError, match="must have feature identities"):
        temporal_study_table(assignments, identities, clients)


def test_temporal_invariants_reject_leakage_and_misalignment() -> None:
    from ctk_android.data.partitions import temporal_invariants
    from ctk_android.enums import ValidationCheck

    clients = pl.DataFrame(
        {
            Column.TEMPORAL_SELECTED: [True, True],
            Column.TEMPORAL_FIT_END: ["2020-01", "2020-01"],
            Column.TEMPORAL_CALIBRATION_END: ["2021-01", "2021-01"],
        }
    )
    study = pl.DataFrame(
        {
            Column.ROW: [0, 1, 2],
            Column.REPRESENTATION_ROW: [8, 4, 9],
            Column.COMPONENT: [10, 11, 12],
            Column.YEAR_MONTH: ["2019-12", "2020-06", "2021-01"],
            Column.ROLE: [SplitRole.FIT, SplitRole.CALIBRATION, SplitRole.TEST],
        }
    )

    def checks(
        table: pl.DataFrame, selected: pl.DataFrame = clients
    ) -> dict[ValidationCheck, bool]:
        return {record.check: record.passed for record in temporal_invariants(table, selected)}

    assert all(checks(study).values())
    future_fit = study.with_columns(
        pl.when(pl.col(Column.ROW) == 0)
        .then(pl.lit("2021-02"))
        .otherwise(pl.col(Column.YEAR_MONTH))
        .alias(Column.YEAR_MONTH)
    )
    assert not checks(future_fit)[ValidationCheck.TEMPORAL_CHRONOLOGY]
    linked = study.with_columns(
        pl.when(pl.col(Column.ROW) == 2)
        .then(pl.lit(10))
        .otherwise(pl.col(Column.COMPONENT))
        .alias(Column.COMPONENT)
    )
    assert not checks(linked)[ValidationCheck.TEMPORAL_IDENTITY_ISOLATION]
    duplicate = study.with_columns(pl.lit(8).alias(Column.REPRESENTATION_ROW))
    assert not checks(duplicate)[ValidationCheck.TEMPORAL_ROW_ALIGNMENT]
    negative = study.with_columns(
        pl.when(pl.col(Column.ROW) == 0)
        .then(pl.lit(-1))
        .otherwise(pl.col(Column.REPRESENTATION_ROW))
        .alias(Column.REPRESENTATION_ROW)
    )
    assert not checks(negative)[ValidationCheck.TEMPORAL_ROW_ALIGNMENT]
    assert not any(checks(pl.DataFrame()).values())
    conflicting = clients.with_columns(pl.Series(Column.TEMPORAL_FIT_END, ["2020-01", "2019-01"]))
    assert not checks(study, conflicting)[ValidationCheck.TEMPORAL_CHRONOLOGY]


def test_temporal_readiness_rejects_an_incomplete_family_set() -> None:
    from ctk_android.data.partitions import temporal_readiness
    from ctk_android.enums import ValidationCheck

    config = load_config(Paths(REPO_ROOT))
    clients = pl.DataFrame({Column.TEMPORAL_SELECTED: [True, True]})
    families = pl.DataFrame(
        {
            Column.TEMPORAL_BUDGET_VALID: [True] * 4,
            Column.TEMPORAL_EVALUABLE: [True, True, True, False],
            Column.TEMPORAL_OWN_EVALUABLE: [False, False, False, False],
        }
    )
    checks = {item.check: item for item in temporal_readiness(clients, families, config)}
    assert checks[ValidationCheck.TEMPORAL_CLIENT_SUPPORT].passed
    assert checks[ValidationCheck.TEMPORAL_BUDGET].passed
    assert checks[ValidationCheck.TEMPORAL_TEST_COVERAGE].passed
    assert not checks[ValidationCheck.TEMPORAL_OWN_TEST_COVERAGE].passed
    assert not checks[ValidationCheck.TEMPORAL_FAMILY_COUNT].passed
    assert "selected 4" in checks[ValidationCheck.TEMPORAL_FAMILY_COUNT].detail


def test_static_temporal_readiness_rejects_future_selected_features() -> None:
    from ctk_android.data.partitions import temporal_readiness
    from ctk_android.enums import Representation, ValidationCheck

    base = load_config(Paths(REPO_ROOT))
    config = base.model_copy(
        update={
            "project": base.project.model_copy(
                update={"temporal_representation": Representation.LAMDA_STATIC}
            )
        }
    )
    clients = pl.DataFrame({Column.TEMPORAL_SELECTED: [True, True]})
    size = config.data.family_selection.set_size
    families = pl.DataFrame(
        {
            Column.TEMPORAL_BUDGET_VALID: [True] * size,
            Column.TEMPORAL_EVALUABLE: [True] * size,
            Column.TEMPORAL_OWN_EVALUABLE: [True] * size,
        }
    )
    checks = {item.check: item for item in temporal_readiness(clients, families, config)}
    assert not checks.pop(ValidationCheck.TEMPORAL_FEATURE_PROVENANCE).passed
    assert all(item.passed for item in checks.values())


def test_temporal_readiness_reports_no_evidence_as_infeasible() -> None:
    from ctk_android.data.partitions import temporal_readiness

    config = load_config(Paths(REPO_ROOT))
    assert not any(
        item.passed for item in temporal_readiness(pl.DataFrame(), pl.DataFrame(), config)
    )


def test_outcome_independent_partition_uses_first_candidate_before_eligibility(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from ctk_android.data import partitions
    from ctk_android.enums import PartitionSelection
    from ctk_android.types import PairTables

    key = KEY.model_copy(update={"selection": PartitionSelection.FIRST_CANDIDATE})
    candidates = 0

    def evaluate(*_args: object) -> PairTables:
        nonlocal candidates
        candidates += 1
        return PairTables(
            controlled=pl.DataFrame({Column.ELIGIBLE: [True] * candidates}),
            natural=pl.DataFrame({Column.ELIGIBLE: []}, schema={Column.ELIGIBLE: pl.Boolean}),
        )

    monkeypatch.setattr(partitions, "evaluate_partition", evaluate)
    monkeypatch.setattr(partitions, "validate_partition", lambda *_args: ())
    result = partitions.build_partition(pl.DataFrame(), pl.DataFrame(), GROUPS, (), key, CONFIG)
    assert result.attempt == 0
    assert result.roles.equals(assign_roles(GROUPS, key, 0, CONFIG))
    assert candidates == 2
    assert key.model_dump_json(exclude_defaults=True) != KEY.model_dump_json(exclude_defaults=True)
    assert Paths(REPO_ROOT).partition_dir(key) != Paths(REPO_ROOT).partition_dir(KEY)


def test_original_partition_key_fingerprint_serialization_is_unchanged() -> None:
    assert KEY.model_dump_json(exclude_defaults=True) == (
        '{"seed":3,"salt":0,"grouping":"component","profile":"primary"}'
    )


def test_temporal_readiness_requires_a_jointly_supported_target_cell() -> None:
    from ctk_android.data.partitions import temporal_readiness
    from ctk_android.enums import ValidationCheck

    config = load_config(Paths(REPO_ROOT))
    clients = pl.DataFrame({Column.TEMPORAL_SELECTED: [True, True]})
    count = config.data.family_selection.set_size
    families = pl.DataFrame(
        {
            Column.TEMPORAL_BUDGET_VALID: [True] * count,
            Column.TEMPORAL_EVALUABLE: [True] + [False] * (count - 1),
            Column.TEMPORAL_OWN_EVALUABLE: [False, True] + [False] * (count - 2),
        }
    )
    checks = {item.check: item for item in temporal_readiness(clients, families, config)}
    assert checks[ValidationCheck.TEMPORAL_TEST_COVERAGE].passed
    assert not checks[ValidationCheck.TEMPORAL_OWN_TEST_COVERAGE].passed
    families = families.with_columns(
        pl.col(Column.TEMPORAL_EVALUABLE).alias(Column.TEMPORAL_OWN_EVALUABLE)
    )
    checks = temporal_readiness(clients, families, config)
    assert all(item.passed for item in checks)


def test_missing_malware_family_labels_are_never_eligible() -> None:
    from ctk_android.data.preparation import classify_labels
    from ctk_android.enums import EligibilityReason

    assignments = pl.DataFrame(
        {
            Column.LABEL: [1, 1, 1, 1, 1, 0],
            Column.FAMILY: [None, "", "  ", "unknown", "named-family", None],
        },
        schema_overrides={Column.FAMILY: pl.String},
    )
    labelled = classify_labels(assignments, CONFIG)
    assert labelled[Column.REASON].to_list() == [
        EligibilityReason.EMPTY_LABEL,
        EligibilityReason.EMPTY_LABEL,
        EligibilityReason.EMPTY_LABEL,
        EligibilityReason.UNKNOWN_LABEL,
        EligibilityReason.ELIGIBLE,
        EligibilityReason.NOT_IN_FAMILY_SET,
    ]


def test_temporal_search_tries_later_cutoffs_when_family_support_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from ctk_android.data import partitions
    from ctk_android.enums import TemporalLayout

    base = load_config(Paths(REPO_ROOT))
    config = base.model_copy(
        update={
            "project": base.project.model_copy(
                update={"temporal_alternatives": base.project.temporal_alternatives[:1]}
            )
        }
    )
    cutoffs = (config.project.temporal_cutoffs, *config.project.temporal_alternatives)
    rows = [
        {
            Column.TEMPORAL_LAYOUT: TemporalLayout.MARKET,
            Column.TEMPORAL_FIT_END: cutoff.fit_end,
            Column.TEMPORAL_CALIBRATION_END: cutoff.calibration_end,
            Column.TEMPORAL_CLIENT: client,
            Column.TEMPORAL_SUPPORTED: True,
        }
        for cutoff in cutoffs
        for client in ("anzhi", "play.google.com")
    ]
    support = pl.DataFrame(rows)

    def families(
        _assignments: pl.DataFrame,
        _identities: pl.DataFrame,
        selected: pl.DataFrame,
        _config: object,
    ) -> pl.DataFrame:
        chosen = selected.filter(pl.col(Column.TEMPORAL_SELECTED))
        passed = chosen[Column.TEMPORAL_FIT_END][0] == cutoffs[1].fit_end
        count = config.data.family_selection.set_size if passed else 1
        return pl.DataFrame(
            {
                Column.TEMPORAL_BUDGET_VALID: [True] * count,
                Column.TEMPORAL_EVALUABLE: [True] * count,
                Column.TEMPORAL_OWN_EVALUABLE: [True] * count,
            }
        )

    monkeypatch.setattr(partitions, "temporal_family_audit", families)
    result = partitions.temporal_protocol_search(pl.DataFrame(), pl.DataFrame(), support, config)
    selected = [item for item in result.candidates if item.selected]
    assert len(selected) == 1
    assert selected[0].specification.layout is TemporalLayout.SUBSET
    assert selected[0].specification.fit_end == cutoffs[1].fit_end
    attempted = [item for item in result.candidates if item.evaluated]
    assert len(attempted) == 2
    assert not all(item.passed for item in attempted[0].validations)
    assert all(item.passed for item in attempted[1].validations)


def test_fixed_permission_search_selects_structural_candidate_without_approving_full_features(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from ctk_android.data import partitions
    from ctk_android.enums import Representation, TemporalLayout, ValidationCheck

    base = load_config(Paths(REPO_ROOT))
    project = base.project.model_copy(
        update={"temporal_representation": Representation.LAMDA_STATIC, "temporal_alternatives": ()}
    )
    config = base.model_copy(update={"project": project})
    cutoff = project.temporal_cutoffs
    support = pl.DataFrame(
        {
            Column.TEMPORAL_LAYOUT: [TemporalLayout.MARKET, TemporalLayout.MARKET],
            Column.TEMPORAL_FIT_END: [cutoff.fit_end, cutoff.fit_end],
            Column.TEMPORAL_CALIBRATION_END: [cutoff.calibration_end, cutoff.calibration_end],
            Column.TEMPORAL_CLIENT: ["anzhi", "appchina"],
            Column.TEMPORAL_SUPPORTED: [True, True],
        }
    )
    count = config.data.family_selection.set_size
    monkeypatch.setattr(
        partitions,
        "temporal_family_audit",
        lambda *_: pl.DataFrame(
            {
                Column.TEMPORAL_BUDGET_VALID: [True] * count,
                Column.TEMPORAL_EVALUABLE: [True] * count,
                Column.TEMPORAL_OWN_EVALUABLE: [True] * count,
            }
        ),
    )
    full = partitions.temporal_protocol_search(pl.DataFrame(), pl.DataFrame(), support, config)
    assert not any(candidate.selected for candidate in full.candidates)
    fixed = partitions.temporal_protocol_search(
        pl.DataFrame(), pl.DataFrame(), support, config, True
    )
    chosen = [candidate for candidate in fixed.candidates if candidate.selected]
    assert len(chosen) == 1
    assert chosen[0].specification.layout is TemporalLayout.SUBSET
    assert any(
        check.check is ValidationCheck.TEMPORAL_FEATURE_PROVENANCE and not check.passed
        for check in chosen[0].validations
    )


def test_temporal_search_uses_real_family_and_client_evidence() -> None:
    from ctk_android.config import TemporalCutoffs
    from ctk_android.data.partitions import (
        temporal_family_audit,
        temporal_layout_audit,
        temporal_protocol_search,
    )
    from ctk_android.enums import BudgetLevel, ClientId

    base = load_config(Paths(REPO_ROOT))
    first = TemporalCutoffs(fit_end="2019-01", calibration_end="2020-01")
    second = TemporalCutoffs(fit_end="2020-01", calibration_end="2021-01")
    rule = base.data.eligibility[EligibilityProfile.PRIMARY].model_copy(
        update={
            "target_min_fit": 1,
            "peer_min_fit": 1,
            "federation_min_test": 1,
            "own_domain_min_test": 1,
        }
    )
    config = base.model_copy(
        update={
            "project": base.project.model_copy(
                update={"temporal_cutoffs": first, "temporal_alternatives": (second,)}
            ),
            "data": base.data.model_copy(
                update={
                    "eligibility": {**base.data.eligibility, EligibilityProfile.PRIMARY: rule},
                    "family_selection": base.data.family_selection.model_copy(
                        update={"candidate_min_total_support": 2, "set_size": 1}
                    ),
                }
            ),
            "experiments": base.experiments.model_copy(
                update={
                    "operating": base.experiments.operating.model_copy(
                        update={"alphas": (0.5,), "min_expected_exceedances": 1}
                    ),
                    "training": base.experiments.training.model_copy(
                        update={"min_rows_per_class": 1}
                    ),
                    "budgets": {**base.experiments.budgets, BudgetLevel.PRIMARY: 2},
                }
            ),
        }
    )
    rows: list[tuple[ClientId, str, int, str]] = []
    for client in (ClientId.ANZHI, ClientId.APPCHINA):
        for month in ("2018-01", "2019-01", "2020-01", "2021-01"):
            rows.extend((client, month, 0, "") for _ in range(2))
            rows.extend((client, month, 1, "beta") for _ in range(2))
        rows.extend((client, "2019-01", 1, "alpha") for _ in range(5))
        rows.append((client, "2021-01", 1, "alpha"))
    assignments = pl.DataFrame(
        rows, schema=[Column.CLIENT, Column.YEAR_MONTH, Column.LABEL, Column.FAMILY], orient="row"
    ).with_row_index(Column.ROW)
    identities = assignments.select(Column.ROW).with_columns(
        pl.col(Column.ROW).alias(Column.COMPONENT), pl.col(Column.ROW).alias(Column.FEATURE_ID)
    )
    support = temporal_layout_audit(assignments, identities, config)
    result = temporal_protocol_search(assignments, identities, support, config)
    chosen = [item for item in result.candidates if item.selected]
    assert len(chosen) == 1
    assert chosen[0].specification.fit_end == second.fit_end
    families = temporal_family_audit(assignments, identities, result.clients, config)
    assert families[Column.FAMILY].to_list() == ["alpha"]


def test_temporal_search_checks_distinct_two_market_subsets(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from ctk_android.data import partitions
    from ctk_android.enums import TemporalLayout

    base = load_config(Paths(REPO_ROOT))
    config = base.model_copy(
        update={"project": base.project.model_copy(update={"temporal_alternatives": ()})}
    )
    cutoff = config.project.temporal_cutoffs
    support = pl.DataFrame(
        [
            {
                Column.TEMPORAL_LAYOUT: TemporalLayout.MARKET,
                Column.TEMPORAL_FIT_END: cutoff.fit_end,
                Column.TEMPORAL_CALIBRATION_END: cutoff.calibration_end,
                Column.TEMPORAL_CLIENT: client,
                Column.TEMPORAL_SUPPORTED: True,
            }
            for client in ("anzhi", "appchina", "play.google.com")
        ]
    )

    def families(
        _assignments: pl.DataFrame,
        _identities: pl.DataFrame,
        selected: pl.DataFrame,
        _config: object,
    ) -> pl.DataFrame:
        chosen = selected.filter(pl.col(Column.TEMPORAL_SELECTED))
        clients = set(chosen[Column.TEMPORAL_CLIENT].to_list())
        passed = clients == {"anzhi", "play.google.com"}
        count = config.data.family_selection.set_size if passed else 1
        return pl.DataFrame(
            {
                Column.TEMPORAL_BUDGET_VALID: [True] * count,
                Column.TEMPORAL_EVALUABLE: [True] * count,
                Column.TEMPORAL_OWN_EVALUABLE: [True] * count,
            }
        )

    monkeypatch.setattr(partitions, "temporal_family_audit", families)
    result = partitions.temporal_protocol_search(pl.DataFrame(), pl.DataFrame(), support, config)
    selected = [item for item in result.candidates if item.selected]
    assert len(selected) == 1
    assert selected[0].specification.layout is TemporalLayout.SUBSET
    assert selected[0].specification.clients == ("anzhi", "play.google.com")
    subsets = [
        item for item in result.candidates if item.specification.layout is TemporalLayout.SUBSET
    ]
    assert len(subsets) == 3
    assert all(item.evaluated for item in subsets)
