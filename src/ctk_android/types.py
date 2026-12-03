from collections.abc import Sequence
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from enum import StrEnum
from pathlib import Path
from typing import Annotated, Any, NamedTuple, NewType, Protocol, Self

import numpy as np
import polars as pl
import scipy.sparse as sp
import torch
from numpy.typing import NDArray
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator
from sklearn.ensemble import HistGradientBoostingClassifier

from ctk_android.enums import (
    Aggregation,
    Artifact,
    BudgetLevel,
    CampaignOrdering,
    CampaignRunStatus,
    ClientId,
    Column,
    CompletionState,
    ConsistencyMeasure,
    ContrastFamily,
    CtkAggregation,
    DatasetName,
    DesignContrast,
    DesignContrastFamily,
    Device,
    DiagnosticColumn,
    DoctorCheck,
    EligibilityProfile,
    ErrorMessage,
    Estimand,
    EvaluationPopulation,
    EvidenceClass,
    ExecutionMode,
    ExperimentDesign,
    ExperimentName,
    ExposureCondition,
    ExposureMode,
    FailureReason,
    FamilyLabelSource,
    FamilyOutcomeMeasure,
    FamilyPredictor,
    FamilySetName,
    FamilySetScope,
    FprSensitivityScenario,
    GitArgument,
    Grouping,
    IntervalStatus,
    LamdaRelease,
    LargeFamilyMeasure,
    Learner,
    LibraryOption,
    LogField,
    MaskingContrast,
    Metric,
    ModelFamily,
    NameFragment,
    NoveltyDescriptor,
    OperatingPointStatus,
    OptimizationStatus,
    PartitionEvidenceStatus,
    PartitionSelection,
    PartitionSourceStatus,
    Pattern,
    PermutationOutcome,
    PlotText,
    PromotionBlock,
    PromotionState,
    ReallocationStratum,
    ReportStage,
    ReportTable,
    Representation,
    RepresentationGroup,
    RepresentationMeasure,
    ResultsFile,
    RobustnessScope,
    RunStatus,
    Sensitivity,
    SignTail,
    SplitRole,
    Stage,
    StudyName,
    TemporalClientId,
    TemporalFeatureSet,
    TemporalLayout,
    TemporalReferenceMethod,
    TradeoffComparison,
    TradeoffMeasure,
    TrainingPhase,
    TransferScope,
    TunedParameter,
    ValidationCheck,
    VarianceComponent,
    VarianceSource,
)

NonNegativeInt = Annotated[int, Field(ge=0)]
PositiveInt = Annotated[int, Field(gt=0)]
NonNegativeFloat = Annotated[float, Field(ge=0.0)]
PositiveFloat = Annotated[float, Field(gt=0.0)]
FiniteFloat = Annotated[float, Field(allow_inf_nan=False)]
UnitInterval = Annotated[float, Field(ge=0.0, le=1.0, allow_inf_nan=False)]
OpenUnitInterval = Annotated[float, Field(gt=0.0, lt=1.0, allow_inf_nan=False)]

RandomSeed = NewType("RandomSeed", int)
ReferenceSeed = int
SeedComponent = NewType("SeedComponent", int)
NonNegativeRandomSeed = Annotated[RandomSeed, Field(ge=0)]
Salt = NonNegativeInt
RowCount = NonNegativeInt
FeatureCount = PositiveInt
Epochs = PositiveInt
Rounds = PositiveInt
BatchSize = PositiveInt
UnitCount = PositiveInt
ResampleCount = PositiveInt
TreeIterations = PositiveInt
TreeDepth = PositiveInt
VirusTotalCount = NonNegativeInt
Rank = NonNegativeInt
IsDoseSweep = bool
IsFairnessGrid = bool
TuningValue = NonNegativeFloat
Axis = NonNegativeInt
ExceedanceCount = PositiveInt
EffectiveDoseCount = NonNegativeInt

Fraction = UnitInterval
Seconds = NonNegativeFloat
RetryDelay = Annotated[float, Field(ge=0, le=60)]
RetryCount = Annotated[int, Field(ge=0, le=5)]
Rate = UnitInterval
Alpha = OpenUnitInterval
Confidence = OpenUnitInterval
LearningRate = PositiveFloat
WeightDecay = NonNegativeFloat
DropoutRate = UnitInterval
ProximalStrength = NonNegativeFloat
BlendWeight = UnitInterval
Score = FiniteFloat
LossValue = FiniteFloat
RoundIndex = NonNegativeInt
Threshold = FiniteFloat
Effect = FiniteFloat
Correlation = FiniteFloat
PValue = UnitInterval

FamilyName = Annotated[str, StringConstraints(strip_whitespace=True)]
YearMonth = Annotated[str, StringConstraints(pattern=Pattern.YEAR_MONTH)]
Fingerprint = Annotated[str, StringConstraints(pattern=Pattern.SHA256)]
SerializedConfig = Annotated[str, StringConstraints(min_length=1)]
Message = Annotated[str, StringConstraints(min_length=1)]
CampaignStatusExisted = bool
FeatureColumn = Annotated[str, StringConstraints(pattern=Pattern.FEATURE_COLUMN)]
ArmLabel = NewType("ArmLabel", str)
DoseLabel = NewType("DoseLabel", str)

FloatArray = NDArray[np.float64]
Float32Array = NDArray[np.float32]
IntArray = NDArray[np.int64]
BoolArray = NDArray[np.bool_]
ByteMatrix = NDArray[np.uint8]
CsrMatrix = sp.csr_matrix
ObjectArray = NDArray[np.object_]

Table = pl.DataFrame
ArtifactTables = dict[Artifact, pl.DataFrame]
SummaryTable = pl.DataFrame
DecompositionTable = pl.DataFrame
FamilyCountsTable = pl.DataFrame
FamilySeedTable = pl.DataFrame
FamilyEffectsTable = pl.DataFrame
FamilyArmTable = pl.DataFrame
DoseRecallTable = pl.DataFrame
ExposureTable = pl.DataFrame
TargetsTable = pl.DataFrame
EffectiveDoseTable = pl.DataFrame
DoseCurveTable = pl.DataFrame
DoseLevelTable = pl.DataFrame
EffectsTable = pl.DataFrame
DescriptorTable = pl.DataFrame
NoveltyTable = pl.DataFrame
DescriptorScoreTable = pl.DataFrame
MicroGainTable = pl.DataFrame
CalibrationTable = pl.DataFrame
ConvergenceTable = pl.DataFrame
RobustnessTable = pl.DataFrame
PooledRecallTable = pl.DataFrame
GroupTable = pl.DataFrame
JoinedTable = pl.DataFrame
UnmatchedTable = pl.DataFrame
AssignmentsTable = pl.DataFrame
ClientSupportTable = pl.DataFrame
LabelledTable = pl.DataFrame
FamilySupportTable = pl.DataFrame
EligibilityTable = pl.DataFrame
RoleCountsTable = pl.DataFrame
RoleSliceTable = pl.DataFrame
ClientFitRowsTable = pl.DataFrame
PairsTable = pl.DataFrame
IdentitiesTable = pl.DataFrame
ComponentSummaryTable = pl.DataFrame
LamdaMetadataTable = pl.DataFrame
AndroZooTable = pl.DataFrame
ClientCountsTable = pl.DataFrame
DiscriminationTable = pl.DataFrame
OperatingTable = pl.DataFrame
RatesTable = pl.DataFrame
MetricTable = pl.DataFrame
FamilyRescueTable = pl.DataFrame
RunIndexTable = pl.DataFrame
ClientAuditTable = pl.DataFrame
ArmComparisonTable = pl.DataFrame
DecompositionReportTable = pl.DataFrame
DoseReportTable = pl.DataFrame
FamilyLevelTable = pl.DataFrame
ClusterTable = pl.DataFrame
StudyTable = pl.DataFrame
RoleFrame = pl.DataFrame
ValueSeries = pl.Series
RoleSeries = pl.Series
PackageSeries = pl.Series
Sha256Series = pl.Series
RowIndices = IntArray
Prevalence = FloatArray
ActiveMask = BoolArray
NoveltyVector = FloatArray
GainVector = FloatArray
SeedEffects = FloatArray
PValueVector = FloatArray
HitVector = IntArray
TrialVector = IntArray
GroupIds = IntArray
IdentityIds = IntArray
BinaryMatrix = ByteMatrix
FeatureMatrix = BinaryMatrix | Float32Array | CsrMatrix
ModelInputs = Float32Array
ColumnIds = IntArray
PositionArray = IntArray
HalfPrecision = bool
LabelVector = IntArray
AttributeColumn = ObjectArray
RowMask = BoolArray
LogitVector = FloatArray
ScoreVector = FloatArray
Priorities = FloatArray
WeightVector = FloatArray
LogitChunk = Float32Array
PlotVector = FloatArray
SelectionTable = pl.DataFrame
AnchoredTable = pl.DataFrame
TradeoffTable = pl.DataFrame
SynthesisTable = pl.DataFrame
AuditTable = pl.DataFrame
HeadroomTable = pl.DataFrame
PatternTable = pl.DataFrame
FidelityTable = pl.DataFrame
ComparisonTable = pl.DataFrame
ClientCtkTable = pl.DataFrame
VarianceTable = pl.DataFrame
SeedMatrix = FloatArray
AssociationTable = pl.DataFrame
FamilyClientTable = pl.DataFrame
LargeSelectionTable = pl.DataFrame
LargeFamilyTable = pl.DataFrame
LargeSummaryTable = pl.DataFrame
CellTable = pl.DataFrame
HeterogeneityTable = pl.DataFrame
MaskingTable = pl.DataFrame
TransferTable = pl.DataFrame
GroupCodes = IntArray
VarianceVector = FloatArray
DevianceAndGradient = tuple[LossValue, FloatArray]
ExperimentRunsInMode = bool
ArmSeries = pl.DataFrame
MeanTrialCount = NonNegativeFloat
ScopeMap = dict[ExperimentName, RobustnessScope]
PlotSize = PositiveFloat

Directory = Path
Moment = datetime
GitOutput = NewType("GitOutput", str)
GitArguments = Sequence[GitArgument | Message]
Clean = bool
SourceSnapshotComplete = bool
LamdaReleaseFiles = list[Path]
EntryName = Annotated[str, StringConstraints(min_length=1)]
File = Path
DeviceId = NonNegativeInt

StateDict = dict[str, torch.Tensor]


ModeSelection = tuple[ExecutionMode, ...]


SourceHashes = dict[EntryName, Message]


class CampaignCost(NamedTuple):
    work: RowCount
    experiment: ExperimentName
    mode: ExecutionMode
    seed: RandomSeed
    salt: Salt


class FrozenRecord(BaseModel):
    model_config = ConfigDict(
        frozen=True, extra=LibraryOption.FORBID_EXTRA, arbitrary_types_allowed=True
    )


class ForestRow(FrozenRecord):
    metric: Metric | None
    sensitivity: Sensitivity | None
    scope: RobustnessScope
    salt: Salt
    learner: Learner
    alpha: Alpha


LabelPrefix = Annotated[str, StringConstraints(min_length=1)]
SupportCount = NonNegativeInt
FileStatKey = Annotated[str, StringConstraints(min_length=1)]
FileName = Annotated[str, StringConstraints(min_length=1)]


class PartitionKey(FrozenRecord):
    seed: NonNegativeRandomSeed
    salt: Salt
    grouping: Grouping
    profile: EligibilityProfile
    selection: PartitionSelection = PartitionSelection.ELIGIBILITY_MAXIMUM


class RunKey(FrozenRecord):
    mode: ExecutionMode
    experiment: ExperimentName
    seed: NonNegativeRandomSeed
    salt: Salt


RunPairs = tuple[tuple[RunKey, RunKey], ...]


class WorkingSourceFile(FrozenRecord):
    name: EntryName
    digest: Fingerprint


class SnapshotFile(FrozenRecord):
    name: EntryName
    digest: Fingerprint
    mode: int


class SnapshotInventory(FrozenRecord):
    revision: Message
    branch: Message
    git_status: GitOutput
    files: tuple[SnapshotFile, ...]


class WorkspaceSnapshot(FrozenRecord):
    digest: Fingerprint
    inventory: SnapshotInventory


class PreprocessingSnapshot(FrozenRecord):
    source_digest: Fingerprint
    workspace_snapshot_digest: Fingerprint
    configuration_fingerprint: Fingerprint
    files: tuple[WorkingSourceFile, ...]


class RunSourceSnapshot(FrozenRecord):
    name: EntryName
    source_files: tuple[WorkingSourceFile, ...]


class SourceFingerprint(FrozenRecord):
    dataset: DatasetName
    fingerprint: Fingerprint
    file_count: RowCount
    total_bytes: RowCount


class ValidationRecord(FrozenRecord):
    check: ValidationCheck
    passed: bool
    detail: Message


ValidationRecords = tuple[ValidationRecord, ...]


class TemporalCandidateSpec(FrozenRecord):
    layout: TemporalLayout
    fit_end: YearMonth
    calibration_end: YearMonth
    clients: tuple[Message, ...]


class TemporalCandidate(FrozenRecord):
    specification: TemporalCandidateSpec
    evaluated: bool
    selected: bool
    fit_eligible_families: RowCount
    jointly_evaluable_cells: RowCount
    validations: ValidationRecords


class TemporalSearch(FrozenRecord):
    clients: Table
    candidates: tuple[TemporalCandidate, ...]


class TemporalAudit(FrozenRecord):
    clients: Table
    families: Table
    study: Table
    candidates: tuple[TemporalCandidate, ...]
    validations: ValidationRecords
    permission_features: Table | None = None


class McNdroidShard(FrozenRecord):
    matrix: File
    meta: File


class ShaBlock(FrozenRecord):
    shas: Sha256Series
    matrix: CsrMatrix


class CsrFiles(FrozenRecord):
    data: File
    indices: File
    indptr: File


class TransformRule(FrozenRecord):
    min_prevalence: Fraction | None


class InputTransform(FrozenRecord):
    columns: ColumnIds | None
    mean: ModelInputs
    spread: ModelInputs


class OverlapManifest(FrozenRecord):
    lamda_rows: RowCount
    rows: RowCount
    malware_rows: RowCount
    benign_rows: RowCount
    lamda_features: FeatureCount
    static_features: FeatureCount
    graph_features: FeatureCount
    json_columns_total: FeatureCount


class Provenance(FrozenRecord):
    stage: Stage
    inputs: Fingerprint


class CtkError(Exception):
    def __init__(self, reason: FailureReason, message: Message) -> None:
        super().__init__(message)
        self.reason = reason


class LamdaTable(FrozenRecord):
    metadata: LamdaMetadataTable
    features: BinaryMatrix
    non_binary_cells: RowCount
    negative_cells: RowCount


class JoinResult(FrozenRecord):
    joined: JoinedTable
    unmatched: UnmatchedTable
    validations: tuple[ValidationRecord, ...]


ClientIdentifier = ClientId | TemporalClientId


class TargetPair(FrozenRecord):
    client: ClientIdentifier
    family: FamilyName


class PartitionResult(FrozenRecord):
    roles: RoleSeries
    attempt: NonNegativeInt
    controlled: PairsTable
    natural: PairsTable
    validations: tuple[ValidationRecord, ...]


class StageReport(FrozenRecord):
    stage: Stage
    directory: Directory
    reused: bool
    fingerprint: Fingerprint


DoseRequest = NonNegativeInt | None
TrainingRows = dict[ClientIdentifier, IntArray]


class ArmRow(FrozenRecord):
    learner: Learner
    condition: ExposureCondition
    dose: DoseRequest
    parameter: TunedParameter | None = None
    tuning_value: TuningValue | None = None


class EpochStat(FrozenRecord):
    epoch: RoundIndex
    loss: LossValue | None
    nonfinite_batches: RowCount
    parameters_finite: bool


FitTrace = tuple[EpochStat, ...]
FiniteParameters = bool


class TrainingRecord(FrozenRecord):
    phase: TrainingPhase
    client: ClientIdentifier | None
    round: RoundIndex | None
    epoch: RoundIndex | None
    loss: LossValue | None
    nonfinite_batches: RowCount
    parameters_finite: bool
    status: OptimizationStatus


class TrainingRow(FrozenRecord):
    learner: Learner
    condition: ExposureCondition
    dose: DoseRequest
    parameter: TunedParameter | None
    tuning_value: TuningValue | None
    phase: TrainingPhase
    client: ClientIdentifier | None
    round: RoundIndex | None
    epoch: RoundIndex | None
    loss: LossValue | None
    nonfinite_batches: RowCount
    parameters_finite: bool
    status: OptimizationStatus


class TuningPoint(FrozenRecord):
    parameter: TunedParameter
    level: TuningValue


class ArmKey(FrozenRecord):
    learner: Learner
    condition: ExposureCondition
    dose: DoseRequest
    tuning: TuningPoint | None = None

    def label(self) -> ArmLabel:
        dose = NameFragment.ALL_DOSE if self.dose is None else f"{self.dose}"
        parts = [self.learner, self.condition, f"{NameFragment.DOSE}{dose}"]
        if self.tuning is not None:
            parts.append(f"{self.tuning.parameter}{NameFragment.SEPARATOR}{self.tuning.level}")
        return ArmLabel(NameFragment.ARM_SEPARATOR.join(parts))

    def columns(self) -> ArmRow:
        return ArmRow(
            learner=self.learner,
            condition=self.condition,
            dose=self.dose,
            parameter=None if self.tuning is None else self.tuning.parameter,
            tuning_value=None if self.tuning is None else self.tuning.level,
        )


class TrainingTrace:
    def __init__(self) -> None:
        self._pending: list[TrainingRecord] = []
        self.rows: list[TrainingRow] = []

    def record(self, records: Sequence[TrainingRecord]) -> None:
        self._pending.extend(records)

    def commit_arm(self, arm: ArmKey) -> None:
        arm_columns = arm.columns().model_dump()
        self.rows.extend(
            TrainingRow(**arm_columns, **record.model_dump()) for record in self._pending
        )
        self._pending.clear()


class StudyData(FrozenRecord):
    table: StudyTable
    features: FeatureMatrix


class TemporalPermissionFeatures(FrozenRecord):
    study: StudyData
    audit: Table


class TemporalWideManifest(FrozenRecord):
    release: LamdaRelease
    rows: RowCount
    features: FeatureCount
    sources: tuple[WorkingSourceFile, ...]


class TemporalPreparedStudy(FrozenRecord):
    study: StudyData
    targets: tuple[TargetPair, ...]
    protocol: TemporalCandidateSpec
    families: Table
    features: Table
    validations: ValidationRecords
    config: Fingerprint
    inputs: tuple[WorkingSourceFile, ...]


class TemporalReferenceAudit(FrozenRecord):
    study: StudyData
    clients: Table
    targets: Table
    ready: bool
    validations: ValidationRecords = ()


class TemporalReferenceIdentity(FrozenRecord):
    method: TemporalReferenceMethod
    seed: NonNegativeRandomSeed
    protocol: TemporalCandidateSpec
    preparation_config: Fingerprint
    reference_config: Fingerprint
    input_digest: Fingerprint
    targets: tuple[TargetPair, ...]
    population_digest: Fingerprint
    feature_digest: Fingerprint
    feature_rows: RowCount
    feature_columns: FeatureCount
    chronological_assignment_digest: Fingerprint
    randomized_assignment_digest: Fingerprint


class TemporalReferenceReport(FrozenRecord):
    audit: TemporalReferenceAudit
    identity: TemporalReferenceIdentity


TemporalRunInputs = tuple[TemporalPreparedStudy | None, TemporalReferenceReport | None]


class TemporalReferenceClientSupport(FrozenRecord):
    client: ClientIdentifier
    fit_benign: RowCount
    fit_malware: RowCount
    calibration_benign: RowCount
    test_benign: RowCount
    test_malware: RowCount
    temporal_supported: bool


class TemporalReferenceTargetSupport(FrozenRecord):
    client: ClientIdentifier
    family: FamilyName
    target_fit_rows: RowCount | None
    peer_fit_rows: RowCount | None
    federation_test_rows: RowCount | None
    target_test_rows: RowCount | None
    eligible: bool
    temporal_own_evaluable: bool


class TemporalReferencePlan(FrozenRecord):
    identity: TemporalReferenceIdentity
    feasible: bool
    clients: tuple[TemporalReferenceClientSupport, ...]
    targets: tuple[TemporalReferenceTargetSupport, ...]
    validations: ValidationRecords


class TemporalInputFingerprint(FrozenRecord):
    config: Fingerprint
    inputs: tuple[WorkingSourceFile, ...]


class TemporalRunProvenance(FrozenRecord):
    protocol: TemporalCandidateSpec
    preparation_config: Fingerprint
    inputs: tuple[WorkingSourceFile, ...]
    validations: ValidationRecords
    family_audit: Fingerprint
    feature_audit: Fingerprint
    reference: TemporalReferenceIdentity | None = None
    reference_validations: ValidationRecords = ()
    reference_client_audit: Fingerprint | None = None
    reference_target_audit: Fingerprint | None = None
    outputs: tuple[WorkingSourceFile, ...] = ()


class ExposureSpec(FrozenRecord):
    excluded: dict[ClientIdentifier, tuple[FamilyName, ...]]
    dose_caps: dict[FamilyName, SupportCount]
    dose_targets: dict[FamilyName, ClientIdentifier]


class Scorer(FrozenRecord):
    family: ModelFamily
    network: torch.nn.Module | None
    trees: HistGradientBoostingClassifier | None
    device: Device
    transform: InputTransform | None


ArmScores = dict[ClientIdentifier, FloatArray]


class OperatingPoint(FrozenRecord):
    threshold: Threshold
    calibration_benign: RowCount
    calibration_exceedances: RowCount
    calibration_ties: RowCount
    status: OperatingPointStatus


class PlannedRun(FrozenRecord):
    key: RunKey
    partition: PartitionKey
    targets: tuple[TargetPair, ...]
    status: RunStatus
    reason: FailureReason | None


class PlannedMatrix(NamedTuple):
    runs: list[PlannedRun]
    references: list[TemporalReferencePlan]


class RunReport(FrozenRecord):
    key: RunKey
    status: RunStatus
    reused: bool
    directory: Directory


class CampaignEvent(FrozenRecord):
    key: RunKey
    status: CampaignRunStatus
    occurred_at: datetime
    configuration_fingerprint: str
    source_sha256: SourceHashes
    detail: str | None
    reused: bool | None


class CampaignExecution(FrozenRecord):
    journal: File
    schedule: File
    outcomes: tuple[CampaignEvent, ...]


class CampaignSchedule(FrozenRecord):
    generated_at: datetime
    configuration_fingerprint: str
    source_sha256: SourceHashes
    ordering: CampaignOrdering
    keys: tuple[RunKey, ...]
    revision: Message | None = None
    workspace_snapshot_digest: Fingerprint | None = None
    resume: bool = False
    disk_budget_bytes: Message | None = None


class RecoveryRecord(FrozenRecord):
    key: RunKey
    recovered_at: datetime
    recovered_by_snapshot_digest: Fingerprint
    original_directory: EntryName
    files: tuple[WorkingSourceFile, ...]


class Stepper(Protocol):
    def zero_grad(self) -> None: ...

    def step(self) -> None: ...


class DoctorResult(FrozenRecord):
    check: DoctorCheck
    passed: bool
    detail: Message


class OperatingRow(ArmRow):
    client: ClientIdentifier
    alpha: Alpha
    threshold: Threshold
    calibration_benign: RowCount
    calibration_exceedances: RowCount
    calibration_ties: RowCount
    operating_status: OperatingPointStatus


class ClientCountRow(ArmRow):
    client: ClientIdentifier
    alpha: Alpha
    population: EvaluationPopulation
    hits: RowCount
    trials: RowCount


class FamilyCountRow(ClientCountRow):
    family: FamilyName
    unique_hits: SupportCount
    unique_trials: SupportCount


class DiscriminationRow(ArmRow):
    client: ClientIdentifier
    split: SplitRole
    auroc: Rate
    auprc: Rate


class ExposureRow(ArmRow):
    client: ClientIdentifier
    family: FamilyName
    rows: RowCount
    train_rows: RowCount


class DescriptorRow(FrozenRecord):
    client: ClientIdentifier
    family: FamilyName
    descriptor: NoveltyDescriptor
    value: Score


class RunState(FrozenRecord):
    key: RunKey
    status: RunStatus
    intact: bool


class StatusCounts(FrozenRecord):
    expected: RowCount
    completed: RowCount
    missing: RowCount
    failed: RowCount
    infeasible: RowCount
    invalid: RowCount
    state: CompletionState


class ExperimentStatus(FrozenRecord):
    experiment: ExperimentName
    modes: ModeSelection
    counts: StatusCounts


class CampaignStatus(FrozenRecord):
    experiments: tuple[ExperimentStatus, ...]
    total: StatusCounts


class InventoryEntry(FrozenRecord):
    name: FileName
    stat: FileStatKey
    digest: Fingerprint


class SourceInventory(FrozenRecord):
    entries: tuple[InventoryEntry, ...]


class ValidationDocument(FrozenRecord):
    validations: tuple[ValidationRecord, ...]


class LamdaSchema(FrozenRecord):
    release: LamdaRelease
    feature_count: FeatureCount
    metadata_columns: tuple[Column, ...]
    non_binary_cells_binarized: RowCount
    negative_cells: RowCount


class LamdaCounts(FrozenRecord):
    rows: RowCount
    malware: RowCount
    benign: RowCount


class LinkageSchema(FrozenRecord):
    columns: tuple[Column, ...]


class LinkageCounts(FrozenRecord):
    linked_rows: RowCount


class FamilySetDocument(FrozenRecord):
    families: tuple[FamilyName, ...]


class PartitionManifest(FrozenRecord):
    key: PartitionKey
    attempt: Rank
    eligible_controlled_pairs: RowCount
    eligible_natural_pairs: RowCount


class PlanSummary(FrozenRecord):
    mode: ExecutionMode
    config_fingerprint: Fingerprint
    runs: RowCount
    infeasible: RowCount
    seeds: tuple[NonNegativeRandomSeed, ...]
    source_digest: Fingerprint | None = None
    workspace_snapshot_digest: Fingerprint | None = None
    preprocessing_digest: Fingerprint | None = None
    matrix_digest: Fingerprint | None = None
    assignments_digest: Fingerprint | None = None
    temporal_inputs: Fingerprint | None = None
    temporal_protocol: TemporalCandidateSpec | None = None
    temporal_references: tuple[TemporalReferencePlan, ...] = ()


class RunStatusDocument(FrozenRecord):
    status: RunStatus
    reason: FailureReason | None


class EnvironmentRecord(FrozenRecord):
    python: Message
    platform: Message
    torch: Message
    numpy: Message
    polars: Message
    scikit_learn: Message
    device: Device


class DataFingerprints(FrozenRecord):
    lamda: Fingerprint
    androzoo: Fingerprint
    mcndroid_inventory: Fingerprint | None


class ExecutionRecord(FrozenRecord):
    revision: Message
    sources_clean: bool
    executed_at: Moment
    protocol: Fingerprint
    resolved_configuration: SerializedConfig
    data: DataFingerprints
    source_snapshot: RunSourceSnapshot | None = None
    workspace_snapshot_digest: Fingerprint | None = None


class RunInputs(FrozenRecord):
    key: RunKey
    partition: Provenance
    config: Fingerprint
    targets: tuple[TargetPair, ...]


class RunManifest(FrozenRecord):
    key: RunKey
    partition: PartitionKey
    targets: tuple[TargetPair, ...]
    arms: tuple[ArmKey, ...]
    budget: RowCount
    training: Fingerprint
    config: Fingerprint
    provenance: Provenance
    environment: EnvironmentRecord
    status: RunStatus
    execution: ExecutionRecord | None = None
    evidence_class: EvidenceClass | None = None
    temporal: TemporalRunProvenance | None = None
    outputs: tuple[WorkingSourceFile, ...] = ()
    inputs: tuple[WorkingSourceFile, ...] = ()


class RunValidationProvenance(FrozenRecord):
    manifest: RunManifest
    validation: ValidationDocument


class RunProvenanceDocument(FrozenRecord):
    runs: tuple[RunValidationProvenance, ...]


class ProximalAnchor(FrozenRecord):
    state: StateDict
    strength: ProximalStrength


class Interval(FrozenRecord):
    low: FiniteFloat
    high: FiniteFloat


class PairedEffect(FrozenRecord):
    mean: Effect
    median: Effect
    positive_seeds: RowCount
    seeds: RowCount
    effect_size: Effect | None
    interval: Interval | None
    p_value: PValue


class RunEvidence(FrozenRecord):
    index: RunIndexTable
    summary: SummaryTable
    clients: ClientCountsTable
    families: FamilyCountsTable
    exposure: ExposureTable
    novelty: NoveltyTable


class EffectRow(FrozenRecord):
    experiment: ExperimentName
    salt: Salt
    alpha: Alpha
    metric: Metric
    learner: Learner
    estimand: Estimand
    contrast_family: ContrastFamily
    mean_difference: Effect
    median_difference: Effect | None
    positive_seeds: RowCount | None
    seed_count: RowCount
    effect_size: Effect | None
    ci_low: Effect | None
    ci_high: Effect | None
    p_value: PValue | None
    p_holm: PValue | None


class InferenceSensitivityRow(FrozenRecord):
    experiment: ExperimentName
    salt: Salt
    alpha: Alpha
    metric: Metric
    learner: Learner
    estimand: Estimand
    evidence_class: EvidenceClass
    seed_count: RowCount
    positive_seeds: RowCount
    negative_seeds: RowCount
    zero_seeds: RowCount
    mean_difference: Effect
    t_ci_low: Effect | None
    t_ci_high: Effect | None
    exact_sign_p: PValue


class NoveltyAssociation(FrozenRecord):
    rho: Correlation
    p_value: PValue
    interval: Interval | None
    families: RowCount


class RobustnessRow(FrozenRecord):
    experiment: ExperimentName
    salt: Salt
    alpha: Alpha
    sensitivity: Sensitivity
    aggregation: CtkAggregation
    micro_pooled_ctk_gain: Effect
    median_difference: Effect
    ci_low: Effect | None
    ci_high: Effect | None
    positive_seeds: RowCount
    seed_count: RowCount


class SeedSummary(FrozenRecord):
    mean_difference: Effect
    median_difference: Effect
    ci_low: Effect | None
    ci_high: Effect | None
    positive_seeds: RowCount
    seed_count: RowCount


class EvidenceRow(SeedSummary):
    evidence_class: EvidenceClass


class AnchoredEffectRow(EvidenceRow):
    learner: Learner
    estimand: Estimand


class AnchoredSelectionRow(FrozenRecord):
    evidence_class: EvidenceClass
    client: ClientIdentifier
    seeds_selected: RowCount
    mean_local_recall: Fraction


class VarianceRow(FrozenRecord):
    evidence_class: EvidenceClass
    experiment: ExperimentName
    learner: Learner
    source: VarianceSource
    sum_squares: NonNegativeFloat
    degrees_of_freedom: RowCount
    share: Fraction


class RandomEffectsDesign(FrozenRecord):
    response: FloatArray
    factors: tuple[GroupCodes, ...]


class VarianceEstimate(FrozenRecord):
    variances: VarianceVector
    converged: bool


class HeterogeneityRow(FrozenRecord):
    evidence_class: EvidenceClass
    experiment: ExperimentName
    population: EvaluationPopulation
    component: VarianceComponent
    variance: NonNegativeFloat
    share: Fraction
    share_ci_low: Fraction | None
    share_ci_high: Fraction | None
    observations: RowCount
    cells: RowCount
    replicated_cells: RowCount
    seeds: RowCount
    families: RowCount
    clients: RowCount
    sampling_noise_reference: NonNegativeFloat
    converged: bool
    bootstrap_resamples: RowCount


class MaskingRow(FrozenRecord):
    evidence_class: EvidenceClass
    experiment: ExperimentName
    learner: Learner
    contrast: MaskingContrast
    aggregate_metric: Metric
    recall_metric: Metric
    seed_count: RowCount
    aggregate_mean: Effect
    aggregate_ci_low: Effect | None
    aggregate_ci_high: Effect | None
    recall_mean: Effect
    recall_ci_low: Effect | None
    recall_ci_high: Effect | None
    material_gain_threshold: Effect
    sign_disagreement_seeds: RowCount
    gain_missed_seeds: RowCount
    false_reassurance_seeds: RowCount
    opposite_conclusion_seeds: RowCount
    seed_correlation: Correlation | None


class TransferRow(FrozenRecord):
    evidence_class: EvidenceClass
    experiment: ExperimentName
    population: EvaluationPopulation
    scope: TransferScope
    client: ClientIdentifier | None
    family: FamilyName | None
    seed_count: RowCount
    observations: RowCount
    cells: RowCount
    pooling_mean: Effect
    pooling_ci_low: Effect | None
    pooling_ci_high: Effect | None
    hurt_seeds: RowCount
    hurts: bool
    hurts_interval_below_zero: bool
    ctk_mean: Effect
    ctk_ci_low: Effect | None
    ctk_ci_high: Effect | None
    repair_mean: Effect
    repair_ci_low: Effect | None
    repair_ci_high: Effect | None
    new_capability_mean: Effect
    new_capability_ci_low: Effect | None
    new_capability_ci_high: Effect | None
    harm_mean: Effect
    harm_ci_low: Effect | None
    harm_ci_high: Effect | None
    repair_share: Effect | None


class FamilyAssociationRow(FrozenRecord):
    evidence_class: EvidenceClass
    experiment: ExperimentName
    predictor: FamilyPredictor
    outcome_measure: FamilyOutcomeMeasure
    rho: Correlation
    p_value: PValue
    families: RowCount


class FamilyClientRow(EvidenceRow):
    experiment: ExperimentName
    client: ClientIdentifier
    family: FamilyName
    local_recall: Fraction
    absent_recall: Fraction
    peer_recall: Fraction
    hidden_trials_per_seed: NonNegativeFloat


class LargeFamilyRow(FrozenRecord):
    experiment: ExperimentName
    family: FamilyName
    seed_count: SupportCount
    ctk_gain: Effect
    ctk_sd: NonNegativeFloat | None
    local_recall: Fraction
    absent_recall: Fraction
    peer_recall: Fraction
    trials: NonNegativeFloat
    min_trials: RowCount
    novelty: Score | None
    meets_threshold: bool


class LargeSummaryRow(FrozenRecord):
    measure: LargeFamilyMeasure
    assumed_rho: Correlation | None
    value: Score


class ArmSpec(FrozenRecord):
    learner: Learner
    condition: ExposureCondition


class ArmPair(FrozenRecord):
    minuend: ArmSpec
    subtrahend: ArmSpec


class ContrastSpec(FrozenRecord):
    contrast: MaskingContrast
    arms: ArmPair


class MetricPair(FrozenRecord):
    aggregate: Metric
    recall: Metric


class TransferScopeSpec(FrozenRecord):
    scope: TransferScope
    keys: tuple[Column, ...]


class ClientCtkRow(FrozenRecord):
    evidence_class: EvidenceClass
    client: ClientIdentifier
    learner: Learner
    alpha: Alpha
    population: EvaluationPopulation
    local_recall: Fraction
    absent_recall: Fraction
    peer_recall: Fraction
    full_recall: Fraction | None
    total_gain: Effect
    total_ci_low: Effect | None
    total_ci_high: Effect | None
    pooling_gain: Effect
    pooling_ci_low: Effect | None
    pooling_ci_high: Effect | None
    ctk_gain: Effect
    ctk_ci_low: Effect | None
    ctk_ci_high: Effect | None
    ctk_positive_seeds: RowCount
    known_family_recall_local: Fraction | None
    known_family_recall_collaborative: Fraction | None
    known_family_change: Effect | None
    known_family_change_ci_low: Effect | None
    known_family_change_ci_high: Effect | None
    realised_fpr: Fraction | None
    hidden_family_trials_per_seed: MeanTrialCount
    contributing_seeds: RowCount
    eligible_pairs: RowCount
    interval_status: IntervalStatus


class TradeoffRow(EvidenceRow):
    learner: Learner
    comparison: TradeoffComparison
    measure: TradeoffMeasure
    within_tolerance: bool | None


class SynthesisRow(EvidenceRow):
    scope: RobustnessScope
    experiment: ExperimentName
    salt: Salt
    alpha: Alpha
    metric: Metric | None
    learner: Learner
    aggregation: CtkAggregation
    sensitivity: Sensitivity | None
    exceeds_practical_threshold: bool
    ci_excludes_zero: bool | None


class PermutationAuditRow(EvidenceRow):
    experiment: ExperimentName
    alpha: Alpha
    metric: Metric
    learner: Learner
    outcome: PermutationOutcome


class HeadroomRow(EvidenceRow):
    learner: Learner
    metric: Metric
    gate_threshold: Effect
    exceeds_gate_threshold: bool


class AssociationRow(FrozenRecord):
    experiment: ExperimentName
    rho: Correlation
    p_value: PValue
    ci_low: Effect | None
    ci_high: Effect | None
    families: RowCount


class ClusterRow(FrozenRecord):
    experiment: ExperimentName
    seed: NonNegativeRandomSeed
    salt: Salt
    ci_low: Effect
    ci_high: Effect


class PlotAxes(Protocol):
    def bar(self, *args: Any, **kwargs: Any) -> object: ...

    def plot(self, *args: Any, **kwargs: Any) -> object: ...

    def scatter(self, *args: Any, **kwargs: Any) -> object: ...

    def errorbar(self, *args: Any, **kwargs: Any) -> object: ...

    def imshow(self, *args: Any, **kwargs: Any) -> object: ...

    def annotate(self, *args: Any, **kwargs: Any) -> object: ...

    def axhline(self, *args: Any, **kwargs: Any) -> object: ...

    def axvline(self, *args: Any, **kwargs: Any) -> object: ...

    def set_ylim(self, *args: Any, **kwargs: Any) -> object: ...

    def tick_params(self, *args: Any, **kwargs: Any) -> object: ...

    def grid(self, *args: Any, **kwargs: Any) -> object: ...

    def set_xticks(self, *args: Any, **kwargs: Any) -> object: ...

    def set_yticks(self, *args: Any, **kwargs: Any) -> object: ...

    def set_xlabel(self, *args: Any, **kwargs: Any) -> object: ...

    def set_ylabel(self, *args: Any, **kwargs: Any) -> object: ...

    def set_title(self, *args: Any, **kwargs: Any) -> object: ...

    def set_xscale(self, *args: Any, **kwargs: Any) -> object: ...

    def legend(self, *args: Any, **kwargs: Any) -> object: ...


class PlotFigure(Protocol):
    def add_subplot(self, *args: Any, **kwargs: Any) -> PlotAxes: ...

    def suptitle(self, *args: Any, **kwargs: Any) -> object: ...

    def subplots_adjust(self, *args: Any, **kwargs: Any) -> object: ...

    def colorbar(self, *args: Any, **kwargs: Any) -> object: ...

    def savefig(self, *args: Any, **kwargs: Any) -> object: ...


class BarGroup(FrozenRecord):
    contrast: DesignContrast
    label: PlotText


class PlotBand(FrozenRecord):
    mean: Effect | None
    lower: Effect | None
    upper: Effect | None


class ManifestEntry(FrozenRecord):
    name: FileName
    digest: Fingerprint
    evidence_class: EvidenceClass


class ResultsManifest(FrozenRecord):
    mode: ExecutionMode
    files: tuple[ManifestEntry, ...]


class SourceProvenance(FrozenRecord):
    lamda: Fingerprint
    androzoo: Fingerprint


class PartitionReportRecord(FrozenRecord):
    status: PartitionEvidenceStatus
    completed: RowCount
    expected: RowCount
    states: tuple[RunState, ...]
    training_source_status: PartitionSourceStatus = PartitionSourceStatus.NOT_ASSESSED
    inputs: tuple[WorkingSourceFile, ...]
    output_digest: Fingerprint | None


class MatchedProvisionalReport(FrozenRecord):
    status: PartitionEvidenceStatus
    evidence_class: EvidenceClass
    completed: RowCount
    expected: RowCount
    states: tuple[RunState, ...]
    sources_match_current: bool | None
    blocker: Message | None
    inputs: tuple[WorkingSourceFile, ...]
    outputs: tuple[WorkingSourceFile, ...]


class ProvisionalReportManifest(FrozenRecord):
    revision: Message
    sources_clean: Clean
    created_at: datetime
    config: Fingerprint
    source_files: tuple[WorkingSourceFile, ...]
    input_digest: Fingerprint
    output_digest: Fingerprint
    data: DataFingerprints
    environment: EnvironmentRecord
    evidence_class: EvidenceClass
    partition_sensitivity: PartitionReportRecord | None = None
    temporal_reference: PartitionReportRecord | None = None
    matched_replacement: MatchedProvisionalReport | None = None


class EvidenceManifest(FrozenRecord):
    revision: Message
    sources_clean: Clean
    created_at: datetime
    source_files: tuple[WorkingSourceFile, ...]
    inputs: tuple[WorkingSourceFile, ...]
    outputs: tuple[WorkingSourceFile, ...]
    evidence_class: EvidenceClass


class CodeProvenance(FrozenRecord):
    execution_revision: Message
    analysis_revision: Message
    analysis_sources_clean: bool


class ProtocolProvenance(FrozenRecord):
    config: Fingerprint


class PromotionDecision(FrozenRecord):
    state: PromotionState
    blocks: tuple[PromotionBlock, ...]


class EligibilityRule(FrozenRecord):
    peer_min_fit: SupportCount
    federation_min_test: SupportCount
    own_domain_min_test: SupportCount
    target_min_remaining_fit: SupportCount
    target_min_fit: SupportCount


class ExperimentSpec(FrozenRecord):
    modes: tuple[ExecutionMode, ...]
    model_family: ModelFamily
    family_set: FamilySetName
    exposure_mode: ExposureMode
    family_labels: FamilyLabelSource
    grouping: Grouping
    budget: BudgetLevel
    eligibility: EligibilityProfile
    salts: tuple[Salt, ...]
    learners: tuple[Learner, ...]
    conditions: tuple[ExposureCondition, ...]
    dose_sweep: IsDoseSweep
    fairness_grid: IsFairnessGrid
    design: ExperimentDesign = ExperimentDesign.STANDARD
    representation: Representation | None = None
    temporal_features: TemporalFeatureSet = TemporalFeatureSet.PERMISSIONS
    local_heavy_blend_weight: BlendWeight | None = None

    @model_validator(mode=LibraryOption.VALIDATE_AFTER)
    def _temporal_contract(self) -> Self:
        if Learner.RANK_MAX_FEDPROX in self.learners:
            raise ValueError(ErrorMessage.POST_HOC_LEARNER)
        if (Learner.LOCAL_HEAVY_BLEND in self.learners) != (
            self.local_heavy_blend_weight is not None
        ):
            raise ValueError(ErrorMessage.BLEND_WEIGHT_INVALID)
        if Learner.LOCAL_HEAVY_BLEND in self.learners and not {
            Learner.LOCAL,
            Learner.FEDAVG,
            Learner.BLEND,
        } <= set(self.learners):
            raise ValueError(ErrorMessage.BLEND_SPEC_INVALID)
        if {Learner.BLEND, Learner.LOCAL_HEAVY_BLEND} & set(self.learners) and (
            self.fairness_grid
            or self.design
            not in (
                ExperimentDesign.STANDARD,
                ExperimentDesign.REPRESENTATION,
                ExperimentDesign.PARTITION_OUTCOME_INDEPENDENT,
            )
        ):
            raise ValueError(ErrorMessage.BLEND_SPEC_INVALID)
        temporal = self.design in (
            ExperimentDesign.TEMPORAL_PERMISSIONS,
            ExperimentDesign.TEMPORAL_REFERENCE,
        )
        if not temporal and self.temporal_features is not TemporalFeatureSet.PERMISSIONS:
            raise ValueError(ErrorMessage.TEMPORAL_FEATURE_SET_INVALID)
        if not temporal and ExecutionMode.TEMPORAL not in self.modes:
            return self
        if (
            not temporal
            or self.modes != (ExecutionMode.TEMPORAL,)
            or self.family_set is not FamilySetName.TEMPORAL_FIT
            or self.model_family is not ModelFamily.MLP
            or self.exposure_mode is not ExposureMode.HIDE_FROM_TARGET
            or self.family_labels is not FamilyLabelSource.OBSERVED
            or self.grouping is not Grouping.COMPONENT
            or self.budget is not BudgetLevel.PRIMARY
            or self.eligibility is not EligibilityProfile.PRIMARY
            or self.representation is not None
            or (self.design is ExperimentDesign.TEMPORAL_REFERENCE and self.salts != (0,))
            or self.dose_sweep
            or self.fairness_grid
            or set(self.learners) != {Learner.LOCAL, Learner.CENTRAL, Learner.FEDAVG}
            or len(self.learners) != len(set(self.learners))
            or set(self.conditions)
            != {
                ExposureCondition.PEER_PRESENT,
                ExposureCondition.FAMILY_ABSENT_EVERYWHERE,
                ExposureCondition.FULL_EXPOSURE,
            }
            or len(self.conditions) != len(set(self.conditions))
        ):
            raise ValueError(ErrorMessage.TEMPORAL_SPEC_INVALID)
        return self

    @property
    def partition_selection(self) -> PartitionSelection:
        if self.design is ExperimentDesign.PARTITION_OUTCOME_INDEPENDENT:
            return PartitionSelection.FIRST_CANDIDATE
        if self.design is ExperimentDesign.TEMPORAL_PERMISSIONS:
            return PartitionSelection.TEMPORAL_PERMISSIONS
        if self.design is ExperimentDesign.TEMPORAL_REFERENCE:
            return PartitionSelection.TEMPORAL_REFERENCE
        return PartitionSelection.ELIGIBILITY_MAXIMUM


class BlendComponents(FrozenRecord):
    local: dict[ClientIdentifier, Scorer]
    shared: dict[ClientIdentifier, Scorer]
    weight: BlendWeight


class ArmResult(FrozenRecord):
    scores: dict[ClientIdentifier, FloatArray]
    scorers: dict[ClientIdentifier, Scorer]
    blend_components: BlendComponents | None = None


class PairTables(FrozenRecord):
    controlled: PairsTable
    natural: PairsTable


class SourceScan(FrozenRecord):
    fingerprint: SourceFingerprint
    inventory: SourceInventory


class PlannedTargets(FrozenRecord):
    status: RunStatus
    targets: tuple[TargetPair, ...]


class ExposureSetting(FrozenRecord):
    condition: ExposureCondition
    dose: DoseRequest


Overwrite = bool
Reused = bool
SpreadVector = FloatArray
SeedCountVector = FloatArray
ExperimentScope = tuple[ExperimentName, ...] | None
RunPlan = tuple[RunKey, ...]
ReportStages = tuple[ReportStage, ...]
ResultNames = list[EntryName]
RepresentationsNeeded = bool
NeedsMcndroidData = bool
IncludeDesigns = bool
FixedPermissionsAudit = bool
SnapshotVerify = bool
AllowPythonCache = bool
ProvisionalCampaign = bool
CampaignResume = bool
SourceStable = bool
PreflightOnly = bool
Reusable = bool
Stale = bool
Passed = bool
IncludeAllDose = bool
IncludeShares = bool
Records = Sequence[FrozenRecord]
LabelValues = Sequence[StrEnum | FamilyName]
Predicate = pl.Expr
FamilyMasks = dict[FamilyName, BoolArray]
ClientPools = dict[ClientIdentifier, IntArray]
ClientScorers = dict[ClientIdentifier, Scorer]
PopulationMasks = dict[EvaluationPopulation, BoolArray]
DescriptorValues = dict[NoveltyDescriptor, Score]
FamilySets = dict[FamilySetName, tuple[FamilyName, ...]]


class LargeFamilySelection(FrozenRecord):
    table: LargeSelectionTable
    sets: FamilySets


DoseCaps = dict[FamilyName, SupportCount]
DoseTargets = dict[FamilyName, ClientIdentifier]
ExcludedFamilies = dict[ClientIdentifier, tuple[FamilyName, ...]]
TrainingSizes = dict[ClientIdentifier, set[RowCount]]
TrainingByArm = dict[ArmKey, TrainingRows]
ResultsByArm = dict[ArmKey, ArmResult]
AssociationMap = dict[ExperimentName, NoveltyAssociation | None]
ReportTables = dict[ReportTable, pl.DataFrame]
FrameLists = dict[Artifact, list[pl.DataFrame]]
HitVectors = dict[ExposureCondition, list[IntArray]]
EligibilityRules = dict[EligibilityProfile, EligibilityRule]
BudgetRows = dict[BudgetLevel, RowCount]
ExperimentSpecs = dict[ExperimentName, ExperimentSpec]


LogValue = str | int | float | bool | None
LogFields = dict[LogField, LogValue]


class FrozenHyperparameters(FrozenRecord):
    local_epochs: TuningValue
    finetune_epochs: TuningValue
    fedprox_mu: TuningValue


DesignTable = pl.DataFrame
SeedRecallTable = pl.DataFrame
PlaceboTable = pl.DataFrame
ClientRowCounts = dict[ClientIdentifier, RowCount]
FamilyFitRows = dict[FamilyName, dict[ClientIdentifier, IntArray]]
FamilyRows = dict[FamilyName, IntArray]
LevelRows = dict[SupportCount, TrainingRows]
ClientPieces = dict[ClientIdentifier, list[IntArray]]
MalwareRowsTable = pl.DataFrame
FamilyRowTotals = dict[FamilyName, RowCount]
FamilyCentroids = dict[FamilyName, Prevalence]


class AggregationRule(FrozenRecord):
    rule: Aggregation
    trim_per_side: SupportCount


class DoseDraw(FrozenRecord):
    pooled: FamilyRows
    owners: FamilyRows
    replacement_order: TrainingRows


class PlaceboChoice(FrozenRecord):
    client: ClientIdentifier
    family: FamilyName
    placebo: FamilyName
    counts: ClientRowCounts
    allocated: ClientRowCounts
    reallocated: RowCount
    hidden_peer_fit: RowCount
    placebo_peer_fit: RowCount


class PlaceboOption(FrozenRecord):
    distance: SupportCount
    family: FamilyName
    peer_fit: RowCount


class PlaceboPairRow(FrozenRecord):
    client: ClientIdentifier
    family: FamilyName
    placebo_family: FamilyName
    need: RowCount
    reallocated: RowCount
    hidden_peer_fit: RowCount
    placebo_peer_fit: RowCount
    centroid_distance: Score
    nearest_known_distance: Score | None
    placebo_rank: Rank | None
    known_families: RowCount


class Relatedness(FrozenRecord):
    centroid_distance: Score
    nearest_known_distance: Score | None
    placebo_rank: Rank | None
    known_families: RowCount


class DesignSetting(FrozenRecord):
    condition: ExposureCondition
    dose: DoseRequest
    aggregation: Aggregation | None
    rows: TrainingRows


class ArmSelector(FrozenRecord):
    condition: ExposureCondition
    dose: DoseRequest
    aggregation: Aggregation | None


class SelectorPair(FrozenRecord):
    minuend: ArmSelector
    subtrahend: ArmSelector


class EffectCell(FrozenRecord):
    scope: FamilySetScope
    population: EvaluationPopulation
    alpha: Alpha


class DesignEffectRow(FrozenRecord):
    contrast_family: DesignContrastFamily
    scope: FamilySetScope
    learner: Learner
    population: EvaluationPopulation
    alpha: Alpha
    contrast: DesignContrast
    level: DoseRequest
    seed_count: RowCount
    mean: Effect
    median: Effect
    positive_seeds: RowCount
    ci_low: Effect | None
    ci_high: Effect | None
    alternative: SignTail
    null_reference: Effect
    p_value: PValue
    p_holm: PValue | None
    margin: Effect


HolmKey = tuple[
    DesignContrastFamily,
    FamilySetScope,
    Learner,
    EvaluationPopulation,
    Alpha,
    DesignContrast,
]
HolmIndex = dict[HolmKey, list[RowCount]]
ScopeExperiments = dict[FamilySetScope, tuple[ExperimentName, ...]]


class ContrastHeader(FrozenRecord):
    contrast_family: DesignContrastFamily
    learner: Learner
    contrast: DesignContrast
    level: DoseRequest
    tail: SignTail
    reference: Effect


class ContrastEffects(FrozenRecord):
    seeds: DesignTable
    rows: tuple[DesignEffectRow, ...]


class ConsistencyRow(FrozenRecord):
    experiment: ExperimentName
    measure: ConsistencyMeasure
    level: DoseRequest
    checked: RowCount
    mismatched: RowCount
    rows: RowCount


class RecallArm(FrozenRecord):
    learner: Learner
    condition: ExposureCondition


RepresentationOf = dict[ExperimentName, Representation]
RepresentationTable = pl.DataFrame
PlannedTargetsBySeed = dict[RandomSeed, tuple[TargetPair, ...]]


class RepresentationEffectRow(FrozenRecord):
    measure: RepresentationMeasure
    representation: Representation
    group: RepresentationGroup
    family: FamilyName | None
    population: EvaluationPopulation
    alpha: Alpha
    seed_count: RowCount
    mean_level: Effect
    mean_baseline: Effect
    mean: Effect
    median: Effect
    positive_seeds: RowCount
    ci_low: Effect | None
    ci_high: Effect | None
    p_value: PValue
    p_margin: PValue
    p_holm: PValue | None
    margin: Effect


class RepresentationLevelRow(FrozenRecord):
    measure: RepresentationMeasure
    representation: Representation
    group: RepresentationGroup
    family: FamilyName | None
    population: EvaluationPopulation
    alpha: Alpha
    seed_count: RowCount
    mean: Effect
    ci_low: Effect | None
    ci_high: Effect | None


class RepresentationTables(FrozenRecord):
    seeds: RepresentationTable
    effects: tuple[RepresentationEffectRow, ...]
    levels: tuple[RepresentationLevelRow, ...]


StabilitySeedTable = pl.DataFrame
EligibilityStabilityTable = pl.DataFrame
SeedPairsTables = dict[RandomSeed, PairsTable]


class LargeStabilityRow(FrozenRecord):
    family: FamilyName
    family_set: FamilySetName
    rank: Rank
    seed_count: SupportCount
    eligible_seeds: SupportCount
    eligible_seed_fraction: Fraction
    eligible_in_every_seed: bool
    measured_seeds: SupportCount
    min_eligible_pairs: SupportCount
    mean_eligible_pairs: NonNegativeFloat
    max_eligible_pairs: SupportCount
    min_eligible_target_test_rows: RowCount
    mean_eligible_target_test_rows: NonNegativeFloat


AssociationMeasures = tuple[
    LargeFamilyMeasure,
    LargeFamilyMeasure,
    LargeFamilyMeasure,
    LargeFamilyMeasure,
    LargeFamilyMeasure,
]


DiagnosticTable = pl.DataFrame
DiagnosticCell = (
    str | bytes | int | float | Decimal | bool | date | datetime | time | timedelta | None
)
DiagnosticColumnName = NewType("DiagnosticColumnName", str)
DiagnosticKey = Column | DiagnosticColumn | DiagnosticColumnName
DiagnosticRow = dict[DiagnosticKey, DiagnosticCell]
DiagnosticRows = list[DiagnosticRow]


class DiagnosticInterval(FrozenRecord):
    low: Effect | None
    high: Effect | None


class DiagnosticSummary(FrozenRecord):
    count: RowCount
    mean: Effect | None
    median: Effect | None
    positive_count: RowCount
    low: Effect | None
    high: Effect | None


DiagnosticVector = FloatArray
DiagnosticMatrix = FloatArray
ScoreFiles = dict[ArmLabel, pl.DataFrame]
FitParameters = tuple[Effect, ...]
StudyCache = dict[PartitionKey, StudyTable]
StratumTables = dict[ReallocationStratum, pl.DataFrame]
RepresentationSeedMap = dict[Representation, set[RandomSeed]]


class ScopedExperiments(FrozenRecord):
    scope: FamilySetScope
    experiments: tuple[ExperimentName, ...]


class SensitivitySubset(FrozenRecord):
    scenario: FprSensitivityScenario
    omitted_seed: RandomSeed | None
    selected: BoolArray


class ControlStratum(FrozenRecord):
    scoped: ScopedExperiments
    population: EvaluationPopulation
    alpha: Alpha


class DoseFit(FrozenRecord):
    parameters: FitParameters
    predicted: DiagnosticVector


class ScoredRun(FrozenRecord):
    representation: Representation
    seed: NonNegativeRandomSeed
    targets: tuple[TargetPair, ...]
    study: StudyTable
    thresholds: OperatingTable
    families: FamilyCountsTable
    operating: OperatingTable
    scores: ScoreFiles


class RepresentationDiagnostics(FrozenRecord):
    targets: DiagnosticTable
    health: DiagnosticTable
    effects: DiagnosticTable
    sensitivity: DiagnosticTable


class InfluenceTables(FrozenRecord):
    families: DiagnosticTable
    summary: DiagnosticTable


class DoseDiagnostics(FrozenRecord):
    curve: DiagnosticTable
    increments: DiagnosticTable
    family_curves: DiagnosticTable
    family_summary: DiagnosticTable
    associations: DiagnosticTable
    client_curves: DiagnosticTable
    model_fits: DiagnosticTable
    heterogeneity: DiagnosticTable


class ControlDiagnostics(FrozenRecord):
    strata: DiagnosticTable
    clients: DiagnosticTable
    reallocation: DiagnosticTable
    slopes: DiagnosticTable
    associations: DiagnosticTable
    placebo_pairs: DiagnosticTable
    families: DiagnosticTable
    support_levels: DiagnosticTable
    support: DiagnosticTable


class SynthesisDiagnostics(FrozenRecord):
    cells: DiagnosticTable
    taxonomy: DiagnosticTable
    family_ctk: DiagnosticTable
    large_family_ctk: DiagnosticTable
    large_taxonomy: DiagnosticTable
    rank_concordance: DiagnosticTable
    large_associations: DiagnosticTable


class RunConfigFingerprint(FrozenRecord):
    experiment: ExperimentName
    fingerprint: Fingerprint


class StudyProvenance(FrozenRecord):
    name: StudyName
    mode: ExecutionMode
    seeds: tuple[NonNegativeRandomSeed, ...]
    evidence_class: EvidenceClass
    config_fingerprint: Fingerprint
    run_fingerprints: tuple[RunConfigFingerprint, ...]
    data: DataFingerprints
    code: CodeProvenance
    artifacts: tuple[ManifestEntry, ...]


class StudyRegistry(FrozenRecord):
    studies: tuple[StudyProvenance, ...]


class StudyRequest(FrozenRecord):
    study: StudyName
    mode: ExecutionMode
    experiments: tuple[ExperimentName, ...]
    evidence_class: EvidenceClass
    code: CodeProvenance
    artifacts: tuple[ManifestEntry, ...]


class PromotedOutput(FrozenRecord):
    artifact: Artifact
    evidence_class: EvidenceClass


class DesignPromotion(FrozenRecord):
    study: StudyName
    experiments: tuple[ExperimentName, ...]
    index_artifact: Artifact
    artifacts: tuple[Artifact, ...] = ()
    outputs: tuple[PromotedOutput, ...] = ()
    code_file: ResultsFile
    evidence_class: EvidenceClass = EvidenceClass.PROSPECTIVE_STUDY


ArtifactOutputs = tuple[tuple[Artifact, pl.DataFrame], ...]
DiagnosticOutputs = tuple[tuple[Artifact, pl.DataFrame, EvidenceClass], ...]


class CampaignFiles(NamedTuple):
    journal: File
    schedule: File


class LaunchState(NamedTuple):
    source_hashes: SourceHashes
    revision: Message
    snapshot_digest: Fingerprint | None
    resume: CampaignResume


class CampaignAttempt(NamedTuple):
    outcome: CampaignEvent
    source_stable: SourceStable
