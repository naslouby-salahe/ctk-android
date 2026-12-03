from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import polars as pl
import pytest

import ctk_android.workflows.report as workflow
from ctk_android.config import load_config
from ctk_android.data.cache import write_table
from ctk_android.enums import (
    Artifact,
    EvidenceClass,
    ExecutionMode,
    ExperimentName,
    PromotionBlock,
    PromotionState,
    Stage,
    StudyName,
)
from ctk_android.paths import Paths
from ctk_android.types import DesignPromotion, PromotionDecision, RunEvidence
from tests.architecture.source_index import REPO_ROOT


def _typed_callback(callback: Callable[..., Any]) -> Callable[..., Any]:
    return callback


CONFIG = load_config(Paths(REPO_ROOT))
MODE = ExecutionMode.DESIGN_STUDIES
EMPTY = pl.DataFrame()
EVIDENCE = RunEvidence(
    index=EMPTY,
    summary=pl.DataFrame({"present": [True]}),
    clients=EMPTY,
    families=EMPTY,
    exposure=EMPTY,
    novelty=EMPTY,
)


def _shared(monkeypatch: pytest.MonkeyPatch) -> list[tuple[Path, pl.DataFrame]]:
    writes: list[tuple[Path, pl.DataFrame]] = []
    monkeypatch.setattr(
        workflow, "collect_evidence", _typed_callback(lambda *_args, **_kwargs: EVIDENCE)
    )
    monkeypatch.setattr(
        workflow, "write_table", _typed_callback(lambda table, path: writes.append((path, table)))
    )
    monkeypatch.setattr(workflow, "records_to_frame", _typed_callback(lambda _rows: EMPTY))
    return writes


def test_exact_dose_writes_all_outputs_and_builds_promotion_request(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    writes = _shared(monkeypatch)
    names = (ExperimentName.EXACT_EFFECTIVE_DOSE_PRIMARY,)
    monkeypatch.setattr(workflow, "dose_experiments", _typed_callback(lambda *_args: names))
    monkeypatch.setattr(
        workflow,
        "dose_effects",
        _typed_callback(lambda *_args: SimpleNamespace(seeds=EMPTY, rows=[])),
    )
    monkeypatch.setattr(workflow, "dose_family_curves", _typed_callback(lambda *_args: EMPTY))
    monkeypatch.setattr(workflow, "dose_consistency", _typed_callback(lambda *_args: EMPTY))
    requests: list[DesignPromotion] = []
    monkeypatch.setattr(
        workflow,
        "promote_design_study",
        _typed_callback(
            lambda _paths, _config, _mode, request: requests.append(request) or "promoted"
        ),
    )

    assert workflow.run_exact_dose(Paths(tmp_path), CONFIG, MODE) == "promoted"
    assert len(writes) == 5
    assert requests[0].study is StudyName.EXACT_DOSE
    assert requests[0].index_artifact is Artifact.DOSE_RUN_INDEX
    assert len(requests[0].artifacts) == 4


@pytest.mark.parametrize(("complete", "eligible"), [(False, True), (True, False), (True, True)])
def test_placebo_controls_collects_placebos_and_matched_effects(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, complete: bool, eligible: bool
) -> None:
    writes = _shared(monkeypatch)
    names = (ExperimentName.PLACEBO_ROBUST_PRIMARY,)
    matched_index = pl.DataFrame(
        {"seed": list(range(20)), "status": ["completed" if complete else "incomplete"] * 20}
    )
    matched_evidence = EVIDENCE.model_copy(update={"index": matched_index})
    monkeypatch.setattr(
        workflow,
        "collect_evidence",
        _typed_callback(
            lambda *_args, **kwargs: EVIDENCE if kwargs.get("only") == names else matched_evidence
        ),
    )
    monkeypatch.setattr(workflow, "controls_experiments", _typed_callback(lambda *_args: names))
    monkeypatch.setattr(
        workflow,
        "controls_effects",
        _typed_callback(lambda *_args: SimpleNamespace(seeds=EMPTY, rows=[])),
    )
    monkeypatch.setattr(workflow, "collect_placebo_pairs", _typed_callback(lambda *_args: EMPTY))
    monkeypatch.setattr(workflow, "placebo_table", _typed_callback(lambda _table: EMPTY))
    monkeypatch.setattr(workflow, "operating_calibration", _typed_callback(lambda *_: EMPTY))
    monkeypatch.setattr(workflow, "validated_manifest", _typed_callback(lambda *_: None))
    summary = pl.DataFrame({"mean": [0.1]}) if eligible else EMPTY
    monkeypatch.setattr(
        workflow, "matched_replacement_summary", _typed_callback(lambda *_: summary)
    )
    promotion: list[DesignPromotion] = []
    monkeypatch.setattr(
        workflow,
        "promote_design_study",
        _typed_callback(
            lambda _paths, _config, _mode, request: (
                promotion.append(request)
                or PromotionDecision(state=PromotionState.PROMOTED, blocks=())
            )
        ),
    )

    decision = workflow.run_placebo_controls(Paths(tmp_path), CONFIG, MODE)
    promoted = complete and eligible
    assert decision.state is (PromotionState.PROMOTED if promoted else PromotionState.BLOCKED)
    expected_blocks = (
        ()
        if promoted
        else (PromotionBlock.NO_ELIGIBLE_CELLS if complete else PromotionBlock.RUNS_INCOMPLETE,)
    )
    assert decision.blocks == expected_blocks
    assert len(writes) == 8
    if promoted:
        assert promotion[0].index_artifact is Artifact.CONTROLS_RUN_INDEX
        assert Artifact.CONTROLS_MATCHED_SEEDS not in promotion[0].artifacts
        assert promotion[1].study is StudyName.MATCHED_REPLACEMENT
        assert promotion[1].evidence_class is EvidenceClass.POST_HOC_DIAGNOSTIC
        assert Artifact.CONTROLS_MATCHED_CALIBRATION in promotion[1].artifacts
    else:
        assert not promotion
    assert any(path.name == Artifact.CONTROLS_MATCHED_SEEDS for path, _ in writes)
    summaries = [table for path, table in writes if path.name == Artifact.CONTROLS_MATCHED_EFFECTS]
    assert len(summaries) == 1
    assert summaries[0].equals(summary) if complete else summaries[0].is_empty()
    matched = [table for path, table in writes if path.name == Artifact.CONTROLS_MATCHED_INDEX]
    assert len(matched) == 1
    assert matched[0].equals(matched_index)


def test_representation_study_builds_seed_targets_and_outputs(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    writes = _shared(monkeypatch)
    names = workflow.representation_experiments(CONFIG, MODE)
    assert names
    monkeypatch.setattr(
        workflow, "representation_experiments", _typed_callback(lambda *_args: names)
    )
    monkeypatch.setattr(
        workflow, "planned_targets", _typed_callback(lambda *_args: SimpleNamespace(targets=()))
    )
    monkeypatch.setattr(workflow, "read_family_set", _typed_callback(lambda *_args: ("family",)))
    monkeypatch.setattr(
        workflow,
        "representation_tables",
        _typed_callback(lambda *_args: SimpleNamespace(seeds=EMPTY, effects=[], levels=[])),
    )

    monkeypatch.setattr(
        workflow, "promote_design_study", _typed_callback(lambda *_args: "promoted")
    )

    result = workflow.run_representation_study(Paths(tmp_path), CONFIG, MODE)

    assert result == "promoted"
    assert len(writes) == 5
    assert all(path.parent.name == MODE for path, _ in writes)


def test_large_family_analysis_writes_metrics_and_stability_tables(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    writes = _shared(monkeypatch)
    frame = pl.DataFrame({"value": [1.0]})
    monkeypatch.setattr(workflow, "_planned_families", _typed_callback(lambda *_args: 4))
    monkeypatch.setattr(workflow, "_fresh_seed_pairs", _typed_callback(lambda *_args: {}))
    monkeypatch.setattr(workflow, "large_seed_effects", _typed_callback(lambda *_args: frame))
    monkeypatch.setattr(
        workflow, "large_family_effect_table", _typed_callback(lambda *_args: frame)
    )
    monkeypatch.setattr(workflow, "large_family_summary", _typed_callback(lambda *_args: frame))
    monkeypatch.setattr(workflow, "stability_seed_table", _typed_callback(lambda *_args: frame))
    monkeypatch.setattr(
        workflow, "eligibility_stability_table", _typed_callback(lambda *_args: frame)
    )
    monkeypatch.setattr(
        workflow, "eligibility_stability_summary", _typed_callback(lambda *_args: frame)
    )
    write_table(EMPTY, Paths(tmp_path).stage_file(Stage.FAMILIES, Artifact.LARGE_SELECTION))

    monkeypatch.setattr(workflow, "promote_large_family", _typed_callback(lambda *_args: "done"))

    result = workflow.run_large_family(Paths(tmp_path), CONFIG, MODE)

    assert result == "done"
    assert len(writes) == 7
    assert {path.name for path, _ in writes} >= {
        Artifact.LARGE_FAMILY_CTK,
        Artifact.LARGE_FAMILY_STABILITY,
        Artifact.LARGE_FAMILY_SUMMARY,
    }


def test_empty_evidence_stops_study_workflows_before_analysis(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    paths = Paths(tmp_path)
    empty = EVIDENCE.model_copy(update={"summary": EMPTY})
    monkeypatch.setattr(
        workflow, "collect_evidence", _typed_callback(lambda *_args, **_kwargs: empty)
    )
    for name, function in (
        ("dose_experiments", workflow.run_exact_dose),
        ("controls_experiments", workflow.run_placebo_controls),
        ("representation_experiments", workflow.run_representation_study),
    ):
        monkeypatch.setattr(
            workflow,
            name,
            _typed_callback(lambda *_args: (ExperimentName.EXACT_EFFECTIVE_DOSE_PRIMARY,)),
        )
        with pytest.raises(workflow.CtkError):
            function(paths, CONFIG, MODE)
