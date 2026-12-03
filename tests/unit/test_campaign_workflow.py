from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

import polars as pl
import pytest

from ctk_android.config import Config, load_config
from ctk_android.data.cache import fingerprint_file, fingerprint_model, write_record, write_table
from ctk_android.enums import (
    Artifact,
    CampaignOrdering,
    CampaignRunStatus,
    ClientId,
    Device,
    EvidenceClass,
    ExecutionMode,
    ExperimentName,
    ExposureCondition,
    FailureReason,
    Learner,
    RunStatus,
    Stage,
    TemporalLayout,
    TemporalReferenceMethod,
    ValidationCheck,
)
from ctk_android.paths import Paths
from ctk_android.types import (
    ArmKey,
    CampaignEvent,
    CampaignSchedule,
    CtkError,
    DataFingerprints,
    EnvironmentRecord,
    ExecutionRecord,
    PartitionKey,
    PlannedTargets,
    PlanSummary,
    Provenance,
    RecoveryRecord,
    RunKey,
    RunManifest,
    RunReport,
    RunStatusDocument,
    TargetPair,
    TemporalCandidateSpec,
    TemporalRunProvenance,
    ValidationDocument,
    ValidationRecord,
    WorkingSourceFile,
)
from ctk_android.workflows import campaign
from tests.architecture.source_index import REPO_ROOT

CONFIG = load_config(Paths(REPO_ROOT))


@pytest.fixture(autouse=True)
def campaign_disk_budget(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CTK_CAMPAIGN_DISK_BUDGET_BYTES", "1")


@pytest.mark.parametrize("invalid", [None, "", "0", "-1", "1.5", "\uff11\uff12"])
def test_preflight_rejects_invalid_disk_budget(
    invalid: str | None, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    paths = Paths(tmp_path)
    key = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[0]
    monkeypatch.setattr(campaign, "sources_are_clean", lambda *_: True)
    monkeypatch.setattr(campaign.run, "require_plans", lambda *_: pytest.fail("plans accessed"))
    if invalid is None:
        monkeypatch.delenv("CTK_CAMPAIGN_DISK_BUDGET_BYTES")
    else:
        monkeypatch.setenv("CTK_CAMPAIGN_DISK_BUDGET_BYTES", invalid)
    with pytest.raises(CtkError, match="reviewed positive byte budget"):
        campaign.preflight(paths, CONFIG, (key,))


def test_preflight_rejects_insufficient_disk_budget(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    paths = Paths(tmp_path)
    key = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[0]
    monkeypatch.setattr(campaign, "sources_are_clean", lambda *_: True)
    monkeypatch.setattr(campaign.run, "require_plans", lambda *_: None)
    monkeypatch.setenv("CTK_CAMPAIGN_DISK_BUDGET_BYTES", "999999999999999999999")
    with pytest.raises(CtkError, match="bytes are available"):
        campaign.preflight(paths, CONFIG, (key,))


def test_preflight_checks_the_outputs_filesystem(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    paths = Paths(tmp_path)
    paths.outputs.mkdir()
    key = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[0]
    monkeypatch.setattr(campaign, "sources_are_clean", lambda *_: True)
    monkeypatch.setattr(campaign.run, "require_plans", lambda *_: None)
    seen: list[Path] = []

    def disk_usage(path: Path) -> object:
        seen.append(path)
        return SimpleNamespace(free=0)

    monkeypatch.setattr(campaign.shutil, "disk_usage", disk_usage)
    with pytest.raises(CtkError, match="bytes are available"):
        campaign.preflight(paths, CONFIG, (key,))
    assert seen == [paths.outputs]


def test_disk_budget_rejects_a_broken_outputs_link(tmp_path: Path) -> None:
    paths = Paths(tmp_path)
    paths.outputs.symlink_to(tmp_path / "missing", target_is_directory=True)
    with pytest.raises(CtkError, match="cannot check available campaign disk space"):
        campaign.disk_budget(paths)


def test_disk_budget_rejects_inaccessible_output_path(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    def inaccessible(_path: Path) -> bool:
        raise PermissionError

    monkeypatch.setattr(Path, "exists", inaccessible)
    with pytest.raises(CtkError, match="cannot check available campaign disk space"):
        campaign.disk_budget(Paths(tmp_path))


def test_disk_budget_checks_the_exact_byte_boundary(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("CTK_CAMPAIGN_DISK_BUDGET_BYTES", "1024")
    monkeypatch.setattr(campaign.shutil, "disk_usage", lambda *_: SimpleNamespace(free=1024))
    assert campaign.disk_budget(Paths(tmp_path)) == "1024"
    monkeypatch.setattr(campaign.shutil, "disk_usage", lambda *_: SimpleNamespace(free=1023))
    with pytest.raises(CtkError, match="bytes are available"):
        campaign.disk_budget(Paths(tmp_path))


def test_preflight_rechecks_space_after_plan_validation(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    paths = Paths(tmp_path)
    key = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[0]
    monkeypatch.setattr(campaign, "sources_are_clean", lambda *_: True)
    monkeypatch.setattr(campaign.run, "require_plans", lambda *_: None)
    monkeypatch.setattr(campaign, "git_revision", lambda *_: "revision")
    monkeypatch.setattr(
        campaign.planning,
        "planned_targets",
        lambda *_: PlannedTargets(
            status=RunStatus.COMPLETED,
            targets=(TargetPair(client=ClientId.ANZHI, family="alpha"),),
        ),
    )
    available = iter((1, 0))
    monkeypatch.setattr(
        campaign.shutil, "disk_usage", lambda *_: SimpleNamespace(free=next(available))
    )
    with pytest.raises(CtkError, match="bytes are available"):
        campaign.preflight(paths, CONFIG, (key,))


def test_preflight_rejects_unavailable_disk_information(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    paths = Paths(tmp_path)
    key = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[0]
    monkeypatch.setattr(campaign, "sources_are_clean", lambda *_: True)
    monkeypatch.setattr(campaign.run, "require_plans", lambda *_: None)

    def unavailable(_path: Path) -> object:
        raise OSError

    monkeypatch.setattr(campaign.shutil, "disk_usage", unavailable)
    with pytest.raises(CtkError, match="cannot check available campaign disk space") as error:
        campaign.preflight(paths, CONFIG, (key,))
    assert error.value.reason is FailureReason.EVIDENCE_BLOCKED


@pytest.fixture
def scheduler_preflight(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(campaign, "preflight", lambda *_args: "a" * 40)
    monkeypatch.setattr(campaign, "sources_are_clean", lambda *_args: True)
    monkeypatch.setattr(campaign, "git_revision", lambda *_args: "a" * 40)


def test_legacy_campaign_schedule_remains_readable() -> None:
    schedule = CampaignSchedule(
        generated_at=datetime.now(UTC),
        configuration_fingerprint="a" * 64,
        source_sha256={"source": "b" * 64},
        ordering=CampaignOrdering.WORK_HEURISTIC,
        keys=CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[:1],
    )
    legacy = schedule.model_dump_json(exclude={"disk_budget_bytes"})
    restored = CampaignSchedule.model_validate_json(legacy)
    assert restored.disk_budget_bytes is None
    assert restored == schedule


def test_campaign_rejects_disk_budget_changed_during_preflight(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(campaign, "_sources", lambda *_: {"source": "digest"})
    monkeypatch.setattr(campaign, "_keys", lambda *_: ())

    def change_budget(*_args: object) -> str:
        monkeypatch.setenv("CTK_CAMPAIGN_DISK_BUDGET_BYTES", "2")
        return "revision"

    monkeypatch.setattr(campaign, "preflight", change_budget)
    with pytest.raises(CtkError, match="budget changed"):
        campaign.run_campaign(Paths(tmp_path), CONFIG)
    assert not (tmp_path / "outputs").exists()


def test_preflight_only_rechecks_disk_before_reporting_success(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    key = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[0]
    monkeypatch.setattr(campaign, "_sources", lambda *_: {"source": "digest"})
    monkeypatch.setattr(campaign, "_keys", lambda *_: (key,))
    monkeypatch.setattr(campaign, "preflight", lambda *_: "revision")
    monkeypatch.setattr(campaign, "_unchanged", lambda *_: True)
    monkeypatch.setattr(campaign.shutil, "disk_usage", lambda *_: SimpleNamespace(free=0))
    with pytest.raises(CtkError, match="bytes are available"):
        campaign.check_campaign(Paths(tmp_path), CONFIG, False)
    assert not (tmp_path / "outputs").exists()


def test_preflight_only_rejects_a_changed_budget(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    key = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[0]
    monkeypatch.setattr(campaign, "_sources", lambda *_: {"source": "digest"})
    monkeypatch.setattr(campaign, "_keys", lambda *_: (key,))
    monkeypatch.setattr(campaign, "preflight", lambda *_: "revision")

    def change_budget(*_args: object) -> bool:
        monkeypatch.setenv("CTK_CAMPAIGN_DISK_BUDGET_BYTES", "2")
        return True

    monkeypatch.setattr(campaign, "_unchanged", change_budget)
    with pytest.raises(CtkError, match="budget changed"):
        campaign.check_campaign(Paths(tmp_path), CONFIG, False)
    assert not (tmp_path / "outputs").exists()


@pytest.mark.usefixtures("scheduler_preflight")
def test_campaign_continues_independent_runs_and_journals_each_outcome(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    paths = Paths(tmp_path)
    keys = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[:4]
    monkeypatch.setattr(campaign, "_keys", lambda _: keys)
    monkeypatch.setattr(campaign, "_sources", lambda _: {"source": "digest"})
    interrupted = paths.run_file(keys[2], Artifact.STATUS)
    interrupted.parent.mkdir(parents=True)
    previous = RunStatusDocument(status=RunStatus.INCOMPLETE, reason=None).model_dump_json()
    interrupted.write_text(previous, encoding="utf-8")
    attempted: list[RunKey] = []

    def execute(_paths: Paths, _config: Config, key: RunKey) -> RunReport:
        attempted.append(key)
        if key == keys[1]:
            raise ValueError("bad input")
        if key == keys[2]:
            raise CtkError(FailureReason.SOURCE_STATE, "preserve partial output")
        status = RunStatus.INFEASIBLE if key == keys[3] else RunStatus.COMPLETED
        return RunReport(key=key, status=status, reused=key == keys[0], directory=tmp_path)

    monkeypatch.setattr(campaign.run, "execute_campaign_run", execute)
    result = campaign.run_campaign(paths, CONFIG)
    schedule = CampaignSchedule.model_validate_json(result.schedule.read_text(encoding="utf-8"))
    assert schedule.keys == keys
    assert schedule.revision == "a" * 40
    assert schedule.disk_budget_bytes == "1"
    assert attempted == list(keys)
    assert [item.status for item in result.outcomes] == [
        CampaignRunStatus.COMPLETED,
        CampaignRunStatus.FAILED,
        CampaignRunStatus.INCOMPLETE,
        CampaignRunStatus.INFEASIBLE,
    ]
    assert result.outcomes[0].reused
    assert interrupted.read_text(encoding="utf-8") == previous
    events = [
        CampaignEvent.model_validate_json(line)
        for line in result.journal.read_text(encoding="utf-8").splitlines()
    ]
    assert len(events) == 2 * len(keys)
    assert all(
        events[index].status is CampaignRunStatus.STARTED for index in range(0, len(events), 2)
    )
    assert events[1::2] == list(result.outcomes)


@pytest.mark.usefixtures("scheduler_preflight")
def test_campaign_stops_training_when_source_changes(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    keys = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[:2]
    monkeypatch.setattr(campaign, "_keys", lambda _: keys)
    state = {"digest": "original"}
    monkeypatch.setattr(campaign, "_sources", lambda _: dict(state))
    attempted: list[RunKey] = []

    def execute(_paths: Paths, _config: Config, key: RunKey) -> RunReport:
        attempted.append(key)
        state["digest"] = "changed"
        return RunReport(key=key, status=RunStatus.COMPLETED, reused=False, directory=tmp_path)

    monkeypatch.setattr(campaign.run, "execute_campaign_run", execute)
    result = campaign.run_campaign(Paths(tmp_path), CONFIG)
    assert attempted == [keys[0]]
    assert [item.status for item in result.outcomes] == [CampaignRunStatus.STALE]


@pytest.mark.usefixtures("scheduler_preflight")
@pytest.mark.parametrize("busy_count", [2, 3])
def test_campaign_retries_only_lock_contention_and_journals_each_retry(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, busy_count: int
) -> None:
    key = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[0]
    monkeypatch.setattr(campaign, "_keys", lambda _: (key,))
    monkeypatch.setattr(campaign, "_sources", lambda *_: {"source": "digest"})
    delays: list[float] = []
    monkeypatch.setattr(campaign.time, "sleep", lambda seconds: delays.append(seconds))
    attempts: list[RunKey] = []

    def execute(_paths: Paths, _config: Config, attempt: RunKey) -> RunReport:
        attempts.append(attempt)
        if len(attempts) <= busy_count:
            raise CtkError(FailureReason.RUN_BUSY, "locked")
        return RunReport(key=attempt, status=RunStatus.COMPLETED, reused=False, directory=tmp_path)

    monkeypatch.setattr(campaign.run, "execute_campaign_run", execute)
    result = campaign.run_campaign(Paths(tmp_path), CONFIG)
    assert len(attempts) == CONFIG.project.campaign.busy_retries + 1
    assert (
        delays
        == [CONFIG.project.campaign.retry_delay_seconds] * CONFIG.project.campaign.busy_retries
    )
    expected = CampaignRunStatus.COMPLETED if busy_count == 2 else CampaignRunStatus.BUSY
    assert result.outcomes[0].status is expected
    events = [
        CampaignEvent.model_validate_json(line) for line in result.journal.read_text().splitlines()
    ]
    assert [event.status for event in events] == [
        CampaignRunStatus.STARTED,
        CampaignRunStatus.BUSY,
        CampaignRunStatus.BUSY,
        expected,
    ]


@pytest.mark.usefixtures("scheduler_preflight")
def test_campaign_does_not_retry_after_sources_change_during_lock_wait(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    key = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[0]
    monkeypatch.setattr(campaign, "_keys", lambda _: (key,))
    state = {"digest": "original"}
    monkeypatch.setattr(campaign, "_sources", lambda *_: dict(state))
    monkeypatch.setattr(campaign.time, "sleep", lambda *_: state.update(digest="changed"))
    attempts: list[RunKey] = []

    def busy(_paths: Paths, _config: Config, attempt: RunKey) -> RunReport:
        attempts.append(attempt)
        raise CtkError(FailureReason.RUN_BUSY, "locked")

    monkeypatch.setattr(campaign.run, "execute_campaign_run", busy)
    result = campaign.run_campaign(Paths(tmp_path), CONFIG)
    assert attempts == [key]
    assert result.outcomes[0].status is CampaignRunStatus.STALE


@pytest.mark.usefixtures("scheduler_preflight")
def test_campaign_records_keyboard_interrupt_before_stopping(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    keys = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[:1]
    monkeypatch.setattr(campaign, "_keys", lambda _: keys)
    monkeypatch.setattr(campaign, "_sources", lambda _: {"source": "digest"})

    def interrupt(*_args: object) -> RunReport:
        raise KeyboardInterrupt

    monkeypatch.setattr(campaign.run, "execute_campaign_run", interrupt)
    with pytest.raises(KeyboardInterrupt):
        campaign.run_campaign(Paths(tmp_path), CONFIG)
    journals = list((tmp_path / "outputs" / "provisional").glob("*/campaign-events.jsonl"))
    assert len(journals) == 1
    events = [
        CampaignEvent.model_validate_json(line) for line in journals[0].read_text().splitlines()
    ]
    assert [event.status for event in events] == [
        CampaignRunStatus.STARTED,
        CampaignRunStatus.INTERRUPTED,
    ]


@pytest.mark.usefixtures("scheduler_preflight")
def test_schedule_contains_every_configured_run_before_first_attempt(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(campaign, "_sources", lambda _: {"source": "digest"})

    def interrupt(*_args: object) -> RunReport:
        raise KeyboardInterrupt

    monkeypatch.setattr(campaign.run, "execute_campaign_run", interrupt)
    with pytest.raises(KeyboardInterrupt):
        campaign.run_campaign(Paths(tmp_path), CONFIG)
    schedules = list((tmp_path / "outputs" / "provisional").glob("*/campaign-schedule.json"))
    assert len(schedules) == 1
    schedule = CampaignSchedule.model_validate_json(schedules[0].read_text(encoding="utf-8"))
    expected = sorted(
        key.model_dump_json()
        for experiment in CONFIG.experiments.experiments
        for key in CONFIG.campaign_keys(experiment)
    )
    assert len(schedule.keys) == len(expected)
    assert sorted(key.model_dump_json() for key in schedule.keys) == expected


def test_campaign_rejects_dirty_sources_before_creating_a_schedule(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(campaign, "_sources", lambda *_: {"source": "digest"})
    monkeypatch.setattr(campaign, "sources_are_clean", lambda *_: False)
    monkeypatch.setattr(
        campaign.run, "execute_campaign_run", lambda *_: pytest.fail("training started")
    )
    with pytest.raises(CtkError, match="clean, committed") as error:
        campaign.run_campaign(Paths(tmp_path), CONFIG)
    assert error.value.reason is FailureReason.SOURCE_STATE
    assert not (tmp_path / "outputs").exists()


def test_provisional_campaign_records_snapshot_and_stops_on_mutation(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    paths = Paths(tmp_path)
    keys = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[:2]
    digest = {"value": "a" * 64}
    monkeypatch.setattr(campaign, "_keys", lambda _: keys)
    monkeypatch.setattr(campaign, "_sources", lambda _: {"source": "digest"})
    monkeypatch.setattr(campaign, "preflight", lambda *_: "not-a-checkout")
    monkeypatch.setattr(campaign, "git_revision", lambda _: "not-a-checkout")
    monkeypatch.setattr(
        campaign, "verify_executing_snapshot", lambda _: SimpleNamespace(digest=digest["value"])
    )
    attempted: list[RunKey] = []

    def execute(_paths: Paths, _config: Config, key: RunKey) -> RunReport:
        attempted.append(key)
        digest["value"] = "b" * 64
        return RunReport(key=key, status=RunStatus.COMPLETED, reused=False, directory=tmp_path)

    monkeypatch.setattr(campaign.run, "execute_campaign_run", execute)
    result = campaign.run_campaign(paths, CONFIG, provisional=True)
    schedule = CampaignSchedule.model_validate_json(result.schedule.read_text(encoding="utf-8"))
    assert schedule.workspace_snapshot_digest == "a" * 64
    assert schedule.revision == "not-a-checkout"
    assert attempted == [keys[0]]
    assert result.outcomes[0].status is CampaignRunStatus.STALE


@pytest.mark.parametrize("link_kind", ["symlink", "hardlink"])
def test_provisional_preflight_rejects_linked_outputs(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, link_kind: str
) -> None:
    external = tmp_path / "external"
    external.write_bytes(b"preserve")
    paths = Paths(tmp_path / "workspace")
    paths.root.mkdir()
    paths.outputs.mkdir()
    link = paths.outputs / "linked"
    if link_kind == "symlink":
        link.symlink_to(external)
    else:
        import os

        os.link(external, link)
    monkeypatch.setattr(
        campaign, "verify_executing_snapshot", lambda _: SimpleNamespace(digest="a" * 64)
    )
    keys = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)
    with pytest.raises(CtkError, match="snapshot"):
        campaign.preflight(paths, CONFIG, keys, "a" * 64)
    assert external.read_bytes() == b"preserve"


@pytest.mark.parametrize("at_root", [False, True])
def test_snapshot_output_isolation_rejects_fifo(tmp_path: Path, at_root: bool) -> None:
    import os

    if not hasattr(os, "mkfifo"):
        pytest.skip("FIFOs are unavailable on this platform")
    paths = Paths(tmp_path)
    if at_root:
        fifo = paths.outputs
    else:
        paths.outputs.mkdir()
        fifo = paths.outputs / "pipe"
    os.mkfifo(fifo)
    with pytest.raises(CtkError, match="snapshot"):
        paths.validate_snapshot_output_isolation()


def test_snapshot_output_isolation_rejects_nested_filesystems(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    import os

    paths = Paths(tmp_path)
    paths.outputs.mkdir()
    nested = paths.outputs / "nested"
    nested.mkdir()
    original = Path.stat

    def stat(path: Path, *, follow_symlinks: bool = True) -> os.stat_result:
        result = original(path, follow_symlinks=follow_symlinks)
        if path != nested:
            return result
        fields = list(result)
        fields[2] += 1
        return os.stat_result(fields)

    monkeypatch.setattr(Path, "stat", stat)
    with pytest.raises(CtkError, match="snapshot"):
        paths.validate_snapshot_output_isolation()


def test_provisional_preflight_rejects_changed_raw_input(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    paths = Paths(tmp_path)
    digest = "a" * 64
    monkeypatch.setattr(
        campaign, "verify_executing_snapshot", lambda _: SimpleNamespace(digest=digest)
    )
    monkeypatch.setattr(campaign.run, "require_plans", lambda *_: None)
    monkeypatch.setattr(campaign, "verify_snapshot_environment", lambda *_: None)
    monkeypatch.setattr(campaign.operations, "run_doctor", lambda *_: [])
    monkeypatch.setattr(campaign.preprocess, "verify_preprocessing_snapshot", lambda *_: None)
    monkeypatch.setattr(
        campaign,
        "data_fingerprints",
        lambda *_: DataFingerprints(lamda="lamda", androzoo="androzoo", mcndroid_inventory="mc"),
    )
    monkeypatch.setattr(
        campaign.preparation,
        "fingerprint_lamda",
        lambda *_: SimpleNamespace(fingerprint=SimpleNamespace(fingerprint="changed")),
    )
    monkeypatch.setattr(
        campaign.preparation,
        "fingerprint_androzoo",
        lambda *_: SimpleNamespace(fingerprint=SimpleNamespace(fingerprint="androzoo")),
    )
    monkeypatch.setattr(
        campaign.representations,
        "fingerprint_sources",
        lambda *_: SimpleNamespace(fingerprint=SimpleNamespace(fingerprint="mc")),
    )
    keys = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)
    with pytest.raises(CtkError, match="run preprocess again"):
        campaign.preflight(paths, CONFIG, keys, digest)


def test_provisional_preflight_rejects_foreign_python_environment(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    paths = Paths(tmp_path)
    digest = "a" * 64
    monkeypatch.setattr(
        campaign, "verify_executing_snapshot", lambda _: SimpleNamespace(digest=digest)
    )
    monkeypatch.setattr(campaign.run, "require_plans", lambda *_: None)
    keys = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)
    with pytest.raises(CtkError, match="environment does not match"):
        campaign.preflight(paths, CONFIG, keys, digest)


def test_provisional_resume_preserves_interrupted_attempt_before_retry(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    paths = Paths(tmp_path)
    key = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[0]
    digest = "a" * 64
    status = paths.run_file(key, Artifact.STATUS)
    write_record(status, RunStatusDocument(status=RunStatus.INCOMPLETE, reason=None))
    partial = paths.run_dir(key) / "partial.bin"
    partial.write_bytes(b"original evidence")
    monkeypatch.setattr(campaign, "_keys", lambda _: (key,))
    monkeypatch.setattr(campaign, "_sources", lambda _: {"source": "digest"})
    monkeypatch.setattr(campaign, "git_revision", lambda _: "not a git checkout")
    monkeypatch.setattr(
        campaign, "verify_executing_snapshot", lambda _: SimpleNamespace(digest=digest)
    )
    monkeypatch.setattr(campaign, "_snapshot_prerequisites", lambda *_: None)
    monkeypatch.setattr(campaign.run, "require_plans", lambda *_: None)
    monkeypatch.setattr(campaign.representations, "run_input_files", lambda *_: ())
    monkeypatch.setattr(campaign, "run_provenance", lambda *_: None)
    monkeypatch.setattr(
        campaign.planning,
        "planned_targets",
        lambda *_: PlannedTargets(
            status=RunStatus.COMPLETED,
            targets=(TargetPair(client=ClientId.ANZHI, family="alpha"),),
        ),
    )
    with pytest.raises(CtkError, match="incompatible or incomplete"):
        campaign.preflight(paths, CONFIG, (key,), digest)
    assert campaign.check_campaign(paths, CONFIG, True, True) == 1
    assert partial.read_bytes() == b"original evidence"

    def execute(_paths: Paths, _config: Config, attempt: RunKey) -> RunReport:
        assert not status.exists()
        write_record(status, RunStatusDocument(status=RunStatus.COMPLETED, reason=None))
        return RunReport(key=attempt, status=RunStatus.COMPLETED, reused=False, directory=tmp_path)

    monkeypatch.setattr(campaign.run, "execute_campaign_run", execute)
    result = campaign.run_campaign(paths, CONFIG, provisional=True, resume=True)
    recovered = list((paths.outputs / "provisional").glob("recovered-*"))
    assert len(recovered) == 1
    record = RecoveryRecord.model_validate_json((recovered[0] / "recovery.json").read_text())
    assert record.key == key
    assert record.recovered_by_snapshot_digest == digest
    saved_partial = recovered[0] / "run" / "partial.bin"
    assert saved_partial.read_bytes() == b"original evidence"
    assert any(
        item.name == "partial.bin" and item.digest == fingerprint_file(saved_partial)
        for item in record.files
    )
    events = [
        CampaignEvent.model_validate_json(line) for line in result.journal.read_text().splitlines()
    ]
    assert [event.status for event in events] == [
        CampaignRunStatus.STARTED,
        CampaignRunStatus.QUARANTINED,
        CampaignRunStatus.COMPLETED,
    ]


def test_resume_rejects_failed_validation_and_non_snapshot_source(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    paths = Paths(tmp_path)
    key = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[0]
    with pytest.raises(CtkError, match="only in a verified provisional snapshot"):
        campaign.preflight(paths, CONFIG, (key,), resume=True)
    write_record(
        paths.run_file(key, Artifact.STATUS),
        RunStatusDocument(status=RunStatus.FAILED_VALIDATION, reason=None),
    )
    monkeypatch.setattr(
        campaign, "verify_executing_snapshot", lambda _: SimpleNamespace(digest="a" * 64)
    )
    monkeypatch.setattr(campaign, "_snapshot_prerequisites", lambda *_: None)
    monkeypatch.setattr(campaign.run, "require_plans", lambda *_: None)
    monkeypatch.setattr(campaign.representations, "run_input_files", lambda *_: ())
    monkeypatch.setattr(campaign, "run_provenance", lambda *_: None)
    monkeypatch.setattr(
        campaign.planning,
        "planned_targets",
        lambda *_: PlannedTargets(
            status=RunStatus.COMPLETED,
            targets=(TargetPair(client=ClientId.ANZHI, family="alpha"),),
        ),
    )
    with pytest.raises(CtkError, match="incompatible or incomplete"):
        campaign.preflight(paths, CONFIG, (key,), "a" * 64, resume=True)


def test_campaign_rejects_missing_plans_before_training(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(campaign, "_sources", lambda *_: {"source": "digest"})
    monkeypatch.setattr(campaign, "sources_are_clean", lambda *_: True)
    monkeypatch.setattr(
        campaign.run, "execute_campaign_run", lambda *_: pytest.fail("training started")
    )
    with pytest.raises(CtkError, match="plan"):
        campaign.run_campaign(Paths(tmp_path), CONFIG)
    assert not (tmp_path / "outputs").exists()


def test_reference_execution_requires_a_valid_plan(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    paths = Paths(tmp_path)
    key = CONFIG.campaign_keys(ExperimentName.TEMPORAL_REFERENCE)[0]
    monkeypatch.setattr(campaign, "sources_are_clean", lambda *_: True)
    with pytest.raises(CtkError, match="plan"):
        campaign.preflight(paths, CONFIG, (key,))
    with pytest.raises(CtkError, match="plan"):
        campaign.run.execute_run(paths, CONFIG, key, False)


def test_temporal_provisional_report_waits_for_both_runs_before_preparation(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from ctk_android.enums import PartitionEvidenceStatus
    from ctk_android.workflows import provisional_report

    monkeypatch.setattr(
        provisional_report,
        "prepare_temporal_permissions_locked",
        lambda *_: pytest.fail("prepared"),
    )
    result = provisional_report.temporal_provisional_report(Paths(tmp_path), CONFIG, tmp_path)
    assert result.status is PartitionEvidenceStatus.NOT_RUN
    assert result.expected == 20
    assert result.completed == 0
    assert result.output_digest is None
    from ctk_android.types import RunState

    monkeypatch.setattr(
        provisional_report.planning,
        "run_state",
        lambda _paths, key: RunState(key=key, status=RunStatus.FAILED_VALIDATION, intact=True),
    )
    failed = provisional_report.temporal_provisional_report(Paths(tmp_path), CONFIG, tmp_path)
    assert failed.status is PartitionEvidenceStatus.INCOMPLETE
    assert failed.completed == 0
    monkeypatch.setattr(
        provisional_report.planning,
        "run_state",
        lambda _paths, key: RunState(key=key, status=RunStatus.INCOMPLETE, intact=False),
    )
    invalid = provisional_report.temporal_provisional_report(Paths(tmp_path), CONFIG, tmp_path)
    assert invalid.status is PartitionEvidenceStatus.INCOMPLETE
    assert invalid.completed == 0


def test_temporal_provisional_report_records_paired_output_and_inputs(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from ctk_android.config import Config as ConfigType
    from ctk_android.enums import (
        DiagnosticColumn,
        PartitionComparisonStatus,
        PartitionEvidenceStatus,
    )
    from ctk_android.types import RunState
    from ctk_android.workflows import provisional_report

    paths = Paths(tmp_path)
    chronological = CONFIG.campaign_keys(ExperimentName.TEMPORAL_PERMISSIONS)[0]
    reference = CONFIG.campaign_keys(ExperimentName.TEMPORAL_REFERENCE)[0]
    monkeypatch.setattr(
        ConfigType,
        "campaign_keys",
        lambda _self, name: (
            (chronological,) if name is ExperimentName.TEMPORAL_PERMISSIONS else (reference,)
        ),
    )
    monkeypatch.setattr(
        provisional_report.planning,
        "run_state",
        lambda _paths, key: RunState(key=key, status=RunStatus.COMPLETED, intact=True),
    )
    for key in (chronological, reference):
        for artifact in (Artifact.MANIFEST, Artifact.STATUS, Artifact.VALIDATION):
            file = paths.run_file(key, artifact)
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(b"evidence")
    manifest = RunManifest.model_construct(inputs=(), outputs=(), execution=None)
    monkeypatch.setattr(provisional_report, "validated_manifest", lambda *_: manifest)
    monkeypatch.setattr(provisional_report, "run_sources_match", lambda *_: True)
    monkeypatch.setattr(
        provisional_report,
        "prepare_temporal_permissions_locked",
        lambda *_: SimpleNamespace(study=SimpleNamespace(table=pl.DataFrame())),
    )
    monkeypatch.setattr(provisional_report, "audit_matched_reference", lambda *_: None)
    monkeypatch.setattr(
        provisional_report,
        "temporal_pair_rows",
        lambda *_: [
            {"value": 0.25, DiagnosticColumn.PARTITION_STATUS: PartitionComparisonStatus.MATCHED}
        ],
    )
    result = provisional_report.temporal_provisional_report(paths, CONFIG, tmp_path)
    assert result.status is PartitionEvidenceStatus.COMPLETE
    assert result.completed == result.expected == 2
    assert len(result.inputs) == 6
    assert result.output_digest == fingerprint_file(
        tmp_path / Artifact.TEMPORAL_REFERENCE_COMPARISON
    )
    assert pl.read_parquet(tmp_path / Artifact.TEMPORAL_REFERENCE_COMPARISON)[
        "value"
    ].to_list() == [0.25]
    monkeypatch.setattr(provisional_report, "run_sources_match", lambda *_: False)
    with pytest.raises(CtkError, match="source"):
        provisional_report.temporal_provisional_report(paths, CONFIG, tmp_path)
    monkeypatch.setattr(provisional_report, "run_sources_match", lambda *_: True)
    monkeypatch.setattr(
        provisional_report,
        "temporal_pair_rows",
        lambda *_: [
            {
                "value": None,
                DiagnosticColumn.PARTITION_STATUS: PartitionComparisonStatus.NO_COMMON_TEST_ROWS,
            }
        ],
    )
    assert (
        provisional_report.temporal_provisional_report(paths, CONFIG, tmp_path).status
        is PartitionEvidenceStatus.INCOMPLETE
    )
    next_chronological = chronological.model_copy(update={"seed": chronological.seed + 1})
    next_reference = reference.model_copy(update={"seed": reference.seed + 1})
    monkeypatch.setattr(
        ConfigType,
        "campaign_keys",
        lambda _self, name: (
            (chronological, next_chronological)
            if name is ExperimentName.TEMPORAL_PERMISSIONS
            else (reference, next_reference)
        ),
    )
    for key in (next_chronological, next_reference):
        for artifact in (Artifact.MANIFEST, Artifact.STATUS, Artifact.VALIDATION):
            file = paths.run_file(key, artifact)
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(b"evidence")
    monkeypatch.setattr(
        provisional_report,
        "temporal_pair_rows",
        lambda _paths, _config, key, *_args: [
            {
                "value": 0.25 if key == chronological else None,
                DiagnosticColumn.PARTITION_STATUS: (
                    PartitionComparisonStatus.MATCHED
                    if key == chronological
                    else PartitionComparisonStatus.NO_COMMON_TEST_ROWS
                ),
            }
        ],
    )
    assert (
        provisional_report.temporal_provisional_report(paths, CONFIG, tmp_path).status
        is PartitionEvidenceStatus.INCOMPLETE
    )
    monkeypatch.setattr(
        provisional_report,
        "temporal_pair_rows",
        lambda *_: [
            {"value": 0.25, DiagnosticColumn.PARTITION_STATUS: PartitionComparisonStatus.MATCHED}
        ],
    )
    both_matched = provisional_report.temporal_provisional_report(paths, CONFIG, tmp_path)
    assert both_matched.status is PartitionEvidenceStatus.COMPLETE
    assert both_matched.completed == both_matched.expected == 4
    monkeypatch.setattr(
        provisional_report,
        "temporal_pair_rows",
        lambda _paths, _config, key, *_args: (
            [{"value": 0.25, DiagnosticColumn.PARTITION_STATUS: PartitionComparisonStatus.MATCHED}]
            if key == chronological
            else []
        ),
    )
    assert (
        provisional_report.temporal_provisional_report(paths, CONFIG, tmp_path).status
        is PartitionEvidenceStatus.INCOMPLETE
    )
    evidence = paths.run_file(chronological, Artifact.VALIDATION)

    def mutate_during_comparison(*_args: object) -> list[dict[str, object]]:
        evidence.write_bytes(b"changed during comparison")
        return [
            {"value": 0.25, DiagnosticColumn.PARTITION_STATUS: PartitionComparisonStatus.MATCHED}
        ]

    monkeypatch.setattr(provisional_report, "temporal_pair_rows", mutate_during_comparison)
    with pytest.raises(CtkError, match="source"):
        provisional_report.temporal_provisional_report(paths, CONFIG, tmp_path)

    monkeypatch.setattr(
        provisional_report,
        "temporal_pair_rows",
        lambda *_: [
            {"value": 0.25, DiagnosticColumn.PARTITION_STATUS: PartitionComparisonStatus.MATCHED}
        ],
    )
    write_output = provisional_report.write_table

    def mutate_during_write(frame: pl.DataFrame, path: Path) -> None:
        write_output(frame, path)
        evidence.write_bytes(b"changed during output")

    monkeypatch.setattr(provisional_report, "write_table", mutate_during_write)
    with pytest.raises(CtkError, match="source"):
        provisional_report.temporal_provisional_report(paths, CONFIG, tmp_path)


@pytest.mark.parametrize("existing", [False, True])
def test_campaign_rejects_infeasible_or_incomplete_inputs_before_training(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, existing: bool
) -> None:
    paths = Paths(tmp_path)
    key = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[0]
    monkeypatch.setattr(campaign, "_keys", lambda _: (key,))
    monkeypatch.setattr(campaign, "_sources", lambda *_: {"source": "digest"})
    monkeypatch.setattr(campaign, "sources_are_clean", lambda *_: True)
    monkeypatch.setattr(campaign, "git_revision", lambda *_: "a" * 40)
    monkeypatch.setattr(campaign.run, "require_plans", lambda *_: None)
    monkeypatch.setattr(
        campaign.planning,
        "planned_targets",
        lambda *_: PlannedTargets(
            status=RunStatus.COMPLETED if existing else RunStatus.INFEASIBLE,
            targets=(TargetPair(client=ClientId.ANZHI, family="alpha"),) if existing else (),
        ),
    )
    monkeypatch.setattr(
        campaign.run, "execute_campaign_run", lambda *_: pytest.fail("training started")
    )
    if existing:
        status = paths.run_file(key, Artifact.STATUS)
        status.parent.mkdir(parents=True)
        status.write_text(
            RunStatusDocument(status=RunStatus.INCOMPLETE, reason=None).model_dump_json()
        )
    with pytest.raises(CtkError):
        campaign.run_campaign(paths, CONFIG)
    assert not paths.working_directory("campaign").exists()
    assert not list((paths.outputs / "provisional").glob("*/campaign-schedule.json"))


def test_preflight_reuses_compatible_runs_and_retains_fpr_warnings(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    paths = Paths(tmp_path)
    key = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[0]
    spec = CONFIG.experiments.experiments[key.experiment]
    targets = (TargetPair(client=ClientId.ANZHI, family="alpha"),)
    planned = PlannedTargets(status=RunStatus.COMPLETED, targets=targets)
    revision = "a" * 40
    provenance = Provenance(stage=Stage.RUNS, inputs="b" * 64)
    data = DataFingerprints(lamda="c" * 64, androzoo="d" * 64, mcndroid_inventory=None)
    monkeypatch.setattr(campaign, "sources_are_clean", lambda *_: True)
    monkeypatch.setattr(campaign, "git_revision", lambda *_: revision)
    monkeypatch.setattr(campaign.run, "require_plans", lambda *_: None)
    monkeypatch.setattr(campaign.planning, "planned_targets", lambda *_: planned)
    monkeypatch.setattr(campaign, "run_provenance", lambda *_: provenance)
    monkeypatch.setattr(campaign, "data_fingerprints", lambda *_: data)
    monkeypatch.setattr(campaign, "run_sources_match", lambda *_: True)
    monkeypatch.setattr(campaign, "run_inputs_match", lambda *_: True)
    arms = (
        ArmKey(learner=Learner.LOCAL, condition=ExposureCondition.PEER_PRESENT, dose=None),
        *(
            ArmKey(learner=learner, condition=condition, dose=None)
            for learner in spec.learners
            if learner is not Learner.LOCAL
            for condition in spec.conditions
        ),
    )
    execution = ExecutionRecord(
        revision=revision,
        sources_clean=True,
        executed_at=datetime.now(UTC),
        protocol=CONFIG.fingerprint(),
        resolved_configuration=CONFIG.resolved_configuration(spec, key.mode),
        data=data,
    )
    manifest = RunManifest(
        key=key,
        partition=PartitionKey(
            seed=key.seed,
            salt=key.salt,
            grouping=spec.grouping,
            profile=spec.eligibility,
            selection=spec.partition_selection,
        ),
        targets=targets,
        arms=arms,
        budget=CONFIG.experiments.budgets[spec.budget],
        training=fingerprint_model(CONFIG.training_for(key.mode)),
        config=CONFIG.run_fingerprint(spec, key.mode),
        provenance=provenance,
        environment=EnvironmentRecord(
            python="test",
            platform="test",
            torch="test",
            numpy="test",
            polars="test",
            scikit_learn="test",
            device=Device.CPU,
        ),
        status=RunStatus.COMPLETED,
        execution=execution,
    )
    checks = (
        ValidationCheck.HIDDEN_FAMILY_ABSENT_FROM_TARGET,
        ValidationCheck.PEER_FAMILY_PRESENT,
        ValidationCheck.FAMILY_ABSENT_EVERYWHERE,
        ValidationCheck.SAMPLE_SIZE_MATCHED,
        ValidationCheck.BLEND_COMPONENT_ROWS,
        ValidationCheck.TRAINING_EXCLUDES_TEST,
        ValidationCheck.THRESHOLD_FROM_BENIGN_CALIBRATION,
        ValidationCheck.HIDDEN_ROWS_IN_TEST_ONLY,
        ValidationCheck.OPERATING_POINT_REALISED,
    )
    validations = ValidationDocument(
        validations=tuple(
            ValidationRecord(
                check=check,
                passed=check is not ValidationCheck.OPERATING_POINT_REALISED,
                detail="test",
            )
            for check in checks
        )
    )
    write_record(
        paths.run_file(key, Artifact.STATUS),
        RunStatusDocument(status=RunStatus.COMPLETED, reason=None),
    )
    write_record(paths.run_file(key, Artifact.MANIFEST), manifest)
    write_record(paths.run_file(key, Artifact.VALIDATION), validations)
    write_record(paths.provenance_file(paths.run_dir(key)), provenance)
    write_table(pl.DataFrame({"value": [1]}), paths.run_metric_file(key, Artifact.SUMMARY))
    required = (
        *(
            paths.run_file(key, item)
            for item in (
                Artifact.EXPOSURE,
                Artifact.NOVELTY,
                Artifact.THRESHOLDS,
                Artifact.TRAINING,
            )
        ),
        *(
            paths.run_metric_file(key, item)
            for item in (
                Artifact.CLIENT_METRICS,
                Artifact.FAMILY_METRICS,
                Artifact.DISCRIMINATION,
                Artifact.OPERATING_POINTS,
            )
        ),
        *(paths.run_scores_file(key, arm) for arm in arms),
        *(paths.run_models_file(key, arm) for arm in arms),
    )
    for file in required:
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(b"test")
    inventory = tuple(
        WorkingSourceFile(
            name=file.relative_to(paths.root).as_posix(), digest=fingerprint_file(file)
        )
        for file in paths.run_artifact_files(key, arms)
    )
    write_record(
        paths.run_file(key, Artifact.MANIFEST), manifest.model_copy(update={"outputs": inventory})
    )
    assert campaign.preflight(paths, CONFIG, (key,)) == revision
    monkeypatch.setattr(campaign, "run_sources_match", lambda *_: False)
    with pytest.raises(CtkError, match="incompatible or incomplete"):
        campaign.preflight(paths, CONFIG, (key,))
    monkeypatch.setattr(campaign, "run_sources_match", lambda *_: True)
    invalid = validations.model_copy(
        update={
            "validations": (
                validations.validations[0].model_copy(update={"passed": False}),
                *validations.validations[1:],
            )
        }
    )
    write_record(paths.run_file(key, Artifact.VALIDATION), invalid)
    with pytest.raises(CtkError, match="incompatible or incomplete"):
        campaign.preflight(paths, CONFIG, (key,))


@pytest.mark.parametrize("duplicate_key", [True, False])
def test_preflight_rejects_duplicate_runs_and_output_paths(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, duplicate_key: bool
) -> None:
    paths = Paths(tmp_path)
    first, second = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[:2]
    monkeypatch.setattr(campaign, "sources_are_clean", lambda *_: True)
    if duplicate_key:
        second = first
    else:
        monkeypatch.setattr(Paths, "run_dir", lambda *_: tmp_path / "same-output")
    monkeypatch.setattr(
        campaign.run, "require_plans", lambda *_: pytest.fail("collision must stop preflight")
    )
    with pytest.raises(CtkError, match="duplicate run identities or output paths"):
        campaign.preflight(paths, CONFIG, (first, second))


def test_preflight_rejects_orphaned_run_artifacts(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    paths = Paths(tmp_path)
    key = CONFIG.campaign_keys(ExperimentName.CONTROLLED_EXPOSURE)[0]
    orphan = paths.run_metric_file(key, Artifact.SUMMARY)
    orphan.parent.mkdir(parents=True)
    orphan.write_bytes(b"preserved")
    monkeypatch.setattr(campaign, "sources_are_clean", lambda *_: True)
    monkeypatch.setattr(campaign, "git_revision", lambda *_: "a" * 40)
    monkeypatch.setattr(campaign.run, "require_plans", lambda *_: None)
    monkeypatch.setattr(
        campaign.planning,
        "planned_targets",
        lambda *_: PlannedTargets(
            status=RunStatus.COMPLETED,
            targets=(TargetPair(client=ClientId.ANZHI, family="alpha"),),
        ),
    )
    with pytest.raises(CtkError, match="artifacts without a status"):
        campaign.preflight(paths, CONFIG, (key,))
    assert orphan.read_bytes() == b"preserved"


def test_temporal_reuse_requires_complete_matching_protocol_evidence(tmp_path: Path) -> None:
    from ctk_android.data.cache import temporal_input_files

    paths = Paths(tmp_path)
    key = CONFIG.campaign_keys(ExperimentName.TEMPORAL_PERMISSIONS)[0]
    protocol = TemporalCandidateSpec(
        layout=TemporalLayout.SUBSET,
        fit_end="2018-01",
        calibration_end="2019-01",
        clients=("appchina", "play.google.com"),
    )
    inputs = tuple(
        WorkingSourceFile(name=file.relative_to(paths.root).as_posix(), digest="a" * 64)
        for file in temporal_input_files(paths, CONFIG)
    )
    checks = tuple(
        ValidationRecord(check=check, passed=True, detail="verified")
        for check in campaign.partitions.temporal_protocol_checks()
    )
    temporal = TemporalRunProvenance(
        protocol=protocol,
        preparation_config=CONFIG.temporal_permissions().fingerprint(),
        inputs=inputs,
        validations=checks,
        family_audit="b" * 64,
        feature_audit="c" * 64,
    )
    manifest = RunManifest.model_construct(
        temporal=temporal, inputs=inputs, evidence_class=EvidenceClass.POST_HOC_DIAGNOSTIC
    )
    plan = PlanSummary(
        mode=ExecutionMode.TEMPORAL,
        config_fingerprint=CONFIG.fingerprint(),
        runs=1,
        infeasible=0,
        seeds=(key.seed,),
        temporal_protocol=protocol,
    )
    write_record(paths.plan_file(key.mode, Artifact.PLAN), plan)
    validations = ValidationDocument(validations=checks)
    assert campaign.temporal_run_intact(paths, CONFIG, key, manifest, validations)
    assert not campaign.temporal_run_intact(
        paths, CONFIG, key, manifest, ValidationDocument(validations=checks[:-1])
    )
    assert not campaign.temporal_run_intact(
        paths, CONFIG, key, manifest.model_copy(update={"inputs": inputs[:-1]}), validations
    )
    invalid_temporal = temporal.model_copy(update={"validations": checks[:-1]})
    assert not campaign.temporal_run_intact(
        paths, CONFIG, key, manifest.model_copy(update={"temporal": invalid_temporal}), validations
    )


def test_reference_manifest_distinguishes_source_chronology_from_randomized_checks(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from ctk_android.data.cache import fingerprint_model, temporal_input_files
    from ctk_android.reporting import artifacts
    from ctk_android.types import TemporalInputFingerprint, TemporalReferenceIdentity

    paths = Paths(tmp_path)
    key = CONFIG.campaign_keys(ExperimentName.TEMPORAL_REFERENCE)[0]
    protocol = TemporalCandidateSpec(
        layout=TemporalLayout.SUBSET,
        fit_end="2018-01",
        calibration_end="2019-01",
        clients=("appchina", "play.google.com"),
    )
    inputs = tuple(
        WorkingSourceFile(name=file.relative_to(paths.root).as_posix(), digest="a" * 64)
        for file in temporal_input_files(paths, CONFIG)
    )
    source_checks = tuple(
        ValidationRecord(check=check, passed=True, detail="source")
        for check in campaign.partitions.temporal_protocol_checks()
    )
    reference_checks = tuple(
        ValidationRecord(check=check, passed=True, detail="reference")
        for check in campaign.partitions.temporal_reference_checks()
    )
    temporal = TemporalRunProvenance(
        protocol=protocol,
        preparation_config=CONFIG.temporal_permissions().fingerprint(),
        inputs=inputs,
        validations=source_checks,
        family_audit="b" * 64,
        feature_audit="c" * 64,
        reference=TemporalReferenceIdentity.model_construct(
            seed=key.seed, method=TemporalReferenceMethod.GROUP_RANDOMIZED_CONFIGURED_PROPORTIONS
        ),
        reference_validations=reference_checks,
    )
    manifest = RunManifest.model_construct(
        temporal=temporal, evidence_class=EvidenceClass.POST_HOC_DIAGNOSTIC
    )
    summary = PlanSummary(
        mode=key.mode,
        config_fingerprint=CONFIG.fingerprint(),
        runs=1,
        infeasible=0,
        seeds=(key.seed,),
        temporal_protocol=protocol,
        temporal_inputs="d" * 64,
    )
    monkeypatch.setattr(artifacts, "read_record", lambda *_: summary)
    monkeypatch.setattr(artifacts, "temporal_input_fingerprint", lambda *_: "d" * 64)
    monkeypatch.setattr(artifacts, "temporal_input_inventory", lambda *_: inputs)
    monkeypatch.setattr(artifacts.planning, "run_state", lambda *_: SimpleNamespace(intact=True))
    monkeypatch.setattr(artifacts.planning, "reference_manifest_matches_plan", lambda *_: True)
    assert artifacts.temporal_manifest_valid(
        paths, CONFIG, key, manifest, ValidationDocument(validations=reference_checks)
    )
    assert not artifacts.temporal_manifest_valid(
        paths, CONFIG, key, manifest, ValidationDocument(validations=reference_checks[:-1])
    )
    assert not artifacts.temporal_manifest_valid(
        paths,
        CONFIG,
        key,
        manifest,
        ValidationDocument(validations=(*reference_checks, *source_checks)),
    )
    target = TargetPair(client=ClientId.APPCHINA, family="alpha")
    assert temporal.reference is not None
    identity = temporal.reference.model_copy(
        update={
            "targets": (target,),
            "protocol": protocol,
            "preparation_config": temporal.preparation_config,
            "reference_config": "p",
            "input_digest": fingerprint_model(
                TemporalInputFingerprint(config=temporal.preparation_config, inputs=inputs)
            ),
        }
    )
    execution = ExecutionRecord.model_construct(
        protocol="p",
        revision="snapshot",
        sources_clean=False,
        workspace_snapshot_digest="s",
        data=DataFingerprints(lamda="a" * 64, androzoo="b" * 64, mcndroid_inventory=None),
    )
    reference = manifest.model_copy(
        update={
            "key": key,
            "targets": (target,),
            "training": "training",
            "budget": 10,
            "execution": execution,
            "temporal": temporal.model_copy(update={"reference": identity}),
        }
    )
    chronological = reference.model_copy(
        update={
            "key": key.model_copy(update={"experiment": ExperimentName.TEMPORAL_PERMISSIONS}),
            "temporal": temporal.model_copy(
                update={"reference": None, "reference_validations": ()}
            ),
        }
    )
    assert artifacts.temporal_pair_matches(reference, chronological)
    legacy_identity = identity.model_copy(
        update={"method": TemporalReferenceMethod.GROUP_RANDOMIZED_MATCHED_PROPORTIONS}
    )
    assert artifacts.temporal_pair_matches(
        reference.model_copy(
            update={"temporal": temporal.model_copy(update={"reference": legacy_identity})}
        ),
        chronological,
    )
    assert artifacts.temporal_manifest_valid(
        paths,
        CONFIG,
        key,
        reference,
        ValidationDocument(validations=reference_checks),
        chronological,
    )
    assert chronological.temporal is not None
    for changed in (
        chronological.model_copy(update={"targets": ()}),
        chronological.model_copy(update={"training": "different"}),
        chronological.model_copy(
            update={
                "temporal": chronological.temporal.model_copy(update={"feature_audit": "different"})
            }
        ),
        chronological.model_copy(
            update={
                "execution": execution.model_copy(update={"workspace_snapshot_digest": "different"})
            }
        ),
    ):
        assert not artifacts.temporal_pair_matches(reference, changed)
    incorrect_identity = identity.model_copy(update={"input_digest": "incorrect"})
    assert not artifacts.temporal_pair_matches(
        reference.model_copy(
            update={"temporal": temporal.model_copy(update={"reference": incorrect_identity})}
        ),
        chronological,
    )
    unverified = execution.model_copy(update={"workspace_snapshot_digest": None})
    assert not artifacts.temporal_pair_matches(
        reference.model_copy(update={"execution": unverified}),
        chronological.model_copy(update={"execution": unverified}),
    )
