import polars as pl

from ctk_android import logs
from ctk_android.analysis.statistics import decompose, inference_sensitivity_table, paired_effect
from ctk_android.config import Config
from ctk_android.enums import (
    Column,
    ErrorMessage,
    Estimand,
    EvaluationPopulation,
    ExposureCondition,
    Learner,
    LibraryOption,
    Metric,
    Tolerance,
)
from ctk_android.types import (
    ClientCountsTable,
    DecompositionTable,
    DiagnosticRows,
    EffectsTable,
    FamilyCountsTable,
    SummaryTable,
    SupportCount,
    Table,
)


def evidence_metrics() -> list[Metric]:
    return [
        Metric.FEDERATION_UNSEEN_RECALL,
        Metric.OWN_DOMAIN_UNSEEN_RECALL,
        Metric.FAMILY_MACRO_UNSEEN_RECALL,
        Metric.MICRO_UNSEEN_RECALL,
        Metric.WORST_CLIENT_UNSEEN_RECALL,
        Metric.KNOWN_FAMILY_RECALL,
        Metric.OVERALL_MALWARE_RECALL,
        Metric.MICRO_OVERALL_RECALL,
        Metric.WORST_CLIENT_OVERALL_RECALL,
        Metric.REALISED_FPR,
        Metric.WORST_CLIENT_FPR,
        Metric.AUROC,
        Metric.AUPRC,
    ]


def gain_estimands() -> list[Estimand]:
    return [Estimand.TOTAL_GAIN, Estimand.POOLING_GAIN, Estimand.CTK_GAIN]


def run_keys() -> list[Column]:
    return [Column.MODE, Column.EXPERIMENT, Column.SALT]


def verify_recomputation(recomputed: SummaryTable, stored: SummaryTable) -> None:
    keys = [Column.LEARNER, Column.CONDITION, Column.DOSE, Column.PARAMETER, Column.TUNING_VALUE]
    joined = stored.join(
        recomputed,
        on=[*keys, Column.ALPHA, Column.METRIC],
        how=LibraryOption.JOIN_LEFT,
        suffix=Column.REFERENCE,
        nulls_equal=True,
    )
    replay = pl.col(f"{Column.VALUE}{Column.REFERENCE}")
    value = pl.col(Column.VALUE)
    agrees = (value.is_nan() & replay.is_nan()) | (
        (value - replay).abs() < Tolerance.SUMMARY_REPLAY
    )
    if not joined.select(agrees.fill_null(value.is_null() & replay.is_null()).all()).item():
        raise ValueError(ErrorMessage.SUMMARY_REPLAY_MISMATCH)


def _primary(summary: SummaryTable) -> SummaryTable:
    return summary.filter(
        pl.col(Column.DOSE).is_null()
        & pl.col(Column.PARAMETER).is_null()
        & pl.col(Column.METRIC).is_in(evidence_metrics())
        & pl.col(Column.VALUE).is_finite()
    )


def _effects(values: Table, keys: list[Column], config: Config) -> EffectsTable:
    rows: DiagnosticRows = []
    for group in values.sort(Column.SEED).partition_by(keys, maintain_order=True):
        head = group.row(0, named=True)
        effect = paired_effect(group[Column.VALUE].to_numpy(), config.statistics)
        rows.append(
            {
                **{key: head[key] for key in keys},
                Column.MEAN_DIFFERENCE: effect.mean,
                Column.CI_LOW: effect.interval.low if effect.interval else None,
                Column.CI_HIGH: effect.interval.high if effect.interval else None,
                Column.POSITIVE_SEEDS: effect.positive_seeds,
                Column.SEED_COUNT: effect.seeds,
                Column.P_VALUE: effect.p_value,
            }
        )
    return pl.DataFrame(rows, infer_schema_length=None).sort(keys) if rows else pl.DataFrame()


def levels(summary: SummaryTable, config: Config) -> EffectsTable:
    keys = [*run_keys(), Column.ALPHA, Column.METRIC, Column.LEARNER, Column.CONDITION]
    return _effects(_primary(summary), keys, config)


@logs.step
def decompositions(summary: SummaryTable) -> DecompositionTable:
    parts: list[DecompositionTable] = []
    for group in _primary(summary).partition_by(
        [Column.MODE, Column.EXPERIMENT], maintain_order=True
    ):
        peer = set(
            group.filter(pl.col(Column.CONDITION) == ExposureCondition.PEER_PRESENT)[Column.LEARNER]
        )
        absent = set(
            group.filter(pl.col(Column.CONDITION) == ExposureCondition.FAMILY_ABSENT_EVERYWHERE)[
                Column.LEARNER
            ]
        )
        learners = tuple(
            learner for learner in Learner if learner in peer & absent and learner != Learner.LOCAL
        )
        if not learners or Learner.LOCAL not in peer:
            continue
        parts.append(
            decompose(group, evidence_metrics(), learners).with_columns(
                pl.lit(group[Column.MODE][0]).alias(Column.MODE)
            )
        )
    if not parts:
        return pl.DataFrame()
    return pl.concat(parts).filter(pl.col(Column.ESTIMAND).is_in(gain_estimands()))


def effects(decomposition: DecompositionTable, config: Config) -> EffectsTable:
    keys = [*run_keys(), Column.ALPHA, Column.METRIC, Column.LEARNER, Column.ESTIMAND]
    if decomposition.is_empty():
        return pl.DataFrame()
    return _effects(decomposition.filter(pl.col(Column.VALUE).is_finite()), keys, config)


@logs.step
def inference(decomposition: DecompositionTable, config: Config) -> Table:
    if decomposition.is_empty():
        return pl.DataFrame()
    return pl.concat(
        [
            inference_sensitivity_table(
                decomposition.filter(pl.col(Column.MODE) == mode), config
            ).with_columns(pl.lit(mode).alias(Column.MODE))
            for mode in decomposition[Column.MODE].unique(maintain_order=True).to_list()
        ],
        how=LibraryOption.CONCAT_DIAGONAL_RELAXED,
    )


@logs.step
def learner_contrasts(summary: SummaryTable, config: Config) -> EffectsTable:
    present = _primary(summary).filter(pl.col(Column.CONDITION) == ExposureCondition.PEER_PRESENT)
    match = [Column.MODE, Column.EXPERIMENT, Column.SEED, Column.SALT, Column.ALPHA, Column.METRIC]
    parts: list[Table] = []
    for reference in (Learner.LOCAL, Learner.FEDAVG, Learner.BLEND):
        base = present.filter(pl.col(Column.LEARNER) == reference).select(
            *match, pl.col(Column.VALUE).alias(Column.REFERENCE)
        )
        parts.append(
            present.filter(pl.col(Column.LEARNER) != reference)
            .join(base, on=match)
            .select(
                *match,
                Column.LEARNER,
                pl.lit(reference).alias(Column.BASELINE),
                (pl.col(Column.VALUE) - pl.col(Column.REFERENCE)).alias(Column.VALUE),
            )
        )
    keys = [*run_keys(), Column.ALPHA, Column.METRIC, Column.LEARNER, Column.BASELINE]
    return _effects(pl.concat(parts), keys, config)


@logs.step
def experiment_contrasts(
    decomposition: DecompositionTable, reference: Table, config: Config
) -> EffectsTable:
    match = [Column.SEED, Column.SALT, Column.ALPHA, Column.METRIC, Column.LEARNER, Column.ESTIMAND]
    if decomposition.is_empty():
        return pl.DataFrame()
    parts: list[Table] = []
    for pair in reference.iter_rows(named=True):
        base = decomposition.filter(
            (pl.col(Column.MODE) == pair[Column.MODE])
            & (pl.col(Column.EXPERIMENT) == pair[Column.BASELINE])
        ).select(*match, pl.col(Column.VALUE).alias(Column.REFERENCE))
        other = decomposition.filter(pl.col(Column.EXPERIMENT) == pair[Column.EXPERIMENT])
        parts.append(
            other.join(base, on=match).select(
                *match,
                Column.MODE,
                Column.EXPERIMENT,
                pl.lit(pair[Column.BASELINE]).alias(Column.BASELINE),
                (pl.col(Column.VALUE) - pl.col(Column.REFERENCE)).alias(Column.VALUE),
            )
        )
    values = pl.concat(parts).filter(pl.col(Column.VALUE).is_finite()) if parts else None
    if values is None or values.is_empty():
        return pl.DataFrame()
    keys = [
        Column.EXPERIMENT,
        Column.BASELINE,
        Column.SALT,
        Column.ALPHA,
        Column.METRIC,
        Column.LEARNER,
        Column.ESTIMAND,
    ]
    return _effects(values, keys, config)


@logs.step
def denominators(clients: ClientCountsTable, families: FamilyCountsTable) -> Table:
    keys = [*run_keys(), Column.ALPHA, Column.LEARNER, Column.CONDITION, Column.POPULATION]
    primary = pl.col(Column.DOSE).is_null() & pl.col(Column.PARAMETER).is_null()
    counts = (
        clients.filter(primary)
        .group_by(keys)
        .agg(
            pl.col(Column.HITS).sum(),
            pl.col(Column.TRIALS).sum(),
            (pl.col(Column.TRIALS) > 0).sum().alias(Column.OBSERVATIONS),
            pl.col(Column.CLIENT)
            .filter(pl.col(Column.TRIALS) > 0)
            .n_unique()
            .alias(Column.CLIENTS),
            pl.col(Column.SEED).n_unique().alias(Column.SEED_COUNT),
        )
    )
    coverage = (
        families.filter(primary & (pl.col(Column.TRIALS) > 0))
        .group_by(keys)
        .agg(
            pl.col(Column.FAMILY).n_unique().alias(Column.FAMILIES),
            pl.len().alias(Column.ELIGIBLE_PAIRS),
        )
    )
    return counts.join(coverage, on=keys, how=LibraryOption.JOIN_LEFT).sort(keys)


@logs.step
def family_removal(families: FamilyCountsTable, config: Config) -> EffectsTable:
    rows = families.filter(
        pl.col(Column.DOSE).is_null()
        & pl.col(Column.PARAMETER).is_null()
        & (pl.col(Column.ALPHA) == config.experiments.operating.primary_alpha)
        & (pl.col(Column.LEARNER) != Learner.LOCAL)
        & pl.col(Column.CONDITION).is_in(
            [ExposureCondition.PEER_PRESENT, ExposureCondition.FAMILY_ABSENT_EVERYWHERE]
        )
        & (pl.col(Column.TRIALS) > 0)
    )
    scope = [*run_keys(), Column.LEARNER, Column.POPULATION]
    parts: list[Table] = []
    for removed in (None, *sorted(rows[Column.FAMILY].unique().to_list())):
        kept = rows if removed is None else rows.filter(pl.col(Column.FAMILY) != removed)
        recall = (
            kept.group_by(*scope, Column.SEED, Column.CONDITION)
            .agg((pl.col(Column.HITS).sum() / pl.col(Column.TRIALS).sum()).alias(Column.RECALL))
            .pivot(on=Column.CONDITION, index=[*scope, Column.SEED], values=Column.RECALL)
        )
        parts.append(
            recall.select(
                *scope,
                Column.SEED,
                pl.lit(removed, dtype=pl.String).alias(Column.REMOVED_FAMILY),
                (
                    pl.col(ExposureCondition.PEER_PRESENT)
                    - pl.col(ExposureCondition.FAMILY_ABSENT_EVERYWHERE)
                ).alias(Column.VALUE),
            ).filter(pl.col(Column.VALUE).is_not_null())
        )
    return _effects(pl.concat(parts), [*scope, Column.REMOVED_FAMILY], config)


def _focal_values(
    families: FamilyCountsTable, targets: Table, own_domain_min: SupportCount
) -> Table:
    cell = [*run_keys(), Column.SEED, Column.CLIENT, Column.FAMILY]
    scope = [*run_keys(), Column.SEED, Column.LEARNER, Column.ALPHA, Column.POPULATION]
    counted = [*scope, Column.CONDITION, Column.CLIENT, Column.FAMILY, Column.HITS, Column.TRIALS]
    rows = families.filter(pl.col(Column.DOSE).is_null())
    focal = rows.filter(pl.col(Column.CONDITION) == ExposureCondition.FOCAL_FAMILY_ABSENT).join(
        targets, on=[*cell, Column.TUNING_VALUE]
    )
    joint = (
        rows.filter(
            pl.col(Column.PARAMETER).is_null()
            & pl.col(Column.CONDITION).is_in(
                [ExposureCondition.PEER_PRESENT, ExposureCondition.FAMILY_ABSENT_EVERYWHERE]
            )
        )
        .join(targets.drop(Column.TUNING_VALUE), on=cell)
        .join(focal, on=[*run_keys(), Column.SEED, Column.LEARNER], how=LibraryOption.JOIN_SEMI)
    )
    cells = pl.concat([focal.select(counted), joint.select(counted)])
    pooled = pl.concat([cells, cells.with_columns(pl.lit(None, pl.String).alias(Column.FAMILY))])
    minimum = (
        pl.when(pl.col(Column.POPULATION) == EvaluationPopulation.OWN_DOMAIN)
        .then(max(own_domain_min, 1))
        .otherwise(1)
    )
    return (
        pooled.group_by(*scope, Column.CONDITION, Column.CLIENT, Column.FAMILY)
        .agg(pl.col(Column.HITS).sum(), pl.col(Column.TRIALS).sum())
        .filter(pl.col(Column.TRIALS) >= minimum)
        .sort(*scope, Column.CONDITION, Column.FAMILY, Column.CLIENT)
        .group_by(*scope, Column.CONDITION, Column.FAMILY, maintain_order=True)
        .agg((pl.col(Column.HITS) / pl.col(Column.TRIALS)).mean().alias(Column.VALUE))
    )


def focal_levels(
    families: FamilyCountsTable, targets: Table, own_domain_min: SupportCount, config: Config
) -> EffectsTable:
    keys = [*run_keys(), Column.ALPHA, Column.LEARNER, Column.POPULATION, Column.FAMILY]
    values = _focal_values(families, targets, own_domain_min)
    return _effects(values, [*keys, Column.CONDITION], config)


@logs.step
def focal_effects(
    families: FamilyCountsTable, targets: Table, own_domain_min: SupportCount, config: Config
) -> EffectsTable:
    keys = [*run_keys(), Column.ALPHA, Column.LEARNER, Column.POPULATION, Column.FAMILY]
    wide = _focal_values(families, targets, own_domain_min).pivot(
        on=Column.CONDITION, index=[*keys, Column.SEED], values=Column.VALUE
    )
    peer = pl.col(ExposureCondition.PEER_PRESENT)
    focal = pl.col(ExposureCondition.FOCAL_FAMILY_ABSENT)
    joint = pl.col(ExposureCondition.FAMILY_ABSENT_EVERYWHERE)
    contrasts = (
        (Estimand.FOCAL_CTK_GAIN, peer - focal),
        (Estimand.CTK_GAIN, peer - joint),
        (Estimand.OTHER_REMOVAL_GAIN, focal - joint),
    )
    values = pl.concat(
        [
            wide.select(
                *keys,
                Column.SEED,
                pl.lit(estimand).alias(Column.ESTIMAND),
                difference.alias(Column.VALUE),
            )
            for estimand, difference in contrasts
        ]
    ).filter(pl.col(Column.VALUE).is_not_null())
    return _effects(values, [*keys, Column.ESTIMAND], config)
