import warnings

import numpy as np
import polars as pl
from scipy import stats

from ctk_android import logs
from ctk_android.config import Config, StatisticsConfig
from ctk_android.data.cache import is_one_of, records_to_frame
from ctk_android.enums import (
    Column,
    ContrastFamily,
    DoseLevel,
    ErrorMessage,
    Estimand,
    EvaluationPopulation,
    EvidenceClass,
    ExperimentName,
    ExposureCondition,
    Learner,
    LibraryOption,
    Metric,
    StatisticalWarning,
    StatisticsLimit,
)
from ctk_android.types import (
    Alpha,
    Axis,
    DecompositionTable,
    DoseCurveTable,
    DoseLevelTable,
    DoseRecallTable,
    Effect,
    EffectiveDoseCount,
    EffectiveDoseTable,
    EffectRow,
    EffectsTable,
    ExposureTable,
    FamilyArmTable,
    FamilyCountsTable,
    FamilyEffectsTable,
    FamilySeedTable,
    Fraction,
    GroupIds,
    GroupTable,
    HitVector,
    IncludeShares,
    InferenceSensitivityRow,
    Interval,
    PairedEffect,
    PValue,
    PValueVector,
    RandomSeed,
    ResampleCount,
    SeedEffects,
    SummaryTable,
    TargetsTable,
    TrialVector,
)


def decomposed_learners() -> tuple[Learner, ...]:
    return (Learner.CENTRAL, Learner.FEDAVG)


def decomposed_metrics() -> list[Metric]:
    return [
        Metric.OWN_DOMAIN_UNSEEN_RECALL,
        Metric.FEDERATION_UNSEEN_RECALL,
        Metric.FAMILY_MACRO_UNSEEN_RECALL,
        Metric.WORST_CLIENT_UNSEEN_RECALL,
    ]


def _keys() -> list[Column]:
    return [Column.EXPERIMENT, Column.SEED, Column.SALT, Column.ALPHA, Column.METRIC]


def _arm(
    summary: SummaryTable,
    learner: Learner,
    condition: ExposureCondition,
    metrics: list[Metric],
) -> SummaryTable:
    return summary.filter(
        (pl.col(Column.LEARNER) == learner)
        & (pl.col(Column.CONDITION) == condition)
        & pl.col(Column.DOSE).is_null()
        & is_one_of(Column.METRIC, metrics)
    ).select(*_keys(), Column.VALUE)


def decompose(
    summary: SummaryTable,
    metrics: list[Metric] | None = None,
    learners: tuple[Learner, ...] | None = None,
) -> DecompositionTable:
    selected = decomposed_metrics() if metrics is None else metrics
    local = _arm(summary, Learner.LOCAL, ExposureCondition.PEER_PRESENT, selected).rename(
        {Column.VALUE: Column.LOCAL_RECALL}
    )
    full = _arm(summary, Learner.CENTRAL, ExposureCondition.FULL_EXPOSURE, selected).rename(
        {Column.VALUE: Column.FULL_RECALL}
    )
    parts: list[DecompositionTable] = []
    for learner in decomposed_learners() if learners is None else learners:
        peer = _arm(summary, learner, ExposureCondition.PEER_PRESENT, selected).rename(
            {Column.VALUE: Column.PEER_RECALL}
        )
        absent = _arm(
            summary, learner, ExposureCondition.FAMILY_ABSENT_EVERYWHERE, selected
        ).rename({Column.VALUE: Column.ABSENT_RECALL})
        wide = (
            peer.join(absent, on=_keys())
            .join(local, on=_keys())
            .join(full, on=_keys(), how=LibraryOption.JOIN_LEFT)
            .with_columns(pl.lit(learner).alias(Column.LEARNER))
        )
        peer_recall = pl.col(Column.PEER_RECALL)
        absent_recall = pl.col(Column.ABSENT_RECALL)
        local_recall = pl.col(Column.LOCAL_RECALL)
        headroom = pl.col(Column.FULL_RECALL) - local_recall
        estimands = {
            Estimand.TOTAL_GAIN: peer_recall - local_recall,
            Estimand.POOLING_GAIN: absent_recall - local_recall,
            Estimand.CTK_GAIN: peer_recall - absent_recall,
            Estimand.ORACLE_GAP_RECOVERY: pl.when(headroom.abs() > 0)
            .then((peer_recall - local_recall) / headroom)
            .otherwise(None),
        }
        if learner is Learner.CENTRAL:
            estimands[Estimand.LOCAL_DEFICIT] = pl.col(Column.FULL_RECALL) - local_recall
        parts.extend(
            wide.select(*_keys(), Column.LEARNER, expression.alias(Column.VALUE)).with_columns(
                pl.lit(estimand).alias(Column.ESTIMAND)
            )
            for estimand, expression in estimands.items()
        )
    return pl.concat(parts).sort(*_keys(), Column.LEARNER, Column.ESTIMAND)


@logs.step
def family_seed_effects(families: FamilyCountsTable, alpha: Alpha) -> FamilySeedTable:
    keys = [Column.EXPERIMENT, Column.SEED, Column.SALT, Column.CLIENT, Column.FAMILY]
    recalls = (
        families.filter(
            (pl.col(Column.ALPHA) == alpha)
            & (pl.col(Column.POPULATION) == EvaluationPopulation.FEDERATION_WIDE)
            & pl.col(Column.DOSE).is_null()
            & (pl.col(Column.TRIALS) > 0)
        )
        .with_columns((pl.col(Column.HITS) / pl.col(Column.TRIALS)).alias(Column.RECALL))
        .select(*keys, Column.LEARNER, Column.CONDITION, Column.RECALL, Column.TRIALS)
    )

    def arm(learner: Learner, condition: ExposureCondition, name: Column) -> FamilyArmTable:
        return recalls.filter(
            (pl.col(Column.LEARNER) == learner) & (pl.col(Column.CONDITION) == condition)
        ).select(*keys, pl.col(Column.RECALL).alias(name), Column.TRIALS)

    local = arm(Learner.LOCAL, ExposureCondition.PEER_PRESENT, Column.LOCAL_RECALL)
    parts: list[FamilySeedTable] = []
    for learner in decomposed_learners():
        wide = (
            arm(learner, ExposureCondition.PEER_PRESENT, Column.PEER_RECALL)
            .join(
                arm(learner, ExposureCondition.FAMILY_ABSENT_EVERYWHERE, Column.ABSENT_RECALL).drop(
                    Column.TRIALS
                ),
                on=keys,
            )
            .join(
                arm(learner, ExposureCondition.FULL_EXPOSURE, Column.FULL_RECALL).drop(
                    Column.TRIALS
                ),
                on=keys,
                how=LibraryOption.JOIN_LEFT,
            )
            .join(local.drop(Column.TRIALS), on=keys)
        )
        parts.append(
            wide.with_columns(
                pl.lit(learner).alias(Column.LEARNER),
                (pl.col(Column.PEER_RECALL) - pl.col(Column.ABSENT_RECALL)).alias(Column.CTK_GAIN),
            )
        )
    return pl.concat(parts)


@logs.step
def mean_family_effects(seed_effects: FamilySeedTable) -> FamilyEffectsTable:
    return (
        seed_effects.group_by(Column.EXPERIMENT, Column.FAMILY, Column.LEARNER, maintain_order=True)
        .agg(
            pl.col(Column.LOCAL_RECALL).mean(),
            pl.col(Column.ABSENT_RECALL).mean(),
            pl.col(Column.PEER_RECALL).mean(),
            pl.col(Column.FULL_RECALL).mean(),
            pl.col(Column.CTK_GAIN).mean(),
            pl.col(Column.TRIALS).mean(),
            pl.col(Column.SEED).n_unique().alias(Column.SEED_COUNT),
        )
        .sort(Column.EXPERIMENT, Column.LEARNER, Column.FAMILY)
    )


def _dose_keys() -> list[Column]:
    return [Column.EXPERIMENT, Column.SEED, Column.SALT, Column.LEARNER, Column.DOSE, Column.FAMILY]


@logs.step
def dose_recall(families: FamilyCountsTable, alpha: Alpha) -> DoseRecallTable:
    return (
        families.filter(
            (pl.col(Column.ALPHA) == alpha)
            & (pl.col(Column.POPULATION) == EvaluationPopulation.FEDERATION_WIDE)
            & (pl.col(Column.CONDITION) == ExposureCondition.PEER_PRESENT)
            & (pl.col(Column.TRIALS) > 0)
        )
        .with_columns((pl.col(Column.HITS) / pl.col(Column.TRIALS)).alias(Column.RECALL))
        .select(*_dose_keys(), Column.CLIENT, Column.RECALL)
    )


@logs.step
def effective_peer_dose(exposure: ExposureTable, targets: TargetsTable) -> EffectiveDoseTable:
    keys = [Column.EXPERIMENT, Column.SEED, Column.SALT, Column.FAMILY]
    target_clients = (
        targets.select(*keys, Column.CLIENT).unique().rename({Column.CLIENT: Column.TARGET_CLIENT})
    )
    return (
        exposure.filter(pl.col(Column.CONDITION) == ExposureCondition.PEER_PRESENT)
        .join(target_clients, on=keys)
        .filter(pl.col(Column.CLIENT) != pl.col(Column.TARGET_CLIENT))
        .group_by(*_dose_keys(), maintain_order=True)
        .agg(pl.col(Column.ROWS).sum().alias(Column.EFFECTIVE_DOSE))
    )


@logs.step
def dose_curve(recalls: DoseRecallTable, effective: EffectiveDoseTable) -> DoseCurveTable:
    joined = recalls.join(effective, on=_dose_keys(), how=LibraryOption.JOIN_LEFT, nulls_equal=True)
    zero = joined.filter(pl.col(Column.DOSE) == 0).select(
        Column.EXPERIMENT,
        Column.SEED,
        Column.SALT,
        Column.LEARNER,
        Column.FAMILY,
        pl.col(Column.RECALL).alias(Column.ABSENT_RECALL),
    )
    return joined.join(
        zero, on=[Column.EXPERIMENT, Column.SEED, Column.SALT, Column.LEARNER, Column.FAMILY]
    ).with_columns((pl.col(Column.RECALL) - pl.col(Column.ABSENT_RECALL)).alias(Column.CTK_GAIN))


def with_level_exposure(curve: DoseCurveTable) -> DoseCurveTable:
    return curve.with_columns(
        pl.col(Column.EFFECTIVE_DOSE)
        .mean()
        .over(Column.LEARNER, Column.DOSE)
        .alias(Column.LEVEL_EFFECTIVE_DOSE)
    )


@logs.step
def dose_levels(curve: DoseCurveTable, minimum_peers: EffectiveDoseCount) -> DoseLevelTable:
    return (
        with_level_exposure(curve)
        .group_by(Column.LEARNER, Column.DOSE, maintain_order=True)
        .agg(
            pl.col(Column.LEVEL_EFFECTIVE_DOSE).first().alias(Column.EFFECTIVE_DOSE),
            pl.col(Column.RECALL).mean(),
            pl.col(Column.RECALL).std().alias(Column.RECALL_STD),
            pl.col(Column.CTK_GAIN).mean(),
            (pl.col(Column.EFFECTIVE_DOSE) >= minimum_peers).sum().alias(Column.OBSERVATIONS_MET),
            pl.len().alias(Column.OBSERVATIONS),
        )
        .with_columns(
            pl.when(pl.col(Column.DOSE).is_null())
            .then(pl.lit(DoseLevel.ALL_AVAILABLE))
            .otherwise(pl.col(Column.DOSE).cast(pl.String))
            .alias(Column.DOSE_LEVEL),
            (pl.col(Column.EFFECTIVE_DOSE) >= minimum_peers).alias(Column.MEETS_DOSE_CRITERION),
        )
        .sort(Column.LEARNER, Column.EFFECTIVE_DOSE)
    )


def _finite_interval(low: Effect, high: Effect) -> Interval | None:
    return Interval(low=low, high=high) if np.isfinite(low) and np.isfinite(high) else None


def bca_interval(values: SeedEffects, config: StatisticsConfig) -> Interval | None:
    if values.size < StatisticsLimit.BCA_SEEDS or np.ptp(values) == 0:
        return None
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter(LibraryOption.WARNINGS_ALWAYS)
        with np.errstate(invalid=LibraryOption.WARNINGS_IGNORE):
            result = stats.bootstrap(
                (values,),
                np.mean,
                confidence_level=config.confidence_level,
                n_resamples=config.bootstrap_resamples,
                method=LibraryOption.BCA,
                random_state=np.random.default_rng(config.statistics_seed),
            )
    degenerate = False
    for warning in caught:
        expected = warning.category.__name__ == StatisticalWarning.DEGENERATE_BCA
        if expected:
            degenerate = True
        else:
            warnings.warn(warning.message, warning.category, stacklevel=2)
    if degenerate:
        return None
    return _finite_interval(
        result.confidence_interval.low.item(), result.confidence_interval.high.item()
    )


def exact_wilcoxon(differences: SeedEffects) -> PValue:
    if not np.any(differences):
        return 1.0
    return stats.wilcoxon(differences, method=LibraryOption.WILCOXON_EXACT).pvalue.item()


def paired_effect(differences: SeedEffects, config: StatisticsConfig) -> PairedEffect:
    spread = differences.std(ddof=1) if differences.size > 1 else 0.0
    return PairedEffect(
        mean=differences.mean().item(),
        median=np.median(differences).item(),
        positive_seeds=(differences > 0).sum().item(),
        seeds=differences.size,
        effect_size=(differences.mean() / spread).item() if spread > 0 else None,
        interval=bca_interval(differences, config),
        p_value=exact_wilcoxon(differences),
    )


def holm_adjust(p_values: PValueVector) -> PValueVector:
    order = np.argsort(p_values, kind=LibraryOption.SORT_STABLE)
    scaled = (p_values.size - np.arange(p_values.size)) * p_values[order]
    adjusted = np.minimum(np.maximum.accumulate(scaled), 1.0)
    result = np.empty_like(adjusted)
    result[order] = adjusted
    return result


def ratio_interval(
    numerator: SeedEffects,
    denominator: SeedEffects,
    minimum_denominator: Fraction,
    config: StatisticsConfig,
) -> Interval | None:
    if numerator.size < StatisticsLimit.BCA_SEEDS or abs(denominator.mean()) < minimum_denominator:
        return None

    def ratio_of_means(top: SeedEffects, bottom: SeedEffects, axis: Axis) -> SeedEffects:
        return top.mean(axis=axis) / bottom.mean(axis=axis)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter(LibraryOption.WARNINGS_ALWAYS)
        with np.errstate(invalid=LibraryOption.WARNINGS_IGNORE):
            result = stats.bootstrap(
                (numerator, denominator),
                ratio_of_means,
                paired=True,
                vectorized=True,
                confidence_level=config.confidence_level,
                n_resamples=config.bootstrap_resamples,
                method=LibraryOption.BCA,
                random_state=np.random.default_rng(config.statistics_seed),
            )
    degenerate = False
    for warning in caught:
        expected = warning.category.__name__ == StatisticalWarning.DEGENERATE_BCA
        if expected:
            degenerate = True
        else:
            warnings.warn(warning.message, warning.category, stacklevel=2)
    if degenerate:
        return None
    return _finite_interval(
        result.confidence_interval.low.item(), result.confidence_interval.high.item()
    )


@logs.step
def cluster_bootstrap_difference(
    hits_first: HitVector,
    hits_second: HitVector,
    trials: TrialVector,
    groups: GroupIds,
    resamples: ResampleCount,
    seed: RandomSeed,
    level: Fraction,
) -> Interval | None:
    group_count = groups.max(initial=-1).item() + 1
    first = np.bincount(groups, weights=hits_first, minlength=group_count)
    second = np.bincount(groups, weights=hits_second, minlength=group_count)
    total = np.bincount(groups, weights=trials, minlength=group_count)
    present = total > 0
    first, second, total = first[present], second[present], total[present]
    if total.size < 2 or total.sum() == 0:
        return None
    rng = np.random.default_rng(seed)
    differences = np.empty(resamples)
    for start in range(0, resamples, StatisticsLimit.CLUSTER_CHUNK):
        size = min(StatisticsLimit.CLUSTER_CHUNK, resamples - start)
        picked = rng.integers(0, total.size, size=(size, total.size))
        denominator = total[picked].sum(axis=1)
        differences[start : start + size] = (
            first[picked].sum(axis=1) - second[picked].sum(axis=1)
        ) / denominator
    tail = (1.0 - level) / 2.0
    low, high = np.quantile(differences, [tail, 1.0 - tail])
    return _finite_interval(low.item(), high.item())


@logs.step
def contrast_family(
    experiment: ExperimentName,
    alpha: Alpha,
    metric: Metric,
    learner: Learner,
    estimand: Estimand,
    primary_alpha: Alpha,
) -> ContrastFamily:
    in_scope = (
        experiment == ExperimentName.CONTROLLED_EXPOSURE
        and alpha == primary_alpha
        and metric == Metric.FEDERATION_UNSEEN_RECALL
        and estimand in (Estimand.TOTAL_GAIN, Estimand.POOLING_GAIN, Estimand.CTK_GAIN)
    )
    if in_scope and learner == Learner.FEDAVG:
        return ContrastFamily.PRIMARY
    if in_scope and learner == Learner.CENTRAL:
        return ContrastFamily.REFERENCE
    return ContrastFamily.EXPLORATORY


def _effect_row(group: GroupTable, config: Config) -> EffectRow:
    head = group.row(0, named=True)
    experiment, alpha = head[Column.EXPERIMENT], head[Column.ALPHA]
    metric, learner, estimand = head[Column.METRIC], head[Column.LEARNER], head[Column.ESTIMAND]
    effect = paired_effect(group[Column.VALUE].to_numpy(), config.statistics)
    return EffectRow(
        experiment=experiment,
        salt=head[Column.SALT],
        alpha=alpha,
        metric=metric,
        learner=learner,
        estimand=estimand,
        contrast_family=contrast_family(
            experiment, alpha, metric, learner, estimand, config.experiments.operating.primary_alpha
        ),
        mean_difference=effect.mean,
        median_difference=effect.median,
        positive_seeds=effect.positive_seeds,
        seed_count=effect.seeds,
        effect_size=effect.effect_size,
        ci_low=effect.interval.low if effect.interval else None,
        ci_high=effect.interval.high if effect.interval else None,
        p_value=effect.p_value,
        p_holm=None,
    )


def _require_paired_share_seeds(
    total_seeds: list[RandomSeed], part_seeds: list[RandomSeed]
) -> None:
    if (
        len(total_seeds) != len(set(total_seeds))
        or len(part_seeds) != len(set(part_seeds))
        or total_seeds != part_seeds
        or not total_seeds
    ):
        raise ValueError(ErrorMessage.UNPAIRED_SHARE_SEEDS)


def _share_rows(decomposition: DecompositionTable, config: Config) -> list[EffectRow]:
    keys = [Column.EXPERIMENT, Column.SALT, Column.ALPHA, Column.METRIC, Column.LEARNER]
    rows: list[EffectRow] = []
    for group in decomposition.sort(Column.SEED).partition_by(keys):
        head = group.row(0, named=True)

        def seeds(estimand: Estimand, frame: GroupTable = group) -> GroupTable:
            return frame.filter(pl.col(Column.ESTIMAND) == estimand).select(
                Column.SEED, Column.VALUE
            )

        total_frame = seeds(Estimand.TOTAL_GAIN)
        total = total_frame[Column.VALUE].to_numpy()
        for share, part in (
            (Estimand.CTK_SHARE, Estimand.CTK_GAIN),
            (Estimand.POOLING_SHARE, Estimand.POOLING_GAIN),
        ):
            numerator_frame = seeds(part)
            total_seeds = total_frame[Column.SEED].to_list()
            part_seeds = numerator_frame[Column.SEED].to_list()
            _require_paired_share_seeds(total_seeds, part_seeds)
            numerator = numerator_frame[Column.VALUE].to_numpy()
            if total.mean() == 0:
                continue
            interval = ratio_interval(
                numerator, total, config.statistics.share_min_total_gain, config.statistics
            )
            rows.append(
                EffectRow(
                    experiment=head[Column.EXPERIMENT],
                    salt=head[Column.SALT],
                    alpha=head[Column.ALPHA],
                    metric=head[Column.METRIC],
                    learner=head[Column.LEARNER],
                    estimand=share,
                    contrast_family=ContrastFamily.EXPLORATORY,
                    mean_difference=numerator.mean() / total.mean(),
                    median_difference=None,
                    positive_seeds=None,
                    seed_count=total.size,
                    effect_size=None,
                    ci_low=interval.low if interval else None,
                    ci_high=interval.high if interval else None,
                    p_value=None,
                    p_holm=None,
                )
            )
    return rows


@logs.step
def paired_effect_table(
    decomposition: DecompositionTable, config: Config, include_shares: IncludeShares = True
) -> EffectsTable:
    keys = [
        Column.EXPERIMENT,
        Column.SALT,
        Column.ALPHA,
        Column.METRIC,
        Column.LEARNER,
        Column.ESTIMAND,
    ]
    resolved = decomposition.filter(pl.col(Column.VALUE).is_not_null()).sort(Column.SEED)
    rows = [_effect_row(group, config) for group in resolved.partition_by(keys)]
    shares = (
        _share_rows(
            resolved.filter(
                is_one_of(
                    Column.ESTIMAND,
                    [Estimand.TOTAL_GAIN, Estimand.CTK_GAIN, Estimand.POOLING_GAIN],
                )
            ),
            config,
        )
        if include_shares
        else []
    )
    primary = [
        index for index, row in enumerate(rows) if row.contrast_family is ContrastFamily.PRIMARY
    ]
    adjusted = holm_adjust(np.array([rows[index].p_value for index in primary], dtype=np.float64))
    for index, p_holm in zip(primary, adjusted, strict=True):
        rows[index] = rows[index].model_copy(update={Column.P_HOLM: p_holm.item()})
    return records_to_frame([*rows, *shares])


def _inference_row(group: GroupTable, config: Config) -> InferenceSensitivityRow:
    head = group.row(0, named=True)
    seeds = group[Column.SEED].to_list()
    if group[Column.VALUE].null_count():
        raise ValueError(ErrorMessage.INVALID_INFERENCE_SEEDS)
    values = group[Column.VALUE].to_numpy()
    if len(seeds) != len(set(seeds)) or not np.isfinite(values).all():
        raise ValueError(ErrorMessage.INVALID_INFERENCE_SEEDS)
    positive = (values > 0).sum().item()
    negative = (values < 0).sum().item()
    nonzero = positive + negative
    mean = values.mean().item()
    interval = None
    if values.size > 1:
        spread = values.std(ddof=1).item()
        margin = stats.t.ppf((1 + config.statistics.confidence_level) / 2, values.size - 1)
        margin = margin * spread / np.sqrt(values.size)
        interval = _finite_interval(mean - margin, mean + margin)
    return InferenceSensitivityRow(
        experiment=head[Column.EXPERIMENT],
        salt=head[Column.SALT],
        alpha=head[Column.ALPHA],
        metric=head[Column.METRIC],
        learner=head[Column.LEARNER],
        estimand=head[Column.ESTIMAND],
        evidence_class=EvidenceClass.POST_HOC_DIAGNOSTIC,
        seed_count=values.size,
        positive_seeds=positive,
        negative_seeds=negative,
        zero_seeds=values.size - nonzero,
        mean_difference=mean,
        t_ci_low=interval.low if interval else None,
        t_ci_high=interval.high if interval else None,
        exact_sign_p=stats.binomtest(positive, nonzero).pvalue if nonzero else 1.0,
    )


def inference_sensitivity_table(decomposition: DecompositionTable, config: Config) -> EffectsTable:
    keys = [
        Column.EXPERIMENT,
        Column.SALT,
        Column.ALPHA,
        Column.METRIC,
        Column.LEARNER,
        Column.ESTIMAND,
    ]
    resolved = decomposition.filter(
        is_one_of(Column.ESTIMAND, [Estimand.TOTAL_GAIN, Estimand.POOLING_GAIN, Estimand.CTK_GAIN])
    ).sort(Column.SEED)
    return records_to_frame(
        [_inference_row(group, config) for group in resolved.partition_by(keys)]
    )
