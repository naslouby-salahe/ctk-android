from itertools import combinations

import numpy as np
import polars as pl

from ctk_android import logs
from ctk_android.config import Config, DataConfig, TemporalCutoffs
from ctk_android.data.cache import load_binary_matrix
from ctk_android.data.preparation import (
    classify_labels,
    controlled_pairs,
    natural_pairs,
    permute_family_labels,
    role_counts,
)
from ctk_android.enums import (
    Artifact,
    BudgetLevel,
    ClientId,
    Column,
    DetailMessage,
    EligibilityProfile,
    EligibilityReason,
    ErrorMessage,
    FailureReason,
    FamilyLabelSource,
    Grouping,
    LibraryOption,
    Market,
    PartitionSelection,
    Pattern,
    Representation,
    SplitRole,
    Stage,
    TemporalClientId,
    TemporalLayout,
    TemporalRole,
    ValidationCheck,
)
from ctk_android.paths import Paths
from ctk_android.types import (
    AssignmentsTable,
    ClientFitRowsTable,
    CtkError,
    FamilyName,
    FixedPermissionsAudit,
    GroupIds,
    IdentitiesTable,
    LabelledTable,
    PairTables,
    PartitionKey,
    PartitionResult,
    RandomSeed,
    Rank,
    RoleFrame,
    RoleSeries,
    RowCount,
    StudyData,
    StudyTable,
    Table,
    TargetPair,
    TemporalCandidate,
    TemporalCandidateSpec,
    TemporalReferenceAudit,
    TemporalSearch,
    ValidationRecord,
    ValidationRecords,
)


def assign_roles(
    group_ids: GroupIds, key: PartitionKey, attempt: Rank, config: DataConfig
) -> RoleSeries:
    group_count = group_ids.max(initial=-1).item() + 1
    rng = np.random.default_rng(np.random.SeedSequence([key.seed, key.salt, attempt]))
    position = np.empty(group_count, dtype=np.int64)
    position[rng.permutation(group_count)] = np.arange(group_count)
    group_rows = np.bincount(group_ids, minlength=group_count)
    order = np.argsort(position, kind=LibraryOption.SORT_STABLE)
    started = np.cumsum(group_rows[order]) - group_rows[order]
    fraction = started / group_ids.size
    fit_edge = config.partition.fit
    calibration_edge = fit_edge + config.partition.calibration
    role_of_ordered = np.where(fraction < fit_edge, 0, np.where(fraction < calibration_edge, 1, 2))
    role_of_group = np.empty(group_count, dtype=np.int64)
    role_of_group[order] = role_of_ordered
    codes = role_of_group[group_ids]
    role_order = list(SplitRole)
    return pl.Series(Column.ROLE, [role_order[code] for code in codes], dtype=pl.String)


def temporal_reference_checks() -> tuple[ValidationCheck, ...]:
    return (
        ValidationCheck.REFERENCE_POPULATION,
        ValidationCheck.REFERENCE_GROUP_ISOLATION,
        ValidationCheck.REFERENCE_FEATURES,
        ValidationCheck.REFERENCE_SUPPORT,
    )


@logs.step
def matched_temporal_reference(
    study: StudyData, key: PartitionKey, config: DataConfig
) -> StudyData:
    table = study.table
    if not {Column.ROW, Column.CLIENT, Column.COMPONENT, Column.ROLE} <= set(table.columns):
        raise CtkError(FailureReason.SCHEMA_MISMATCH, ErrorMessage.INVALID_TEMPORAL_REFERENCE)
    roles = tuple(table.filter(pl.col(Column.ROLE) == role).height for role in SplitRole)
    if (
        table.height != study.features.shape[0]
        or table.height == 0
        or key.grouping is not Grouping.COMPONENT
        or not np.array_equal(table[Column.ROW].to_numpy(), np.arange(table.height))
        or sum(roles) != table.height
        or not all(roles)
        or table[Column.COMPONENT].null_count()
        or table.group_by(Column.COMPONENT)
        .agg(pl.col(Column.ROLE).n_unique().alias(Column.TEMPORAL_GROUP_ROLES))
        .filter(pl.col(Column.TEMPORAL_GROUP_ROLES) != 1)
        .height
    ):
        raise CtkError(FailureReason.SCHEMA_MISMATCH, ErrorMessage.INVALID_TEMPORAL_REFERENCE)
    _, groups = np.unique(table[Column.COMPONENT].to_numpy(), return_inverse=True)
    randomized = assign_roles(groups.astype(np.int64), key, 0, config)
    return StudyData(table=table.with_columns(randomized), features=study.features)


@logs.step
def audit_temporal_reference(
    study: StudyData, targets: tuple[TargetPair, ...], config: Config
) -> TemporalReferenceAudit:
    labelled = classify_labels(study.table, config.data)
    families = tuple(dict.fromkeys(target.family for target in targets))
    roles = labelled[Column.ROLE]
    hidden = ((pl.col(Column.LABEL) == 1) & pl.col(Column.FAMILY).is_in(families)).fill_null(False)
    fit = (pl.col(Column.ROLE) == SplitRole.FIT) & ~hidden
    clients = labelled.group_by(Column.CLIENT).agg(
        (fit & (pl.col(Column.LABEL) == 0)).sum().alias(Column.FIT_BENIGN),
        (fit & (pl.col(Column.LABEL) == 1)).sum().alias(Column.FIT_MALWARE),
        ((pl.col(Column.ROLE) == SplitRole.CALIBRATION) & (pl.col(Column.LABEL) == 0))
        .sum()
        .alias(Column.CALIBRATION_BENIGN),
        ((pl.col(Column.ROLE) == SplitRole.TEST) & (pl.col(Column.LABEL) == 0))
        .sum()
        .alias(Column.TEST_BENIGN),
        ((pl.col(Column.ROLE) == SplitRole.TEST) & (pl.col(Column.LABEL) == 1))
        .sum()
        .alias(Column.TEST_MALWARE),
    )
    threshold = config.experiments.operating.min_expected_exceedances / min(
        config.experiments.operating.alphas
    )
    minimum = config.experiments.training.min_rows_per_class
    clients = clients.with_columns(
        (
            (pl.col(Column.FIT_BENIGN) >= minimum)
            & (pl.col(Column.FIT_MALWARE) >= minimum)
            & (
                pl.col(Column.FIT_BENIGN) + pl.col(Column.FIT_MALWARE)
                >= config.experiments.budgets[BudgetLevel.PRIMARY]
            )
            & (pl.col(Column.CALIBRATION_BENIGN) >= threshold)
            & (pl.col(Column.TEST_BENIGN) > 0)
            & (pl.col(Column.TEST_MALWARE) > 0)
        ).alias(Column.TEMPORAL_SUPPORTED)
    ).sort(Column.CLIENT)
    counts = role_counts(labelled, roles, families)
    pairs = controlled_pairs(
        counts,
        client_fit_rows(labelled, roles),
        config.data.eligibility[EligibilityProfile.PRIMARY],
    )
    fixed = pl.DataFrame(
        {
            Column.CLIENT: [target.client for target in targets],
            Column.FAMILY: [target.family for target in targets],
        },
        schema={Column.CLIENT: pl.String, Column.FAMILY: pl.String},
    )
    target_support = fixed.join(
        pairs, on=[Column.CLIENT, Column.FAMILY], how=LibraryOption.JOIN_LEFT
    )
    target_support = target_support.with_columns(
        pl.col(Column.ELIGIBLE).fill_null(False),
        (
            pl.col(Column.TARGET_TEST_ROWS).fill_null(0)
            >= config.data.eligibility[EligibilityProfile.PRIMARY].own_domain_min_test
        ).alias(Column.TEMPORAL_OWN_EVALUABLE),
    )
    ready = (
        len(targets) > 0
        and clients.height >= 2
        and clients.filter(pl.col(Column.TEMPORAL_SUPPORTED)).height == clients.height
        and target_support.filter(pl.col(Column.ELIGIBLE)).height == target_support.height
        and target_support.filter(pl.col(Column.TEMPORAL_OWN_EVALUABLE)).height > 0
    )
    return TemporalReferenceAudit(study=study, clients=clients, targets=target_support, ready=ready)


def temporal_partition(
    assignments: AssignmentsTable, identities: IdentitiesTable, cutoffs: TemporalCutoffs
) -> Table:
    if (
        assignments[Column.ROW].n_unique() != assignments.height
        or identities[Column.ROW].n_unique() != identities.height
    ):
        raise ValueError(ErrorMessage.INVALID_TEMPORAL_ROWS)
    joined = assignments.join(
        identities.select(Column.ROW, Column.COMPONENT), on=Column.ROW, how=LibraryOption.JOIN_LEFT
    )
    month = pl.col(Column.YEAR_MONTH).str.to_date(LibraryOption.MONTH_FORMAT, strict=False)
    provisional = (
        pl.when(month.is_null() | ~pl.col(Column.YEAR_MONTH).str.contains(Pattern.YEAR_MONTH))
        .then(pl.lit(TemporalRole.QUARANTINE))
        .when(pl.col(Column.YEAR_MONTH) < cutoffs.fit_end)
        .then(pl.lit(SplitRole.FIT))
        .when(pl.col(Column.YEAR_MONTH) < cutoffs.calibration_end)
        .then(pl.lit(SplitRole.CALIBRATION))
        .otherwise(pl.lit(SplitRole.TEST))
        .alias(Column.TEMPORAL_ROLE)
    )
    grouped = joined.with_columns(provisional).with_columns(
        pl.col(Column.TEMPORAL_ROLE)
        .n_unique()
        .over(Column.COMPONENT)
        .alias(Column.TEMPORAL_GROUP_ROLES)
    )
    return grouped.with_columns(
        pl.when(pl.col(Column.COMPONENT).is_null() | (pl.col(Column.TEMPORAL_GROUP_ROLES) > 1))
        .then(pl.lit(TemporalRole.QUARANTINE))
        .otherwise(pl.col(Column.TEMPORAL_ROLE))
        .alias(Column.TEMPORAL_ROLE)
    )


def temporal_client_support(split: Table, cutoffs: TemporalCutoffs, config: Config) -> Table:
    quarantined = split.filter(pl.col(Column.TEMPORAL_ROLE) == TemporalRole.QUARANTINE)
    retained = split.filter(pl.col(Column.TEMPORAL_ROLE) != TemporalRole.QUARANTINE)
    market = (
        pl.when(pl.col(Column.CLIENT).is_in([ClientId.PLAY_EARLY, ClientId.PLAY_LATE]))
        .then(pl.lit(TemporalClientId.GOOGLE_PLAY))
        .otherwise(pl.col(Column.CLIENT).cast(pl.String))
    )
    frames: list[Table] = []
    for layout, clients in (
        (TemporalLayout.ORIGINAL, pl.col(Column.CLIENT).cast(pl.String)),
        (TemporalLayout.MARKET, market),
    ):
        table = retained.with_columns(clients.alias(Column.TEMPORAL_CLIENT))
        role, label = pl.col(Column.TEMPORAL_ROLE), pl.col(Column.LABEL)
        support = table.group_by(Column.TEMPORAL_CLIENT).agg(
            ((role == SplitRole.FIT) & (label == 0)).sum().alias(Column.FIT_BENIGN),
            ((role == SplitRole.FIT) & (label == 1)).sum().alias(Column.FIT_MALWARE),
            ((role == SplitRole.CALIBRATION) & (label == 0)).sum().alias(Column.CALIBRATION_BENIGN),
            ((role == SplitRole.TEST) & (label == 0)).sum().alias(Column.TEST_BENIGN),
            ((role == SplitRole.TEST) & (label == 1)).sum().alias(Column.TEST_MALWARE),
        )
        threshold = config.experiments.operating.min_expected_exceedances / min(
            config.experiments.operating.alphas
        )
        required = config.experiments.training.min_rows_per_class
        supported = (
            (pl.col(Column.FIT_BENIGN) >= required)
            & (pl.col(Column.FIT_MALWARE) >= required)
            & (
                pl.col(Column.FIT_BENIGN) + pl.col(Column.FIT_MALWARE)
                >= config.experiments.budgets[BudgetLevel.PRIMARY]
            )
            & (pl.col(Column.CALIBRATION_BENIGN) >= threshold)
            & (pl.col(Column.TEST_BENIGN) > 0)
            & (pl.col(Column.TEST_MALWARE) > 0)
        )
        frames.append(
            support.with_columns(
                pl.lit(layout).alias(Column.TEMPORAL_LAYOUT),
                pl.lit(cutoffs.fit_end).alias(Column.TEMPORAL_FIT_END),
                pl.lit(cutoffs.calibration_end).alias(Column.TEMPORAL_CALIBRATION_END),
                supported.alias(Column.TEMPORAL_SUPPORTED),
                pl.lit(quarantined.height).alias(Column.TEMPORAL_QUARANTINED_ROWS),
                pl.lit(quarantined[Column.COMPONENT].drop_nulls().n_unique()).alias(
                    Column.TEMPORAL_QUARANTINED_GROUPS
                ),
            )
        )
    return pl.concat(frames)


@logs.step
def temporal_layout_audit(
    assignments: AssignmentsTable, identities: IdentitiesTable, config: Config
) -> Table:
    cutoffs = (config.project.temporal_cutoffs, *config.project.temporal_alternatives)
    tables = [
        temporal_client_support(temporal_partition(assignments, identities, cutoff), cutoff, config)
        for cutoff in cutoffs
    ]
    selected_layout = TemporalLayout.INFEASIBLE
    selected_cutoff = None
    for layout, required_count in (
        (TemporalLayout.ORIGINAL, len(ClientId)),
        (TemporalLayout.MARKET, len(Market)),
        (TemporalLayout.SUBSET, 2),
    ):
        source = TemporalLayout.MARKET if layout is TemporalLayout.SUBSET else layout
        for cutoff, table in zip(cutoffs, tables, strict=True):
            supported = table.filter(
                (pl.col(Column.TEMPORAL_LAYOUT) == source) & pl.col(Column.TEMPORAL_SUPPORTED)
            )
            if supported.height >= required_count:
                selected_layout, selected_cutoff = layout, cutoff
                break
        if selected_cutoff is not None:
            break
    all_support = pl.concat(tables)
    if all_support.height == 0:
        return pl.DataFrame(
            {
                Column.TEMPORAL_SELECTED_LAYOUT: [TemporalLayout.INFEASIBLE],
                Column.TEMPORAL_SELECTED: [False],
                Column.REPRESENTATION: [config.project.temporal_representation],
                Column.TEMPORAL_QUARANTINED_ROWS: [assignments.height],
            }
        )
    source = TemporalLayout.MARKET if selected_layout is TemporalLayout.SUBSET else selected_layout
    chosen = pl.lit(False)
    if selected_cutoff is not None:
        chosen = (
            (pl.col(Column.TEMPORAL_LAYOUT) == source)
            & (pl.col(Column.TEMPORAL_FIT_END) == selected_cutoff.fit_end)
            & (pl.col(Column.TEMPORAL_CALIBRATION_END) == selected_cutoff.calibration_end)
            & pl.col(Column.TEMPORAL_SUPPORTED)
        )
    return all_support.with_columns(
        chosen.alias(Column.TEMPORAL_SELECTED),
        pl.lit(selected_layout).alias(Column.TEMPORAL_SELECTED_LAYOUT),
        pl.lit(config.project.temporal_representation).alias(Column.REPRESENTATION),
    ).sort(
        Column.TEMPORAL_FIT_END,
        Column.TEMPORAL_CALIBRATION_END,
        Column.TEMPORAL_LAYOUT,
        Column.TEMPORAL_CLIENT,
    )


@logs.step
def temporal_study_table(
    assignments: AssignmentsTable, identities: IdentitiesTable, clients: Table
) -> StudyTable:
    if Column.TEMPORAL_CLIENT not in clients.columns:
        return pl.DataFrame()
    chosen = clients.filter(pl.col(Column.TEMPORAL_SELECTED))
    if chosen.height == 0:
        return pl.DataFrame()
    first = chosen.row(0, named=True)
    cutoffs = TemporalCutoffs(
        fit_end=first[Column.TEMPORAL_FIT_END],
        calibration_end=first[Column.TEMPORAL_CALIBRATION_END],
    )
    split = temporal_partition(assignments, identities, cutoffs)
    if first[Column.TEMPORAL_LAYOUT] == TemporalLayout.MARKET:
        client = (
            pl.when(pl.col(Column.CLIENT).is_in([ClientId.PLAY_EARLY, ClientId.PLAY_LATE]))
            .then(pl.lit(TemporalClientId.GOOGLE_PLAY))
            .otherwise(pl.col(Column.CLIENT).cast(pl.String))
        )
    else:
        client = pl.col(Column.CLIENT).cast(pl.String)
    retained = split.with_columns(client.alias(Column.TEMPORAL_CLIENT)).filter(
        (pl.col(Column.TEMPORAL_ROLE) != TemporalRole.QUARANTINE)
        & pl.col(Column.TEMPORAL_CLIENT).is_in(chosen[Column.TEMPORAL_CLIENT].implode())
    )
    aligned = retained.join(
        identities.select(Column.ROW, Column.FEATURE_ID),
        on=Column.ROW,
        how=LibraryOption.JOIN_LEFT,
    )
    if aligned[Column.FEATURE_ID].null_count():
        raise CtkError(FailureReason.SCHEMA_MISMATCH, ErrorMessage.INVALID_TEMPORAL_FEATURES)
    return (
        aligned.drop(Column.CLIENT)
        .rename(
            {
                Column.ROW: Column.REPRESENTATION_ROW,
                Column.TEMPORAL_CLIENT: Column.CLIENT,
                Column.TEMPORAL_ROLE: Column.ROLE,
            }
        )
        .sort(Column.REPRESENTATION_ROW)
        .with_row_index(Column.ROW)
    )


@logs.step
def temporal_family_audit(
    assignments: AssignmentsTable, identities: IdentitiesTable, clients: Table, config: Config
) -> Table:
    if Column.TEMPORAL_CLIENT not in clients.columns:
        return pl.DataFrame()
    chosen = clients.filter(pl.col(Column.TEMPORAL_SELECTED))
    if chosen.height == 0:
        return pl.DataFrame()
    selected = classify_labels(temporal_study_table(assignments, identities, clients), config.data)
    eligible = selected.filter(pl.col(Column.REASON) == EligibilityReason.ELIGIBLE)
    fit = eligible.filter(pl.col(Column.ROLE) == SplitRole.FIT)
    support = fit.group_by(Column.FAMILY, Column.CLIENT).agg(pl.len().alias(Column.TARGET_FIT_ROWS))
    totals = support.group_by(Column.FAMILY).agg(
        pl.col(Column.TARGET_FIT_ROWS).sum().alias(Column.TOTAL_FIT_ROWS)
    )
    rule = config.data.eligibility[EligibilityProfile.PRIMARY]
    candidates = (
        support.join(totals, on=Column.FAMILY)
        .with_columns(
            (pl.col(Column.TOTAL_FIT_ROWS) - pl.col(Column.TARGET_FIT_ROWS)).alias(
                Column.PEER_FIT_ROWS
            )
        )
        .filter(
            (
                pl.col(Column.TOTAL_FIT_ROWS)
                >= config.data.family_selection.candidate_min_total_support
            )
            & (pl.col(Column.TARGET_FIT_ROWS) >= rule.target_min_fit)
            & (pl.col(Column.PEER_FIT_ROWS) >= rule.peer_min_fit)
        )
        .sort(
            [Column.TOTAL_FIT_ROWS, Column.FAMILY, Column.CLIENT],
            descending=[True, False, False],
        )
        .unique(subset=[Column.FAMILY], keep=LibraryOption.UNIQUE_FIRST, maintain_order=True)
        .head(config.data.family_selection.set_size)
    )
    hidden = (
        (pl.col(Column.LABEL) == 1)
        & pl.col(Column.FAMILY).is_in(candidates[Column.FAMILY].implode())
    ).fill_null(False)
    remaining = (
        selected.filter(pl.col(Column.ROLE) == SplitRole.FIT)
        .group_by(Column.CLIENT)
        .agg(
            (~hidden).sum().alias(Column.FIT_ROWS),
            ((~hidden) & (pl.col(Column.LABEL) == 0)).sum().alias(Column.FIT_BENIGN),
            ((~hidden) & (pl.col(Column.LABEL) == 1)).sum().alias(Column.FIT_MALWARE),
        )
    )
    minimum_class = config.experiments.training.min_rows_per_class
    invalid_budget = remaining.filter(
        (pl.col(Column.FIT_ROWS) < config.experiments.budgets[BudgetLevel.PRIMARY])
        | (pl.col(Column.FIT_BENIGN) < minimum_class)
        | (pl.col(Column.FIT_MALWARE) < minimum_class)
    )
    budget_valid = remaining.height == chosen.height and invalid_budget.height == 0
    test = eligible.filter(pl.col(Column.ROLE) == SplitRole.TEST)
    federation = test.group_by(Column.FAMILY).agg(pl.len().alias(Column.FEDERATION_TEST_ROWS))
    own = test.group_by(Column.FAMILY, Column.CLIENT).agg(pl.len().alias(Column.TARGET_TEST_ROWS))
    return (
        candidates.join(federation, on=Column.FAMILY, how=LibraryOption.JOIN_LEFT)
        .join(own, on=[Column.FAMILY, Column.CLIENT], how=LibraryOption.JOIN_LEFT)
        .with_columns(
            pl.col(Column.FEDERATION_TEST_ROWS).fill_null(0),
            pl.col(Column.TARGET_TEST_ROWS).fill_null(0),
        )
        .with_columns(
            pl.lit(budget_valid).alias(Column.TEMPORAL_BUDGET_VALID),
            pl.lit(candidates.height).alias(Column.TEMPORAL_SELECTED_FAMILIES),
            pl.lit(config.data.family_selection.set_size).alias(Column.TEMPORAL_REQUESTED_FAMILIES),
            (pl.col(Column.FEDERATION_TEST_ROWS) >= rule.federation_min_test).alias(
                Column.TEMPORAL_EVALUABLE
            ),
            (pl.col(Column.TARGET_TEST_ROWS) >= rule.own_domain_min_test).alias(
                Column.TEMPORAL_OWN_EVALUABLE
            ),
        )
    )


@logs.step
def temporal_protocol_checks() -> tuple[ValidationCheck, ...]:
    return (
        ValidationCheck.TEMPORAL_CLIENT_SUPPORT,
        ValidationCheck.TEMPORAL_FAMILY_COUNT,
        ValidationCheck.TEMPORAL_BUDGET,
        ValidationCheck.TEMPORAL_TEST_COVERAGE,
        ValidationCheck.TEMPORAL_OWN_TEST_COVERAGE,
        ValidationCheck.TEMPORAL_CHRONOLOGY,
        ValidationCheck.TEMPORAL_IDENTITY_ISOLATION,
        ValidationCheck.TEMPORAL_ROW_ALIGNMENT,
        ValidationCheck.TEMPORAL_FIXED_FEATURES,
    )


@logs.step
def temporal_invariants(study: Table, clients: Table) -> ValidationRecords:
    required = {
        Column.ROW,
        Column.REPRESENTATION_ROW,
        Column.COMPONENT,
        Column.YEAR_MONTH,
        Column.ROLE,
    }
    client_fields = {
        Column.TEMPORAL_SELECTED,
        Column.TEMPORAL_FIT_END,
        Column.TEMPORAL_CALIBRATION_END,
    }
    chronology = isolation = alignment = False
    if study.height and required <= set(study.columns) and client_fields <= set(clients.columns):
        chosen = clients.filter(pl.col(Column.TEMPORAL_SELECTED))
        if (
            chosen.height
            and chosen[Column.TEMPORAL_FIT_END].n_unique() == 1
            and chosen[Column.TEMPORAL_CALIBRATION_END].n_unique() == 1
        ):
            cutoffs = TemporalCutoffs(
                fit_end=chosen[Column.TEMPORAL_FIT_END][0],
                calibration_end=chosen[Column.TEMPORAL_CALIBRATION_END][0],
            )
            month = pl.col(Column.YEAR_MONTH)
            valid_month = month.str.to_date(LibraryOption.MONTH_FORMAT, strict=False).is_not_null()
            expected = (
                pl.when(month < cutoffs.fit_end)
                .then(pl.lit(SplitRole.FIT))
                .when(month < cutoffs.calibration_end)
                .then(pl.lit(SplitRole.CALIBRATION))
                .otherwise(pl.lit(SplitRole.TEST))
            )
            chronology = study.select(
                (
                    valid_month
                    & month.str.contains(Pattern.YEAR_MONTH)
                    & (pl.col(Column.ROLE) == expected)
                )
                .fill_null(False)
                .all()
            ).item()
        isolation = (
            study[Column.COMPONENT].null_count() == 0
            and study.group_by(Column.COMPONENT)
            .agg(pl.col(Column.ROLE).n_unique().alias(Column.TEMPORAL_GROUP_ROLES))
            .filter(pl.col(Column.TEMPORAL_GROUP_ROLES) != 1)
            .is_empty()
        )
        alignment = (
            study[Column.REPRESENTATION_ROW].null_count() == 0
            and study[Column.REPRESENTATION_ROW].dtype.is_integer()
            and study.filter(pl.col(Column.REPRESENTATION_ROW) < 0).is_empty()
            and study[Column.REPRESENTATION_ROW].n_unique() == study.height
            and study[Column.ROW].to_list() == list(range(study.height))
        )
    return (
        ValidationRecord(
            check=ValidationCheck.TEMPORAL_CHRONOLOGY,
            passed=chronology,
            detail=DetailMessage.TEMPORAL_CHRONOLOGY.format(valid=chronology),
        ),
        ValidationRecord(
            check=ValidationCheck.TEMPORAL_IDENTITY_ISOLATION,
            passed=isolation,
            detail=DetailMessage.TEMPORAL_IDENTITY_ISOLATION.format(valid=isolation),
        ),
        ValidationRecord(
            check=ValidationCheck.TEMPORAL_ROW_ALIGNMENT,
            passed=alignment,
            detail=DetailMessage.TEMPORAL_ROW_ALIGNMENT.format(valid=alignment),
        ),
    )


@logs.step
def temporal_readiness(clients: Table, families: Table, config: Config) -> ValidationRecords:
    selected = (
        clients.filter(pl.col(Column.TEMPORAL_SELECTED)).height
        if Column.TEMPORAL_SELECTED in clients.columns
        else 0
    )
    budget = families.height > 0 and families[Column.TEMPORAL_BUDGET_VALID].all()
    covered = families.filter(pl.col(Column.TEMPORAL_EVALUABLE)).height if families.height else 0
    own_covered = (
        families.filter(
            pl.col(Column.TEMPORAL_EVALUABLE) & pl.col(Column.TEMPORAL_OWN_EVALUABLE)
        ).height
        if families.height
        else 0
    )
    required = config.data.family_selection.set_size
    validations = (
        ValidationRecord(
            check=ValidationCheck.TEMPORAL_CLIENT_SUPPORT,
            passed=selected >= 2,
            detail=DetailMessage.TEMPORAL_CLIENTS.format(actual=selected, required=2),
        ),
        ValidationRecord(
            check=ValidationCheck.TEMPORAL_FAMILY_COUNT,
            passed=families.height == required,
            detail=DetailMessage.TEMPORAL_FAMILIES.format(
                actual=families.height, required=required
            ),
        ),
        ValidationRecord(
            check=ValidationCheck.TEMPORAL_BUDGET,
            passed=budget,
            detail=DetailMessage.TEMPORAL_BUDGET.format(valid=budget),
        ),
        ValidationRecord(
            check=ValidationCheck.TEMPORAL_TEST_COVERAGE,
            passed=covered > 0,
            detail=DetailMessage.TEMPORAL_COVERAGE.format(actual=covered),
        ),
        ValidationRecord(
            check=ValidationCheck.TEMPORAL_OWN_TEST_COVERAGE,
            passed=own_covered > 0,
            detail=DetailMessage.TEMPORAL_OWN_COVERAGE.format(actual=own_covered),
        ),
    )
    if config.project.temporal_representation is Representation.LAMDA_STATIC:
        return (
            *validations,
            ValidationRecord(
                check=ValidationCheck.TEMPORAL_FEATURE_PROVENANCE,
                passed=False,
                detail=DetailMessage.TEMPORAL_STATIC_PROVENANCE,
            ),
        )
    return validations


def _temporal_candidate_specs(support: Table, config: Config) -> list[TemporalCandidateSpec]:
    if Column.TEMPORAL_CLIENT not in support.columns:
        return []
    result: list[TemporalCandidateSpec] = []
    cutoffs = (config.project.temporal_cutoffs, *config.project.temporal_alternatives)
    for layout in (TemporalLayout.ORIGINAL, TemporalLayout.MARKET, TemporalLayout.SUBSET):
        source = TemporalLayout.MARKET if layout is TemporalLayout.SUBSET else layout
        for cutoff in cutoffs:
            available = tuple(
                sorted(
                    support.filter(
                        (pl.col(Column.TEMPORAL_LAYOUT) == source)
                        & (pl.col(Column.TEMPORAL_FIT_END) == cutoff.fit_end)
                        & (pl.col(Column.TEMPORAL_CALIBRATION_END) == cutoff.calibration_end)
                        & pl.col(Column.TEMPORAL_SUPPORTED)
                    )[Column.TEMPORAL_CLIENT]
                    .cast(pl.String)
                    .to_list()
                )
            )
            groups = (available,)
            if layout is TemporalLayout.SUBSET and len(available) >= 2:
                groups = tuple(combinations(available, 2))
            for clients in groups:
                result.append(
                    TemporalCandidateSpec(
                        layout=layout,
                        fit_end=cutoff.fit_end,
                        calibration_end=cutoff.calibration_end,
                        clients=clients,
                    )
                )
    return result


def _temporal_candidate_table(support: Table, candidate: TemporalCandidateSpec) -> Table:
    source = (
        TemporalLayout.MARKET if candidate.layout is TemporalLayout.SUBSET else candidate.layout
    )
    chosen = (
        (pl.col(Column.TEMPORAL_LAYOUT) == source)
        & (pl.col(Column.TEMPORAL_FIT_END) == candidate.fit_end)
        & (pl.col(Column.TEMPORAL_CALIBRATION_END) == candidate.calibration_end)
        & pl.col(Column.TEMPORAL_SUPPORTED)
        & pl.col(Column.TEMPORAL_CLIENT).is_in(candidate.clients)
    )
    return support.with_columns(
        chosen.alias(Column.TEMPORAL_SELECTED),
        pl.lit(candidate.layout).alias(Column.TEMPORAL_SELECTED_LAYOUT),
    )


def _temporal_candidate(
    assignments: AssignmentsTable,
    identities: IdentitiesTable,
    config: Config,
    support: Table,
    candidate: TemporalCandidateSpec,
) -> TemporalCandidate:
    minimum = {
        TemporalLayout.ORIGINAL: len(ClientId),
        TemporalLayout.MARKET: len(Market),
        TemporalLayout.SUBSET: 2,
    }[candidate.layout]
    selected = _temporal_candidate_table(support, candidate)
    evaluated = len(candidate.clients) >= minimum
    families = (
        temporal_family_audit(assignments, identities, selected, config)
        if evaluated
        else pl.DataFrame()
    )
    validations = temporal_readiness(selected, families, config)
    jointly_evaluable = (
        families.filter(
            pl.col(Column.TEMPORAL_EVALUABLE) & pl.col(Column.TEMPORAL_OWN_EVALUABLE)
        ).height
        if families.height
        else 0
    )
    return TemporalCandidate(
        specification=candidate,
        evaluated=evaluated,
        selected=False,
        fit_eligible_families=families.height,
        jointly_evaluable_cells=jointly_evaluable,
        validations=validations,
    )


@logs.step
def temporal_protocol_search(
    assignments: AssignmentsTable,
    identities: IdentitiesTable,
    support: Table,
    config: Config,
    fixed_permissions: FixedPermissionsAudit = False,
) -> TemporalSearch:
    candidates = [
        _temporal_candidate(assignments, identities, config, support, candidate)
        for candidate in _temporal_candidate_specs(support, config)
    ]
    feasible = next(
        (
            index
            for index, item in enumerate(candidates)
            if item.evaluated
            and all(
                validation.passed
                or (
                    fixed_permissions
                    and config.project.temporal_representation is Representation.LAMDA_STATIC
                    and validation.check is ValidationCheck.TEMPORAL_FEATURE_PROVENANCE
                )
                for validation in item.validations
            )
        ),
        None,
    )
    fallback = next((index for index, item in enumerate(candidates) if item.evaluated), None)
    if feasible is not None:
        candidates[feasible] = candidates[feasible].model_copy(update={Column.SELECTED: True})
    chosen = feasible if feasible is not None else fallback
    clients = (
        _temporal_candidate_table(support, candidates[chosen].specification)
        if chosen is not None
        else support
    )
    return TemporalSearch(clients=clients, candidates=tuple(candidates))


def client_fit_rows(labelled: LabelledTable, roles: RoleSeries) -> ClientFitRowsTable:
    return (
        labelled.with_columns(roles.alias(Column.ROLE))
        .filter(pl.col(Column.ROLE) == SplitRole.FIT)
        .group_by(Column.CLIENT)
        .agg(pl.len().alias(Column.FIT_ROWS))
    )


def evaluate_partition(
    labelled: LabelledTable,
    roles: RoleSeries,
    families: tuple[FamilyName, ...],
    config: DataConfig,
    key: PartitionKey,
) -> PairTables:
    counts = role_counts(labelled, roles, families)
    fit_rows = client_fit_rows(labelled, roles)
    controlled = controlled_pairs(counts, fit_rows, config.eligibility[key.profile])
    natural = natural_pairs(
        counts,
        fit_rows,
        config.natural_scarcity.max_target_share,
        config.natural_scarcity.peer_min_fit,
        config.natural_scarcity.own_domain_min_test,
    )
    return PairTables(controlled=controlled, natural=natural)


@logs.step
def validate_partition(
    identities: IdentitiesTable, roles: RoleSeries, grouping: Grouping
) -> tuple[ValidationRecord, ...]:
    frame = identities.with_columns(roles.alias(Column.ROLE))

    def count_role_crossings(column: Column) -> RowCount:
        return (
            frame.group_by(column)
            .agg(pl.col(Column.ROLE).n_unique().alias(Column.ROWS))
            .filter(pl.col(Column.ROWS) > 1)
            .height
        )

    sha_cross = frame.group_by(Column.SHA256).agg(pl.col(Column.ROLE).n_unique().alias(Column.ROWS))
    sha_crossing = sha_cross.filter(pl.col(Column.ROWS) > 1).height
    component_column = Column.COMPONENT if grouping is Grouping.COMPONENT else Column.PACKAGE_ID
    feature_expected = grouping is Grouping.COMPONENT
    feature_crossing = count_role_crossings(Column.FEATURE_ID)
    return (
        ValidationRecord(
            check=ValidationCheck.PARTITION_SHA_DISJOINT,
            passed=sha_crossing == 0,
            detail=DetailMessage.CROSSING.format(crossing=sha_crossing),
        ),
        ValidationRecord(
            check=ValidationCheck.PARTITION_COMPONENT_DISJOINT,
            passed=count_role_crossings(component_column) == 0,
            detail=DetailMessage.GROUP_CROSSING.format(
                grouping=grouping, crossing=count_role_crossings(component_column)
            ),
        ),
        ValidationRecord(
            check=ValidationCheck.PARTITION_FEATURE_DISJOINT,
            passed=feature_crossing == 0 or not feature_expected,
            detail=DetailMessage.FEATURE_CROSSING.format(
                crossing=feature_crossing, enforced=feature_expected
            ),
        ),
    )


def build_partition(
    labelled: LabelledTable,
    identities: IdentitiesTable,
    group_ids: GroupIds,
    families: tuple[FamilyName, ...],
    key: PartitionKey,
    config: DataConfig,
) -> PartitionResult:
    best_score: RowCount = 0
    best_attempt: Rank = 0
    best_roles: RoleSeries | None = None
    attempts = (
        1 if key.selection is PartitionSelection.FIRST_CANDIDATE else config.partition.attempts
    )
    for attempt in range(attempts):
        roles = assign_roles(group_ids, key, attempt, config)
        tables = evaluate_partition(labelled, roles, families, config, key)
        score = (
            tables.controlled.filter(pl.col(Column.ELIGIBLE)).height
            + tables.natural.filter(pl.col(Column.ELIGIBLE)).height
        )
        if best_roles is None or score > best_score:
            best_score, best_attempt, best_roles = score, attempt, roles
    if best_roles is None:
        raise CtkError(FailureReason.NO_ELIGIBLE_TARGETS, ErrorMessage.PARTITION_ATTEMPTS)
    tables = evaluate_partition(labelled, best_roles, families, config, key)
    return PartitionResult(
        roles=best_roles,
        attempt=best_attempt,
        controlled=tables.controlled,
        natural=tables.natural,
        validations=validate_partition(identities, best_roles, key.grouping),
    )


def study_table(
    assignments: AssignmentsTable,
    identities: IdentitiesTable,
    roles: RoleFrame,
    key: PartitionKey,
    config: DataConfig,
    labels: FamilyLabelSource,
    permutation_offset: RandomSeed,
) -> StudyTable:
    labelled = classify_labels(assignments, config)
    if labels is FamilyLabelSource.PERMUTED:
        labelled = permute_family_labels(labelled, key.seed, permutation_offset)
    group = Column.COMPONENT if key.grouping is Grouping.COMPONENT else Column.PACKAGE_ID
    return (
        labelled.join(roles, on=Column.ROW)
        .join(identities.select(Column.ROW, group, Column.FEATURE_ID), on=Column.ROW)
        .rename({group: Column.COMPONENT})
        .sort(Column.ROW)
    )


@logs.step
def load_lamda_study(
    paths: Paths,
    key: PartitionKey,
    config: DataConfig,
    labels: FamilyLabelSource,
    permutation_offset: RandomSeed,
) -> StudyData:
    table = study_table(
        pl.read_parquet(paths.stage_file(Stage.CLIENTS, Artifact.ASSIGNMENTS)),
        pl.read_parquet(paths.stage_file(Stage.IDENTITY, Artifact.COMPONENTS)),
        pl.read_parquet(paths.partition_file(key, Artifact.ASSIGNMENTS)),
        key,
        config,
        labels,
        permutation_offset,
    )
    return StudyData(table=table, features=load_binary_matrix(paths.cache_file(Artifact.FEATURES)))
