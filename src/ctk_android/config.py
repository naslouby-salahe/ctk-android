import hashlib
from typing import Self

import yaml
from pydantic import BaseModel, ConfigDict, model_validator

from ctk_android.enums import (
    BlendComponentPolicy,
    ConfigField,
    ConfigFile,
    Device,
    EligibilityProfile,
    ErrorMessage,
    ExecutionMode,
    ExperimentDesign,
    ExperimentName,
    LamdaRelease,
    Learner,
    LibraryOption,
    LogLevel,
    NoveltyDescriptor,
    Representation,
    Separator,
    SourceFamilyLabel,
    TemporalFeatureSet,
    TextEncoding,
    Tolerance,
)
from ctk_android.paths import Paths
from ctk_android.types import (
    Alpha,
    BatchSize,
    BlendWeight,
    BudgetRows,
    Confidence,
    DropoutRate,
    EligibilityRules,
    Epochs,
    ExceedanceCount,
    ExperimentRunsInMode,
    ExperimentSpec,
    ExperimentSpecs,
    FamilyName,
    Fingerprint,
    Fraction,
    IncludeAllDose,
    LabelPrefix,
    LearningRate,
    ModeSelection,
    NonNegativeRandomSeed,
    ProximalStrength,
    RandomSeed,
    RepresentationsNeeded,
    ResampleCount,
    RetryCount,
    RetryDelay,
    Rounds,
    RowCount,
    RunKey,
    RunPlan,
    SerializedConfig,
    SupportCount,
    TreeDepth,
    TreeIterations,
    UnitCount,
    VirusTotalCount,
    WeightDecay,
    YearMonth,
)


class Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra=LibraryOption.FORBID_EXTRA)


class SeedConfig(Frozen):
    smoke: tuple[NonNegativeRandomSeed, ...]
    development: tuple[NonNegativeRandomSeed, ...]
    confirmatory: tuple[NonNegativeRandomSeed, ...]
    permutation_control: tuple[NonNegativeRandomSeed, ...]
    large_family: tuple[NonNegativeRandomSeed, ...]
    exact_dose: tuple[NonNegativeRandomSeed, ...]
    placebo_controls: tuple[NonNegativeRandomSeed, ...]
    representation: tuple[NonNegativeRandomSeed, ...]
    temporal: tuple[NonNegativeRandomSeed, ...]
    personalization_confirmatory: tuple[NonNegativeRandomSeed, ...]

    @model_validator(mode=LibraryOption.VALIDATE_AFTER)
    def _disjoint_roles(self) -> Self:
        every_seed = (
            *self.smoke,
            *self.development,
            *self.confirmatory,
            *self.permutation_control,
            *self.large_family,
            *self.exact_dose,
            *self.placebo_controls,
            *self.representation,
            *self.temporal,
            *self.personalization_confirmatory,
        )
        if len(every_seed) != len(set(every_seed)):
            raise ValueError(ErrorMessage.SEED_ROLES)
        return self

    def for_mode(self, mode: ExecutionMode) -> tuple[RandomSeed, ...]:
        if mode is ExecutionMode.SMOKE:
            return self.smoke
        if mode is ExecutionMode.DEVELOPMENT:
            return self.development
        if mode is ExecutionMode.PERMUTATION_CONTROL:
            return self.permutation_control
        if mode is ExecutionMode.DESIGN_STUDIES:
            return self.large_family
        if mode is ExecutionMode.TEMPORAL:
            return self.temporal
        return self.confirmatory

    def for_design(self, mode: ExecutionMode, design: ExperimentDesign) -> tuple[RandomSeed, ...]:
        if (
            mode is ExecutionMode.DESIGN_STUDIES
            and design is ExperimentDesign.PARTITION_OUTCOME_INDEPENDENT
        ):
            return self.confirmatory
        if mode is ExecutionMode.DESIGN_STUDIES and design is ExperimentDesign.EXACT_DOSE:
            return self.exact_dose
        if mode is ExecutionMode.DESIGN_STUDIES and design in (
            ExperimentDesign.PLACEBO_ROBUST,
            ExperimentDesign.MATCHED_REPLACEMENT,
        ):
            return self.placebo_controls
        if mode is ExecutionMode.DESIGN_STUDIES and design is ExperimentDesign.REPRESENTATION:
            return self.representation
        return self.for_mode(mode)


class TemporalCutoffs(Frozen):
    fit_end: YearMonth
    calibration_end: YearMonth

    @model_validator(mode=LibraryOption.VALIDATE_AFTER)
    def _ordered_months(self) -> Self:
        from datetime import datetime

        try:
            first = datetime.strptime(self.fit_end, LibraryOption.MONTH_FORMAT)
            second = datetime.strptime(self.calibration_end, LibraryOption.MONTH_FORMAT)
        except ValueError as error:
            raise ValueError(ErrorMessage.INVALID_TEMPORAL_CUTOFFS) from error
        if first >= second:
            raise ValueError(ErrorMessage.INVALID_TEMPORAL_CUTOFFS)
        return self


class CampaignConfig(Frozen):
    busy_retries: RetryCount
    retry_delay_seconds: RetryDelay


class ProjectConfig(Frozen):
    temporal_representation: Representation
    temporal_cutoffs: TemporalCutoffs
    temporal_alternatives: tuple[TemporalCutoffs, ...]
    seeds: SeedConfig
    device: Device
    logging_level: LogLevel
    campaign: CampaignConfig


class PartitionConfig(Frozen):
    fit: Fraction
    calibration: Fraction
    test: Fraction
    attempts: SupportCount

    @model_validator(mode=LibraryOption.VALIDATE_AFTER)
    def _sums_to_one(self) -> Self:
        if abs(self.fit + self.calibration + self.test - 1.0) > Tolerance.PARTITION_FRACTIONS:
            raise ValueError(ErrorMessage.FRACTIONS_SUM)
        return self


class FamilySelectionConfig(Frozen):
    candidate_min_total_support: SupportCount
    set_size: SupportCount


class NaturalScarcityConfig(Frozen):
    max_target_share: Fraction
    peer_min_fit: SupportCount
    own_domain_min_test: SupportCount


class DataConfig(Frozen):
    lamda_release: LamdaRelease
    expected_rows: RowCount
    expected_features: SupportCount
    malware_min_vt: VirusTotalCount
    benign_vt: VirusTotalCount
    singleton_prefix: LabelPrefix
    unknown_labels: tuple[SourceFamilyLabel, ...]
    play_era_boundary: YearMonth
    partition: PartitionConfig
    family_selection: FamilySelectionConfig
    eligibility: EligibilityRules
    natural_scarcity: NaturalScarcityConfig
    smoke_family_set_size: SupportCount

    def stable_json(self) -> SerializedConfig:
        return self.model_dump_json(exclude={ConfigField.ELIGIBILITY: {EligibilityProfile.DOSE}})

    def stable_fingerprint(self) -> Fingerprint:
        return hashlib.sha256(self.stable_json().encode()).hexdigest()


class TreeConfig(Frozen):
    max_iter: TreeIterations
    max_depth: TreeDepth
    learning_rate: LearningRate


class TrainingConfig(Frozen):
    batch_size: BatchSize
    learning_rate: LearningRate
    weight_decay: WeightDecay
    hidden_units: tuple[UnitCount, ...]
    dropout: DropoutRate
    local_epochs: Epochs
    central_epochs: Epochs
    federated_rounds: Rounds
    federated_local_epochs: Epochs
    fedprox_mu: ProximalStrength
    finetune_epochs: Epochs
    blend_weight: BlendWeight
    trees: TreeConfig
    min_rows_per_class: SupportCount


class OperatingConfig(Frozen):
    primary_alpha: Alpha
    alphas: tuple[Alpha, ...]
    min_expected_exceedances: ExceedanceCount
    realised_fpr_tolerance: Fraction


class FairnessGrids(Frozen):
    local_epochs: tuple[Epochs, ...]
    finetune_epochs: tuple[Epochs, ...]
    fedprox_mu: tuple[ProximalStrength, ...]


class NoveltyConfig(Frozen):
    min_active_prevalence: Fraction
    min_known_family_rows: SupportCount
    primary_descriptor: NoveltyDescriptor


class ExperimentsConfig(Frozen):
    budgets: BudgetRows
    training: TrainingConfig
    smoke_training: TrainingConfig
    operating: OperatingConfig
    novelty: NoveltyConfig
    dose_levels: tuple[SupportCount, ...]
    dose_include_all_available: IncludeAllDose
    top_family_removal_count: SupportCount
    fairness_grids: FairnessGrids
    permutation_seed_offset: NonNegativeRandomSeed
    permutation_control_experiments: tuple[ExperimentName, ...]
    large_family_experiments: tuple[ExperimentName, ...]
    exact_dose_levels: tuple[SupportCount, ...]
    placebo_min_malware_rows: SupportCount
    robust_trim_per_side: SupportCount
    representation_min_prevalence: Fraction
    temporal_wide_release: LamdaRelease | None
    representation_priority_families: tuple[FamilyName, ...]
    representation_contrast_families: tuple[FamilyName, ...]
    representation_separate_families: tuple[FamilyName, ...]
    experiments: ExperimentSpecs

    @model_validator(mode=LibraryOption.VALIDATE_AFTER)
    def _wide_release_declared(self) -> Self:
        if self.needs_temporal_wide() and self.temporal_wide_release is None:
            raise ValueError(ErrorMessage.TEMPORAL_WIDE_RELEASE_MISSING)
        return self

    def wide_release(self) -> LamdaRelease:
        if self.temporal_wide_release is None:
            raise ValueError(ErrorMessage.TEMPORAL_WIDE_RELEASE_MISSING)
        return self.temporal_wide_release

    def runs_in(self, experiment: ExperimentName, mode: ExecutionMode) -> ExperimentRunsInMode:
        if mode is ExecutionMode.PERMUTATION_CONTROL:
            return experiment in self.permutation_control_experiments
        if mode is ExecutionMode.DESIGN_STUDIES:
            return (
                experiment in self.large_family_experiments
                or mode in self.experiments[experiment].modes
            )
        return mode in self.experiments[experiment].modes

    def needs_temporal_wide(self) -> RepresentationsNeeded:
        return any(
            spec.temporal_features is TemporalFeatureSet.STATIC_WIDE
            for spec in self.experiments.values()
        )

    def needs_representations(self) -> RepresentationsNeeded:
        return any(spec.representation is not None for spec in self.experiments.values())

    def campaign_modes(self, experiment: ExperimentName) -> ModeSelection:
        return tuple(
            mode
            for mode in ExecutionMode
            if mode is not ExecutionMode.SMOKE and self.runs_in(experiment, mode)
        )

    def design_fingerprint_parts(self, design: ExperimentDesign) -> tuple[SerializedConfig, ...]:
        parts = [
            part
            for part in (
                f"{design}{self.exact_dose_levels}"
                if design is ExperimentDesign.EXACT_DOSE
                else None,
                f"{design}{self.placebo_min_malware_rows}{self.robust_trim_per_side}"
                if design is ExperimentDesign.PLACEBO_ROBUST
                else None,
                f"{design}{self.representation_min_prevalence}"
                if design is ExperimentDesign.REPRESENTATION
                else None,
            )
            if part is not None
        ]
        return tuple(parts)


class StatisticalThresholds(Frozen):
    ctk_min_gain: Fraction
    dose_min_peers: SupportCount
    known_family_tolerance: Fraction
    fpr_tolerance: Fraction
    poor_full_recall: Fraction
    mechanism_mean_gap: Fraction
    mechanism_worst_gap: Fraction


class StatisticsConfig(Frozen):
    bootstrap_resamples: ResampleCount
    cluster_bootstrap_resamples: ResampleCount
    confidence_level: Confidence
    statistics_seed: NonNegativeRandomSeed
    share_min_total_gain: Fraction
    thresholds: StatisticalThresholds


class Config(Frozen):
    project: ProjectConfig
    data: DataConfig
    experiments: ExperimentsConfig
    statistics: StatisticsConfig

    def temporal_permissions(self) -> Self:
        return self.model_copy(
            update={
                ConfigField.PROJECT: self.project.model_copy(
                    update={ConfigField.TEMPORAL_REPRESENTATION: Representation.LAMDA_STATIC}
                )
            }
        )

    def training_for(self, mode: ExecutionMode) -> TrainingConfig:
        if mode is ExecutionMode.SMOKE:
            return self.experiments.smoke_training
        return self.experiments.training

    def seeds_for(self, experiment: ExperimentName, mode: ExecutionMode) -> tuple[RandomSeed, ...]:
        if experiment is ExperimentName.LOCAL_HEAVY_BLEND and mode is ExecutionMode.CONFIRMATORY:
            return self.project.seeds.personalization_confirmatory
        design = self.experiments.experiments[experiment].design
        return self.project.seeds.for_design(mode, design)

    def run_keys(self, experiment: ExperimentName, modes: ModeSelection) -> RunPlan:
        salts = self.experiments.experiments[experiment].salts
        return tuple(
            RunKey(mode=mode, experiment=experiment, seed=seed, salt=salt)
            for mode in modes
            for seed in self.seeds_for(experiment, mode)
            for salt in salts
        )

    def mode_keys(self, mode: ExecutionMode) -> RunPlan:
        return tuple(
            key
            for experiment in self.experiments.experiments
            if self.experiments.runs_in(experiment, mode)
            for key in self.run_keys(experiment, (mode,))
        )

    def experiment_keys(self, experiment: ExperimentName) -> RunPlan:
        modes = tuple(mode for mode in ExecutionMode if self.experiments.runs_in(experiment, mode))
        return self.run_keys(experiment, modes)

    def campaign_keys(self, experiment: ExperimentName) -> RunPlan:
        return self.run_keys(experiment, self.experiments.campaign_modes(experiment))

    def run_parts(self, spec: ExperimentSpec, mode: ExecutionMode) -> tuple[SerializedConfig, ...]:
        experiments = self.experiments
        return (
            self.data.stable_json(),
            self.training_for(mode).model_dump_json(),
            spec.model_dump_json(exclude_defaults=True),
            experiments.operating.model_dump_json(),
            experiments.novelty.model_dump_json(),
            experiments.fairness_grids.model_dump_json(),
            f"{experiments.budgets[spec.budget]}",
            f"{experiments.dose_levels}{experiments.dose_include_all_available}",
            f"{experiments.permutation_seed_offset}",
            *(
                (BlendComponentPolicy.CONDITION_SPECIFIC,)
                if {Learner.BLEND, Learner.LOCAL_HEAVY_BLEND} & set(spec.learners)
                else ()
            ),
            *self.design_parts(spec),
        )

    def resolved_configuration(self, spec: ExperimentSpec, mode: ExecutionMode) -> SerializedConfig:
        return Separator.NEWLINE.join(self.run_parts(spec, mode))

    def run_fingerprint(self, spec: ExperimentSpec, mode: ExecutionMode) -> Fingerprint:
        return hashlib.sha256(self.resolved_configuration(spec, mode).encode()).hexdigest()

    def design_parts(self, spec: ExperimentSpec) -> tuple[SerializedConfig, ...]:
        if spec.design is ExperimentDesign.STANDARD:
            return ()
        if spec.design in (
            ExperimentDesign.TEMPORAL_PERMISSIONS,
            ExperimentDesign.TEMPORAL_REFERENCE,
        ):
            return (
                self.data.eligibility[spec.eligibility].model_dump_json(),
                self.project.temporal_cutoffs.model_dump_json(),
                *(
                    (self.experiments.wide_release(),)
                    if spec.temporal_features is TemporalFeatureSet.STATIC_WIDE
                    else ()
                ),
                *(cutoff.model_dump_json() for cutoff in self.project.temporal_alternatives),
            )
        return (
            self.data.eligibility[spec.eligibility].model_dump_json(),
            *self.experiments.design_fingerprint_parts(spec.design),
        )

    def fingerprint(self) -> Fingerprint:
        return hashlib.sha256(self.model_dump_json().encode()).hexdigest()


def load_config(paths: Paths) -> Config:
    def read[Section: BaseModel](name: ConfigFile, model: type[Section]) -> Section:
        payload = yaml.safe_load(paths.config_file(name).read_text(encoding=TextEncoding.UTF8))
        if model is ExperimentsConfig:
            payload.setdefault(ConfigField.TEMPORAL_WIDE_RELEASE, None)
        return model.model_validate(payload)

    return Config(
        project=read(ConfigFile.PROJECT, ProjectConfig),
        data=read(ConfigFile.DATA, DataConfig),
        experiments=read(ConfigFile.EXPERIMENTS, ExperimentsConfig),
        statistics=read(ConfigFile.STATISTICS, StatisticsConfig),
    )
