from dataclasses import dataclass
from pathlib import Path
from typing import Annotated

import typer

from ctk_android import logs
from ctk_android.config import Config, load_config
from ctk_android.enums import (
    CampaignRunStatus,
    CliCommand,
    CliMessage,
    Column,
    ConfigField,
    ErrorMessage,
    ExecutionMode,
    ExperimentName,
    LogEvent,
    LogField,
    Representation,
    RunStatus,
    Separator,
    Verdict,
)
from ctk_android.logs import Stopwatch, bind, configure_logging
from ctk_android.paths import Paths
from ctk_android.types import (
    CampaignResume,
    CtkError,
    FixedPermissionsAudit,
    Overwrite,
    Passed,
    PreflightOnly,
    ProvisionalCampaign,
    RandomSeed,
    ReferenceSeed,
    SnapshotVerify,
    TemporalAudit,
    TemporalPreparedStudy,
    TemporalReferenceReport,
    ValidationRecords,
)
from ctk_android.workflows import campaign as campaign_workflow
from ctk_android.workflows import operations as operations_workflow
from ctk_android.workflows import preprocess as preprocess_workflow
from ctk_android.workflows import provisional_report as provisional_report_workflow
from ctk_android.workflows import report as report_workflow
from ctk_android.workflows import run as run_workflow

app = typer.Typer(no_args_is_help=True, add_completion=False)


@dataclass(frozen=True)
class CliContext:
    paths: Paths
    config: Config
    watch: Stopwatch


def _context(command: CliCommand) -> CliContext:
    paths = Paths.discover(Path.cwd())
    if paths.is_snapshot_workspace():
        paths.prepare_snapshot_workspace()
    config = load_config(paths)
    configure_logging(paths, command, config.project.logging_level)
    bind({LogField.COMMAND: command})
    logs.info(
        LogEvent.COMMAND_STARTED,
        {
            LogField.CONFIG_FINGERPRINT: config.fingerprint(),
            LogField.DEVICE: config.project.device,
        },
    )
    return CliContext(paths=paths, config=config, watch=Stopwatch())


def _finished(context: CliContext, verdict: Verdict) -> None:
    logs.info(
        LogEvent.COMMAND_FINISHED,
        {LogField.STATUS: verdict, LogField.SECONDS: context.watch.seconds()},
    )


def _failed(context: CliContext, error: CtkError) -> None:
    logs.error(
        LogEvent.COMMAND_FAILED,
        {
            LogField.REASON: error.reason,
            LogField.ERROR: f"{error}",
            LogField.SECONDS: context.watch.seconds(),
        },
    )


@app.command(name=CliCommand.DOCTOR)
def doctor() -> None:
    context = _context(CliCommand.DOCTOR)
    results = operations_workflow.run_doctor(context.paths, context.config)
    for result in results:
        verdict = Verdict.PASS if result.passed else Verdict.FAIL
        typer.echo(
            CliMessage.DOCTOR_LINE.format(verdict=verdict, check=result.check, detail=result.detail)
        )
    healthy = all(result.passed for result in results)
    _finished(context, Verdict.PASS if healthy else Verdict.FAIL)
    if not healthy:
        raise typer.Exit(code=1)


@app.command(name=CliCommand.PREPROCESS)
def preprocess(overwrite: Annotated[Overwrite, typer.Option()] = False) -> None:
    context = _context(CliCommand.PREPROCESS)
    try:
        reports = preprocess_workflow.run_preprocess(context.paths, context.config, overwrite)
    except CtkError as error:
        typer.echo(CliMessage.FAILURE_LINE.format(reason=error.reason, error=error))
        _failed(context, error)
        raise typer.Exit(code=1) from error
    for report in reports:
        typer.echo(
            CliMessage.STAGE_LINE.format(
                stage=report.stage, reused=report.reused, directory=report.directory
            )
        )
    _finished(context, Verdict.PASS)


@app.command(name=CliCommand.PLAN)
def plan(mode: ExecutionMode) -> None:
    context = _context(CliCommand.PLAN)
    try:
        planned = operations_workflow.run_plan(context.paths, context.config, mode)
    except CtkError as error:
        typer.echo(CliMessage.FAILURE_LINE.format(reason=error.reason, error=error))
        _failed(context, error)
        raise typer.Exit(code=1) from error
    typer.echo(CliMessage.PLANNED.format(count=len(planned), mode=mode))
    _finished(context, Verdict.PASS)


@app.command(name=CliCommand.SMOKE)
def smoke(overwrite: Annotated[Overwrite, typer.Option()] = False) -> None:
    context = _context(CliCommand.SMOKE)
    try:
        reports = run_workflow.run_smoke(context.paths, context.config, overwrite)
    except CtkError as error:
        typer.echo(CliMessage.FAILURE_LINE.format(reason=error.reason, error=error))
        _failed(context, error)
        raise typer.Exit(code=1) from error
    for report in reports:
        typer.echo(CliMessage.SMOKE_LINE.format(status=report.status, directory=report.directory))
    _finished(context, Verdict.PASS)


@app.command(name=CliCommand.RUN)
def run(
    experiment: ExperimentName,
    overwrite: Annotated[Overwrite, typer.Option()] = False,
) -> None:
    context = _context(CliCommand.RUN)
    try:
        reports = run_workflow.run_experiment(context.paths, context.config, experiment, overwrite)
    except CtkError as error:
        typer.echo(CliMessage.FAILURE_LINE.format(reason=error.reason, error=error))
        _failed(context, error)
        raise typer.Exit(code=1) from error
    for report in reports:
        typer.echo(
            CliMessage.RUN_LINE.format(
                experiment=report.key.experiment,
                mode=report.key.mode,
                seed=report.key.seed,
                salt=report.key.salt,
                status=report.status,
            )
        )
    unfinished = [report for report in reports if report.status is not RunStatus.COMPLETED]
    if unfinished:
        _finished(context, Verdict.FAIL)
        raise typer.Exit(code=1)
    _finished(context, Verdict.PASS)


@app.command(name=CliCommand.STATUS)
def status() -> None:
    context = _context(CliCommand.STATUS)
    campaign = operations_workflow.run_status(context.paths, context.config)
    for summary in campaign.experiments:
        counts = summary.counts
        typer.echo(
            CliMessage.STATUS_LINE.format(
                state=counts.state,
                experiment=summary.experiment,
                modes=Separator.COMMA.join(summary.modes),
                expected=counts.expected,
                completed=counts.completed,
                missing=counts.missing,
                failed=counts.failed,
                infeasible=counts.infeasible,
                invalid=counts.invalid,
            )
        )
    total = campaign.total
    typer.echo(
        CliMessage.STATUS_TOTAL_LINE.format(
            state=total.state,
            experiments=len(campaign.experiments),
            expected=total.expected,
            completed=total.completed,
            missing=total.missing,
            failed=total.failed,
            infeasible=total.infeasible,
            invalid=total.invalid,
        )
    )
    _finished(context, Verdict.PASS)


@app.command(name=CliCommand.REPORT)
def report() -> None:
    context = _context(CliCommand.REPORT)
    try:
        stages = report_workflow.run_report(context.paths, context.config)
    except CtkError as error:
        typer.echo(CliMessage.FAILURE_LINE.format(reason=error.reason, error=error))
        _failed(context, error)
        raise typer.Exit(code=1) from error
    for stage in stages:
        typer.echo(CliMessage.REPORT_STAGE_LINE.format(stage=stage))
    typer.echo(CliMessage.REPORT_DONE_LINE)
    _finished(context, Verdict.PASS)


@app.command(name=CliCommand.TEMPORAL_AUDIT)
def temporal_audit(
    representation: Annotated[Representation | None, typer.Option()] = None,
    fixed_permissions: Annotated[FixedPermissionsAudit, typer.Option()] = False,
    prepare_permissions: Annotated[FixedPermissionsAudit, typer.Option()] = False,
    reference_seed: Annotated[ReferenceSeed | None, typer.Option(min=0)] = None,
) -> None:
    if reference_seed is not None and not prepare_permissions:
        raise typer.BadParameter(ErrorMessage.TEMPORAL_REFERENCE_REQUIRES_PREPARATION)
    context = _context(CliCommand.TEMPORAL_AUDIT)
    selected = (
        Representation.LAMDA_STATIC
        if (fixed_permissions or prepare_permissions) and representation is None
        else representation
    )
    config = context.config
    if selected is not None:
        config = config.model_copy(
            update={
                ConfigField.PROJECT: config.project.model_copy(
                    update={ConfigField.TEMPORAL_REPRESENTATION: selected}
                )
            }
        )
    typer.echo(CliMessage.TEMPORAL_EFFECTIVE_CONFIG.format(fingerprint=config.fingerprint()))
    try:
        if prepare_permissions:
            prepared = operations_workflow.prepare_temporal_permissions(context.paths, config)
            reference = (
                operations_workflow.audit_matched_reference(
                    prepared, config, RandomSeed(reference_seed)
                )
                if reference_seed is not None
                else None
            )
            ready = _echo_prepared(prepared, reference, reference_seed)
        else:
            ready = _echo_candidates(
                operations_workflow.run_temporal_audit(context.paths, config, fixed_permissions)
            )
    except CtkError as error:
        typer.echo(CliMessage.FAILURE_LINE.format(reason=error.reason, error=error))
        _failed(context, error)
        raise typer.Exit(code=1) from error
    _finished(context, Verdict.PASS if ready else Verdict.FAIL)
    if not ready:
        raise typer.Exit(code=1)


def _echo_validations(validations: ValidationRecords) -> None:
    for validation in validations:
        typer.echo(
            CliMessage.DOCTOR_LINE.format(
                verdict=Verdict.PASS if validation.passed else Verdict.FAIL,
                check=validation.check,
                detail=validation.detail,
            )
        )


def _echo_temporal_reference(
    reference: TemporalReferenceReport, seed: ReferenceSeed | None
) -> None:
    typer.echo(CliMessage.TEMPORAL_REFERENCE.format(seed=seed))
    typer.echo(
        reference.audit.study.table.group_by(Column.CLIENT, Column.ROLE)
        .len()
        .sort(Column.CLIENT, Column.ROLE)
        .write_csv()
    )
    typer.echo(CliMessage.TEMPORAL_REFERENCE_CLIENTS)
    typer.echo(reference.audit.clients.write_csv())
    typer.echo(CliMessage.TEMPORAL_REFERENCE_TARGETS)
    typer.echo(reference.audit.targets.write_csv())
    typer.echo(CliMessage.TEMPORAL_REFERENCE_READY.format(ready=reference.audit.ready))
    _echo_validations(reference.audit.validations)
    typer.echo(CliMessage.TEMPORAL_REFERENCE_IDENTITY)
    typer.echo(reference.identity.model_dump_json())


def _echo_prepared(
    prepared: TemporalPreparedStudy,
    reference: TemporalReferenceReport | None,
    seed: ReferenceSeed | None,
) -> Passed:
    typer.echo(prepared.protocol.model_dump_json())
    typer.echo(
        CliMessage.TEMPORAL_PREPARED.format(
            rows=prepared.study.features.shape[0],
            features=prepared.study.features.shape[1],
            targets=len(prepared.targets),
        )
    )
    if reference is not None:
        _echo_temporal_reference(reference, seed)
    _echo_validations(prepared.validations)
    return reference is None or reference.audit.ready


def _echo_candidates(table: TemporalAudit) -> Passed:
    for candidate in table.candidates:
        typer.echo(candidate.model_dump_json())
    typer.echo(CliMessage.TEMPORAL_CLIENT_AUDIT)
    typer.echo(table.clients.write_csv())
    typer.echo(CliMessage.TEMPORAL_FAMILY_AUDIT)
    if table.families.height:
        typer.echo(table.families.write_csv())
    else:
        typer.echo(CliMessage.TEMPORAL_NO_FAMILIES)
    if table.permission_features is not None:
        typer.echo(CliMessage.TEMPORAL_PERMISSION_AUDIT)
        typer.echo(table.permission_features.write_csv())
    _echo_validations(table.validations)
    return all(validation.passed for validation in table.validations)


@app.command(name=CliCommand.PROVISIONAL_REPORT)
def provisional_report(evidence: Annotated[Path | None, typer.Option()] = None) -> None:
    context = _context(CliCommand.PROVISIONAL_REPORT)
    try:
        directory = provisional_report_workflow.run_provisional_report(
            context.paths,
            context.config,
            None if evidence is None else Paths(evidence.resolve()),
        )
    except CtkError as error:
        typer.echo(CliMessage.FAILURE_LINE.format(reason=error.reason, error=error))
        _failed(context, error)
        raise typer.Exit(code=1) from error
    typer.echo(CliMessage.PROVISIONAL_REPORT_DONE.format(directory=directory))
    _finished(context, Verdict.PASS)


@app.command(name=CliCommand.CAMPAIGN)
def campaign(
    provisional: Annotated[ProvisionalCampaign, typer.Option()] = False,
    preflight_only: Annotated[PreflightOnly, typer.Option()] = False,
    resume: Annotated[CampaignResume, typer.Option()] = False,
) -> None:
    context = _context(CliCommand.CAMPAIGN)
    try:
        if preflight_only:
            count = campaign_workflow.check_campaign(
                context.paths, context.config, provisional, resume
            )
            typer.echo(CliMessage.CAMPAIGN_PREFLIGHT.format(count=count))
            _finished(context, Verdict.PASS)
            return
        result = campaign_workflow.run_campaign(context.paths, context.config, provisional, resume)
    except CtkError as error:
        typer.echo(CliMessage.FAILURE_LINE.format(reason=error.reason, error=error))
        _failed(context, error)
        raise typer.Exit(code=1) from error
    completed = sum(item.status is CampaignRunStatus.COMPLETED for item in result.outcomes)
    typer.echo(
        CliMessage.CAMPAIGN_DONE.format(
            journal=result.journal, completed=completed, total=len(result.outcomes)
        )
    )
    healthy = completed == len(result.outcomes) and len(result.outcomes) > 0
    _finished(context, Verdict.PASS if healthy else Verdict.FAIL)
    if not healthy:
        raise typer.Exit(code=1)


@app.command(name=CliCommand.SNAPSHOT)
def snapshot(verify: Annotated[SnapshotVerify, typer.Option()] = False) -> None:
    context = _context(CliCommand.SNAPSHOT)
    try:
        directory = campaign_workflow.source_snapshot(context.paths, verify)
    except CtkError as error:
        typer.echo(CliMessage.FAILURE_LINE.format(reason=error.reason, error=error))
        _failed(context, error)
        raise typer.Exit(code=1) from error
    typer.echo(CliMessage.SNAPSHOT_DONE.format(directory=directory))
    _finished(context, Verdict.PASS)
