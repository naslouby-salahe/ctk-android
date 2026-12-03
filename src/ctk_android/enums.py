from enum import Enum, IntEnum, StrEnum
from typing import Final


class DatasetName(StrEnum):
    LAMDA = "lamda"
    ANDROZOO = "androzoo"
    MCNDROID = "mcndroid"


class ClientId(StrEnum):
    PLAY_EARLY = "play-early"
    PLAY_LATE = "play-late"
    ANZHI = "anzhi"
    APPCHINA = "appchina"


class TemporalClientId(StrEnum):
    GOOGLE_PLAY = "play.google.com"


class Market(StrEnum):
    GOOGLE_PLAY = "play.google.com"
    ANZHI = "anzhi"
    APPCHINA = "appchina"


class SplitRole(StrEnum):
    FIT = "fit"
    CALIBRATION = "calibration"
    TEST = "test"


class TemporalRole(StrEnum):
    QUARANTINE = "quarantine"


class TemporalLayout(StrEnum):
    ORIGINAL = "original-four"
    MARKET = "merged-markets"
    SUBSET = "eligible-market-subset"
    INFEASIBLE = "infeasible"


class TemporalReferenceMethod(StrEnum):
    GROUP_RANDOMIZED_MATCHED_PROPORTIONS = "group-randomized-matched-proportions"
    GROUP_RANDOMIZED_CONFIGURED_PROPORTIONS = "group-randomized-configured-proportions"


class TemporalPermission(StrEnum):
    INTERNET = "RequestedPermissionList_android.permission.INTERNET"
    READ_PHONE_STATE = "RequestedPermissionList_android.permission.READ_PHONE_STATE"
    ACCESS_NETWORK_STATE = "RequestedPermissionList_android.permission.ACCESS_NETWORK_STATE"
    WRITE_EXTERNAL_STORAGE = "RequestedPermissionList_android.permission.WRITE_EXTERNAL_STORAGE"
    READ_SMS = "RequestedPermissionList_android.permission.READ_SMS"
    ACCESS_WIFI_STATE = "RequestedPermissionList_android.permission.ACCESS_WIFI_STATE"
    RECEIVE_BOOT_COMPLETED = "RequestedPermissionList_android.permission.RECEIVE_BOOT_COMPLETED"
    WRITE_SMS = "RequestedPermissionList_android.permission.WRITE_SMS"
    SEND_SMS = "RequestedPermissionList_android.permission.SEND_SMS"
    RECEIVE_SMS = "RequestedPermissionList_android.permission.RECEIVE_SMS"


class TemporalFeatureSet(StrEnum):
    PERMISSIONS = "permissions"
    STATIC_WIDE = "static-wide"


class ExecutionMode(StrEnum):
    SMOKE = "smoke"
    DEVELOPMENT = "development"
    CONFIRMATORY = "confirmatory"
    PERMUTATION_CONTROL = "permutation-control"
    DESIGN_STUDIES = "design-studies"
    TEMPORAL = "temporal"


class ExecutionRevisionLabel(StrEnum):
    NOT_RECORDED = "not-recorded"
    MULTIPLE = "multiple-recorded-revisions"


class ExperimentName(StrEnum):
    END_TO_END = "end-to-end"
    BASELINE_FAIRNESS = "baseline-fairness"
    CONTROLLED_EXPOSURE = "controlled-exposure"
    PEER_DOSE_RESPONSE = "peer-dose-response"
    NATURAL_SCARCITY = "natural-scarcity"
    FAMILY_PERMUTATION_CONTROL = "family-permutation-control"
    LARGE_FAMILY_SET_1 = "large-family-set-1"
    LARGE_FAMILY_SET_2 = "large-family-set-2"
    LARGE_FAMILY_SET_3 = "large-family-set-3"
    LARGE_FAMILY_SET_4 = "large-family-set-4"
    EXACT_EFFECTIVE_DOSE_PRIMARY = "exact-effective-dose-primary"
    EXACT_EFFECTIVE_DOSE_REPLICATION = "exact-effective-dose-replication"
    MATCHED_REPLACEMENT_PRIMARY = "matched-replacement-primary"
    MATCHED_REPLACEMENT_REPLICATION = "matched-replacement-replication"
    TEMPORAL_PERMISSIONS = "temporal-permissions"
    TEMPORAL_REFERENCE = "temporal-reference"
    PLACEBO_ROBUST_PRIMARY = "placebo-robust-primary"
    PLACEBO_ROBUST_REPLICATION = "placebo-robust-replication"
    REPRESENTATION_LAMDA_STATIC = "representation-lamda-static"
    REPRESENTATION_MCNDROID_STATIC = "representation-mcndroid-static"
    REPRESENTATION_CALL_GRAPH = "representation-call-graph"
    REPRESENTATION_REPORT_JSON = "representation-report-json"
    REPLICATION_FAMILY_SET = "replication-family-set"
    MODEL_FAMILY_REPLICATION_LINEAR = "model-family-replication-linear"
    MODEL_FAMILY_REPLICATION_TREES = "model-family-replication-trees"
    TRAINING_SUPPORT_SENSITIVITY = "training-support-sensitivity"
    PARTITION_SALT_SENSITIVITY = "partition-salt-sensitivity"
    PARTITION_OUTCOME_INDEPENDENT = "partition-outcome-independent"
    LOCAL_HEAVY_BLEND = "local-heavy-blend"
    FOCAL_FAMILY_ABSENCE = "focal-family-absence"
    FAMILY_SUPPORT_SENSITIVITY_LOW = "family-support-sensitivity-low"
    FAMILY_SUPPORT_SENSITIVITY_HIGH = "family-support-sensitivity-high"
    PACKAGE_ONLY_GROUPING = "package-only-grouping"
    TEMPORAL_WIDE = "temporal-wide"
    TEMPORAL_WIDE_REFERENCE = "temporal-wide-reference"


class EligibilityProfile(StrEnum):
    PRIMARY = "primary"
    LOW = "low"
    HIGH = "high"
    SMOKE = "smoke"
    DOSE = "dose"


class BudgetLevel(StrEnum):
    PRIMARY = "primary"
    LOW = "low"
    SMOKE = "smoke"


class ModelFamily(StrEnum):
    MLP = "mlp"
    LINEAR = "linear"
    GRADIENT_BOOSTED_TREES = "gradient-boosted-trees"


class ModelCheckpointField(StrEnum):
    FORMAT = "format"
    SCORERS = "scorers"
    BLEND_COMPONENTS = "blend_components"


class ModelCheckpointFormat(StrEnum):
    SCORERS = "scorers"


class BlendComponentPolicy(StrEnum):
    CONDITION_SPECIFIC = "condition-specific-local-and-shared"


class Learner(StrEnum):
    LOCAL = "local"
    CENTRAL = "central"
    FEDAVG = "fedavg"
    FEDPROX = "fedprox"
    FEDAVG_FINETUNE = "fedavg-finetune"
    BLEND = "blend"
    LOCAL_HEAVY_BLEND = "local-heavy-blend"
    RANK_MAX_FEDPROX = "rank-max-fedprox"


class ExposureCondition(StrEnum):
    PEER_PRESENT = "peer-present"
    FAMILY_ABSENT_EVERYWHERE = "family-absent-everywhere"
    FULL_EXPOSURE = "full-exposure"
    PLACEBO = "placebo"
    EXACT_DOSE = "exact-dose"
    FOCAL_FAMILY_ABSENT = "focal-family-absent"


class ExperimentDesign(StrEnum):
    STANDARD = "standard"
    EXACT_DOSE = "exact-dose"
    PLACEBO_ROBUST = "placebo-robust"
    MATCHED_REPLACEMENT = "matched-replacement"
    TEMPORAL_PERMISSIONS = "temporal-permissions"
    TEMPORAL_REFERENCE = "temporal-reference"
    PARTITION_OUTCOME_INDEPENDENT = "partition-outcome-independent"
    REPRESENTATION = "representation"
    FOCAL_ABSENCE = "focal-absence"


class Representation(StrEnum):
    LAMDA_STATIC = "lamda-static"
    MCNDROID_STATIC = "mcndroid-static"
    CALL_GRAPH = "call-graph"
    REPORT_JSON = "report-json"


class RepresentationGroup(StrEnum):
    PRIORITY_MACRO = "priority-macro"
    CONTRAST_MACRO = "contrast-macro"
    FAMILY = "family"


class RepresentationMeasure(StrEnum):
    FULL_EXPOSURE_RECALL = "central-full-exposure-recall"
    CTK = "fedavg-ctk"


class DrawStream(IntEnum):
    DOSE = 991
    PLACEBO = 992
    LARGE_FAMILY_PERMUTATION = 993
    TEMPORAL_CLIENT_ORDER = 994


class Aggregation(IntEnum):
    TRIMMED_MEAN = 1
    COORDINATE_MEDIAN = 2


class ExposureMode(StrEnum):
    HIDE_FROM_TARGET = "hide-from-target"
    NATURAL = "natural"


class FamilySetName(StrEnum):
    PRIMARY = "primary"
    REPLICATION = "replication"
    TEMPORAL_FIT = "temporal-fit-selected"
    LARGE_1 = "large-1"
    LARGE_2 = "large-2"
    LARGE_3 = "large-3"
    LARGE_4 = "large-4"


class FamilyLabelSource(StrEnum):
    OBSERVED = "observed"
    PERMUTED = "permuted"


class Grouping(StrEnum):
    COMPONENT = "component"
    PACKAGE_ONLY = "package-only"


class PartitionSelection(StrEnum):
    ELIGIBILITY_MAXIMUM = "eligibility-maximum"
    FIRST_CANDIDATE = "first-candidate"
    TEMPORAL_PERMISSIONS = "temporal-permissions"
    TEMPORAL_REFERENCE = "temporal-reference"


class EvaluationPopulation(StrEnum):
    OWN_DOMAIN = "own-domain"
    FEDERATION_WIDE = "federation-wide"
    KNOWN_FAMILY = "known-family"
    BENIGN = "benign"


class EligibilityReason(StrEnum):
    ELIGIBLE = "eligible"
    EMPTY_LABEL = "empty-label"
    UNKNOWN_LABEL = "unknown-label"
    SINGLETON_LABEL = "singleton-label"
    NOT_IN_FAMILY_SET = "not-in-family-set"


class RunStatus(StrEnum):
    COMPLETED = "completed"
    FAILED_VALIDATION = "failed-validation"
    INFEASIBLE = "infeasible"
    INCOMPLETE = "incomplete"
    STALE = "stale"


class CampaignRunStatus(StrEnum):
    STARTED = "started"
    COMPLETED = "completed"
    FAILED = "failed"
    INFEASIBLE = "infeasible"
    INCOMPLETE = "incomplete"
    INTERRUPTED = "interrupted"
    STALE = "stale"
    BUSY = "busy"
    QUARANTINED = "quarantined"


class CampaignOrdering(StrEnum):
    WORK_HEURISTIC = "arms-times-budget-times-training-iterations"


class CampaignEventField(StrEnum):
    STATUS = "status"
    OCCURRED_AT = "occurred_at"
    DETAIL = "detail"
    REUSED = "reused"


class CompletionState(StrEnum):
    COMPLETE = "complete"
    INCOMPLETE = "incomplete"
    ATTENTION = "attention"


class FailureReason(StrEnum):
    SCHEMA_MISMATCH = "schema-mismatch"
    NO_ELIGIBLE_TARGETS = "no-eligible-targets"
    INSUFFICIENT_CALIBRATION = "insufficient-calibration"
    NOT_APPLICABLE_MODEL_FAMILY = "not-applicable-model-family"
    NO_COMPLETED_RUNS = "no-completed-runs"
    EVIDENCE_BLOCKED = "evidence-blocked"
    SOURCE_STATE = "source-state"
    RUN_BUSY = "run-busy"


class ValidationCheck(StrEnum):
    REFERENCE_POPULATION = "reference-matched-population"
    REFERENCE_GROUP_ISOLATION = "reference-identity-isolation"
    REFERENCE_FEATURES = "reference-matched-features"
    REFERENCE_SUPPORT = "reference-fixed-target-support"
    TEMPORAL_CLIENT_SUPPORT = "temporal-client-support"
    TEMPORAL_FAMILY_COUNT = "temporal-family-count"
    TEMPORAL_BUDGET = "temporal-absence-budget"
    TEMPORAL_TEST_COVERAGE = "temporal-test-coverage"
    TEMPORAL_OWN_TEST_COVERAGE = "temporal-own-test-coverage"
    TEMPORAL_FEATURE_PROVENANCE = "temporal-feature-provenance"
    TEMPORAL_FIXED_FEATURES = "temporal-fixed-permission-features"
    TEMPORAL_CHRONOLOGY = "temporal-chronology"
    TEMPORAL_IDENTITY_ISOLATION = "temporal-identity-isolation"
    TEMPORAL_ROW_ALIGNMENT = "temporal-row-alignment"
    FEATURE_CONTRACT = "feature-contract"
    SHA_UNIQUENESS = "sha-uniqueness"
    LABEL_RULE = "label-rule"
    LINKAGE_COMPLETE = "linkage-complete"
    CLIENTS_COMPLETE = "clients-complete"
    FAMILY_SETS_DISJOINT = "family-sets-disjoint"
    PARTITION_SHA_DISJOINT = "partition-sha-disjoint"
    PARTITION_COMPONENT_DISJOINT = "partition-component-disjoint"
    PARTITION_FEATURE_DISJOINT = "partition-feature-disjoint"
    HIDDEN_FAMILY_ABSENT_FROM_TARGET = "hidden-family-absent-from-target"
    PEER_FAMILY_PRESENT = "peer-family-present"
    FAMILY_ABSENT_EVERYWHERE = "family-absent-everywhere"
    HIDDEN_ROWS_IN_TEST_ONLY = "hidden-rows-in-test-only"
    SAMPLE_SIZE_MATCHED = "sample-size-matched"
    BLEND_COMPONENT_ROWS = "blend-component-rows-match-condition"
    TRAINING_EXCLUDES_TEST = "training-excludes-test"
    THRESHOLD_FROM_BENIGN_CALIBRATION = "threshold-from-benign-calibration"
    OPERATING_POINT_REALISED = "operating-point-realised"
    EXACT_DOSE_REALISED = "exact-dose-realised-at-peers"
    EXACT_DOSE_TARGET_ZERO = "exact-dose-zero-at-target"
    DOSE_ZERO_IS_ABSENT = "dose-zero-rows-equal-absent-rows"
    REPLACEMENT_COMPOSITION_MATCHED = "replacement-client-class-and-budget-matched"
    PLACEBO_COUNTS_MATCHED = "placebo-counts-match-hidden-family"
    PLACEBO_FAMILY_VALID = "placebo-family-unhidden-and-unique"
    PLACEBO_HIDDEN_ABSENT = "placebo-arm-hidden-family-absent"
    FOCAL_FAMILY_REMOVED = "focal-arm-family-absent-from-every-client"
    FOCAL_OTHER_ROWS_KEPT = "focal-arm-keeps-peer-present-rows-elsewhere"
    REPRESENTATION_ROWS_ALIGNED = "representation-rows-aligned-by-sha256"
    RESULTS_DIGESTS_MATCH = "results-digests-match"
    RESULTS_NO_STRAY_FILES = "results-files-all-in-a-manifest"
    RESULTS_STUDIES_RECORDED = "results-every-study-recorded"
    RESULTS_CONFIRMATORY_COMPLETE = "results-confirmatory-evidence-complete"
    RESULTS_SOURCES_CLEAN = "results-analysis-sources-clean"


class OperatingPointStatus(StrEnum):
    VALID = "valid"
    INSUFFICIENT_EVIDENCE = "insufficient-evidence"


class Metric(StrEnum):
    OWN_DOMAIN_UNSEEN_RECALL = "own-domain-unseen-recall"
    FEDERATION_UNSEEN_RECALL = "federation-unseen-recall"
    FAMILY_MACRO_UNSEEN_RECALL = "family-macro-unseen-recall"
    KNOWN_FAMILY_RECALL = "known-family-recall"
    REALISED_FPR = "realised-fpr"
    AUROC = "auroc"
    AUPRC = "auprc"
    WORST_CLIENT_UNSEEN_RECALL = "worst-client-unseen-recall"
    WORST_CLIENT_FNR = "worst-client-fnr"
    WORST_CLIENT_FPR = "worst-client-fpr"
    CLIENT_RECALL_DISPERSION = "client-recall-dispersion"
    FAMILY_RECALL_DISPERSION = "family-recall-dispersion"
    FPR_DISPERSION = "fpr-dispersion"
    MICRO_UNSEEN_RECALL = "micro-unseen-recall"
    CALIBRATION_AUROC = "calibration-auroc"
    OVERALL_MALWARE_RECALL = "overall-malware-recall"
    WORST_CLIENT_OVERALL_RECALL = "worst-client-overall-recall"
    MICRO_OVERALL_RECALL = "micro-overall-recall"


class ContrastFamily(StrEnum):
    PRIMARY = "primary"
    REFERENCE = "reference"
    EXPLORATORY = "exploratory"


class NoveltyDescriptor(StrEnum):
    CENTROID_DISTANCE_TO_KNOWN_MALWARE = "centroid-distance-to-known-malware"
    NEAREST_KNOWN_FAMILY_DISTANCE = "nearest-known-family-distance"
    MAX_JACCARD_TO_KNOWN_FAMILY = "max-jaccard-to-known-family"
    FRACTION_ACTIVE_FEATURES_KNOWN = "fraction-active-features-known"
    DISTANCE_TO_BENIGN_CENTROID = "distance-to-benign-centroid"


class Stage(StrEnum):
    SOURCE_AUDIT = "source-audit"
    JOINED = "joined"
    IDENTITY = "identity"
    CLIENTS = "clients"
    FAMILIES = "families"
    PARTITIONS = "partitions"
    RUNS = "runs"
    REPRESENTATION = "representation"
    TEMPORAL_WIDE = "temporal-wide"


class ConfigFile(StrEnum):
    PROJECT = "project.yaml"
    DATA = "data.yaml"
    EXPERIMENTS = "experiments.yaml"
    STATISTICS = "statistics.yaml"


class LamdaColumn(StrEnum):
    HASH = "hash"
    LABEL = "label"
    FAMILY = "family"
    VT_COUNT = "vt_count"
    YEAR_MONTH = "year_month"


class McNdroidDirectory(StrEnum):
    STATIC = "data_feature"
    REPORT_JSON = "json_feature"
    CALL_GRAPH = "gml_feature"
    PROCESSED = "processed_data"
    BASELINE_YEAR = "init_2013"


class McNdroidSplit(StrEnum):
    TRAIN = "train"
    TEST = "test"


class McNdroidFile(StrEnum):
    SPARSE_MATRIX = "{split}_X.npz"
    SPARSE_META = "{split}_meta.npz"
    GRAPH_MATRIX = "{split}_X_y.npz"


class McNdroidKey(StrEnum):
    HASH = "hash"
    HASHES = "hashes"
    DATA = "data"
    INDICES = "indices"
    INDPTR = "indptr"
    SHAPE = "shape"
    GRAPH_X = "X"


class AndroZooColumn(StrEnum):
    SHA256 = "sha256"
    PACKAGE = "pkg_name"
    MARKETS = "markets"
    VT_DETECTION = "vt_detection"


class Artifact(StrEnum):
    RUN_LOCK = ".run.lock"
    TRAINING_LOCK = ".training.lock"
    CAMPAIGN_JOURNAL = "campaign-events.jsonl"
    CAMPAIGN_SCHEDULE = "campaign-schedule.json"
    PREPROCESSING_SNAPSHOT = "preprocessing-snapshot.json"
    RECOVERY_RECORD = "recovery.json"
    CLIENT_CTK = "client-ctk-analysis.parquet"
    OVERLAP = "overlap.parquet"
    OVERLAP_MANIFEST = "overlap-manifest.json"
    LAMDA_STATIC_FEATURES = "features-lamda-static.npy"
    MCNDROID_STATIC_FEATURES = "features-mcndroid-static.npy"
    GRAPH_DATA = "graph-data.npy"
    GRAPH_INDICES = "graph-indices.npy"
    GRAPH_INDPTR = "graph-indptr.npy"
    JSON_DATA = "json-data.npy"
    JSON_INDICES = "json-indices.npy"
    JSON_INDPTR = "json-indptr.npy"
    TEMPORAL_WIDE_DATA = "wide-data.npy"
    TEMPORAL_WIDE_INDICES = "wide-indices.npy"
    TEMPORAL_WIDE_INDPTR = "wide-indptr.npy"
    TEMPORAL_WIDE_MANIFEST = "wide-manifest.json"
    REPRESENTATION_RUN_INDEX = "representation-run-index.parquet"
    REPRESENTATION_SEED_EFFECTS = "representation-seed-effects.parquet"
    REPRESENTATION_EFFECTS = "representation-effects.parquet"
    REPRESENTATION_LEVELS = "representation-levels.parquet"
    REPRESENTATION_ELIGIBILITY = "representation-eligibility.parquet"
    LARGE_CONTROLLED_PAIRS = "large-family-controlled-pairs.parquet"
    LARGE_NATURAL_PAIRS = "large-family-natural-pairs.parquet"
    LARGE_SELECTION = "large-family-selection.parquet"
    LARGE_PROVENANCE = "large-family-provenance.json"
    LARGE_FAMILY_CTK = "large-family-ctk.parquet"
    LARGE_FAMILY_SEED_CTK = "large-family-seed-ctk.parquet"
    LARGE_FAMILY_SUMMARY = "large-family-summary.parquet"
    PLACEBO_PAIRS = "placebo-pairs.parquet"
    REPLACEMENT_DIAGNOSTICS = "replacement-composition.parquet"
    TEMPORAL_FAMILIES = "temporal-families.parquet"
    TEMPORAL_FEATURES = "temporal-permission-features.parquet"
    TEMPORAL_REFERENCE_CLIENTS = "temporal-reference-clients.parquet"
    TEMPORAL_REFERENCE_TARGETS = "temporal-reference-targets.parquet"
    TEMPORAL_REFERENCE_ROLES = "temporal-reference-roles.parquet"
    TEMPORAL_SOURCE_ROLES = "temporal-source-roles.parquet"
    TEMPORAL_CLIENT_METRICS = "temporal-client-metrics.parquet"
    TEMPORAL_FAMILY_METRICS = "temporal-family-metrics.parquet"
    TEMPORAL_TRADEOFF = "temporal-known-malware-and-fpr-tradeoff.parquet"
    TEMPORAL_TRADEOFF_SEEDS = "temporal-known-malware-and-fpr-seeds.parquet"
    DOSE_RUN_INDEX = "exact-dose-run-index.parquet"
    CONTROLS_RUN_INDEX = "controls-run-index.parquet"
    DOSE_SEED_EFFECTS = "exact-dose-seed-effects.parquet"
    DOSE_EFFECTS = "exact-dose-effects.parquet"
    DOSE_FAMILY_CURVES = "exact-dose-family-curves.parquet"
    DOSE_CONSISTENCY = "exact-dose-consistency.parquet"
    CONTROLS_SEED_EFFECTS = "controls-seed-effects.parquet"
    CONTROLS_EFFECTS = "controls-effects.parquet"
    CONTROLS_PLACEBO_PAIRS = "controls-placebo-pairs.parquet"
    CONTROLS_MATCHED_SEEDS = "controls-matched-replacement-seeds.parquet"
    CONTROLS_MATCHED_INDEX = "controls-matched-replacement-run-index.parquet"
    CONTROLS_MATCHED_EFFECTS = "controls-matched-replacement-effects.parquet"
    CONTROLS_MATCHED_CALIBRATION = "controls-matched-replacement-calibration.parquet"
    FAMILY_CLIENT_CTK = "family-client-ctk.parquet"
    HETEROGENEITY_COMPONENTS = "ctk-heterogeneity-components.parquet"
    AGGREGATE_MASKING = "aggregate-metric-masking.parquet"
    NEGATIVE_TRANSFER = "negative-transfer-decomposition.parquet"
    CTK_VARIANCE = "ctk-variance-components.parquet"
    FAMILY_ASSOCIATIONS = "family-associations.parquet"
    ANCHORED_WORST_CLIENT = "anchored-worst-client.parquet"
    ANCHORED_CLIENT_SELECTION = "anchored-client-selection.parquet"
    ARM_TRADEOFF = "federated-arm-tradeoff.parquet"
    ROBUSTNESS_SYNTHESIS = "ctk-robustness-synthesis.parquet"
    FAMILY_PATTERNS = "family-mechanism-patterns.parquet"
    NATURAL_COMPARISON = "natural-scarcity-comparison.parquet"
    PERMUTATION_AUDIT = "permutation-control-audit.parquet"
    MECHANISM_HEADROOM = "mechanism-headroom.parquet"
    OPERATING_FIDELITY = "operating-point-fidelity.parquet"
    PROVENANCE = "provenance.json"
    AUDIT = "audit.json"
    MANIFEST = "manifest.json"
    FINGERPRINT = "fingerprint.json"
    INVENTORY = "inventory.json"
    SCHEMA = "schema.json"
    COUNTS = "counts.json"
    METADATA = "metadata.parquet"
    HASH_LINKAGE = "hash-linkage.parquet"
    UNMATCHED = "unmatched.parquet"
    DATASET = "dataset.parquet"
    ASSIGNMENTS = "assignments.parquet"
    SUPPORT = "support.parquet"
    COMPONENTS = "components.parquet"
    FEATURE_IDENTITIES = "feature-identities.parquet"
    PACKAGE_IDENTITIES = "package-identities.parquet"
    COMPONENT_SUMMARY = "component-summary.parquet"
    ELIGIBILITY = "eligibility.parquet"
    FEATURES = "features.npy"
    CONTROLLED_PAIRS = "controlled-pairs.parquet"
    NATURAL_PAIRS = "natural-pairs.parquet"
    RUN_MATRIX = "run-matrix.parquet"
    FAMILY_ASSIGNMENTS = "family-assignments.parquet"
    PLAN = "plan.json"
    STATUS = "status.json"
    TRAINING = "training.parquet"
    VALIDATION = "validation.json"
    EXPOSURE = "exposure.parquet"
    THRESHOLDS = "thresholds.parquet"
    NOVELTY = "novelty.parquet"
    SUMMARY = "summary.parquet"
    CLIENT_METRICS = "clients.parquet"
    FAMILY_METRICS = "families.parquet"
    OPERATING_POINTS = "operating-points.parquet"
    DISCRIMINATION = "discrimination.parquet"
    RUN_INDEX = "run-index.parquet"
    ARM_METRICS = "arm-metrics.parquet"
    COLLABORATION_DECOMPOSITION = "collaboration-decomposition.parquet"
    FAMILY_RESCUE = "family-rescue.parquet"
    PEER_DOSE_RESPONSE = "peer-dose-response.parquet"
    FEATURE_NOVELTY = "feature-novelty.parquet"
    ROBUSTNESS = "robustness.parquet"
    PAIRED_EFFECTS = "paired-effects.parquet"
    PARTITION_COMPARISON = "partition-comparison.parquet"
    TEMPORAL_REFERENCE_COMPARISON = "temporal-reference-comparison.parquet"
    INFERENCE_SENSITIVITY = "inference-sensitivity.parquet"
    EVIDENCE_LEVELS = "evidence-levels.parquet"
    EVIDENCE_EFFECTS = "evidence-effects.parquet"
    EVIDENCE_INFERENCE = "evidence-inference.parquet"
    EVIDENCE_LEARNER_CONTRASTS = "evidence-learner-contrasts.parquet"
    EVIDENCE_EXPERIMENT_CONTRASTS = "evidence-experiment-contrasts.parquet"
    EVIDENCE_DENOMINATORS = "evidence-denominators.parquet"
    EVIDENCE_FAMILY_REMOVAL = "evidence-family-removal.parquet"
    EVIDENCE_FOCAL_LEVELS = "evidence-focal-levels.parquet"
    EVIDENCE_FOCAL_EFFECTS = "evidence-focal-effects.parquet"
    EVIDENCE_OPERATING = "evidence-operating.parquet"
    EVIDENCE_CALIBRATION = "evidence-calibration-sensitivity.parquet"
    EVIDENCE_MANIFEST = "evidence-manifest.json"
    PROVISIONAL_MANIFEST = "provisional-manifest.json"
    PRIMARY_CALIBRATION_SENSITIVITY = "primary-calibration-sensitivity.parquet"
    CLUSTER_BOOTSTRAP = "cluster-bootstrap.parquet"
    FAIRNESS_SELECTION = "fairness-selection.parquet"
    LARGE_FAMILY_STABILITY = "large-family-eligibility-stability.parquet"
    LARGE_FAMILY_STABILITY_SEEDS = "large-family-eligibility-stability-seeds.parquet"
    LARGE_FAMILY_STABILITY_SUMMARY = "large-family-eligibility-stability-summary.parquet"
    DIAGNOSTICS_RUN_INDEX = "diagnostics-run-index.parquet"
    DIAGNOSTIC_REPRESENTATION_TARGETS = "diagnostic-representation-operating-targets.parquet"
    DIAGNOSTIC_REPRESENTATION_HEALTH = "diagnostic-representation-score-health.parquet"
    DIAGNOSTIC_REPRESENTATION_EFFECTS = "diagnostic-representation-equal-fpr-effects.parquet"
    DIAGNOSTIC_REPRESENTATION_SENSITIVITY = "diagnostic-representation-fpr-sensitivity.parquet"
    DIAGNOSTIC_FPR_EXCEPTIONS = "diagnostic-fpr-exceptions.parquet"
    OPERATING_CALIBRATION = "operating-calibration.parquet"
    OPERATING_CLIENT_SUMMARY = "operating-client-summary.parquet"
    TRAINING_CONVERGENCE = "training-convergence.parquet"
    DIAGNOSTIC_FPR_CALIBRATION = "diagnostic-fpr-calibration.parquet"
    DIAGNOSTIC_FPR_CLIENTS = "diagnostic-fpr-clients.parquet"
    DIAGNOSTIC_TRAINING_CONVERGENCE = "diagnostic-training-convergence.parquet"
    DIAGNOSTIC_LARGE_FAMILY_INFLUENCE = "diagnostic-large-family-influence.parquet"
    DIAGNOSTIC_LARGE_FAMILY_STABILITY = "diagnostic-large-family-stability.parquet"
    DIAGNOSTIC_DOSE_CURVE = "diagnostic-dose-ctk-by-dose.parquet"
    DIAGNOSTIC_DOSE_INCREMENTS = "diagnostic-dose-increments.parquet"
    DIAGNOSTIC_DOSE_FAMILY_CURVES = "diagnostic-dose-family-curves.parquet"
    DIAGNOSTIC_DOSE_FAMILY_SUMMARY = "diagnostic-dose-family-summary.parquet"
    DIAGNOSTIC_DOSE_ASSOCIATIONS = "diagnostic-dose-family-associations.parquet"
    DIAGNOSTIC_DOSE_CLIENT_CURVES = "diagnostic-dose-client-curves.parquet"
    DIAGNOSTIC_DOSE_MODEL_FITS = "diagnostic-dose-model-fits.parquet"
    DIAGNOSTIC_DOSE_HETEROGENEITY = "diagnostic-dose-heterogeneity.parquet"
    DIAGNOSTIC_CONTROLS_STRATA = "diagnostic-controls-strata.parquet"
    DIAGNOSTIC_CONTROLS_CLIENTS = "diagnostic-controls-clients.parquet"
    DIAGNOSTIC_CONTROLS_REALLOCATION = "diagnostic-controls-reallocation.parquet"
    DIAGNOSTIC_CONTROLS_SLOPES = "diagnostic-controls-reallocation-slope.parquet"
    DIAGNOSTIC_CONTROLS_ASSOCIATIONS = "diagnostic-controls-associations.parquet"
    DIAGNOSTIC_CONTROLS_PLACEBO_PAIRS = "diagnostic-controls-placebo-pairs.parquet"
    DIAGNOSTIC_CONTROLS_FAMILIES = "diagnostic-controls-families.parquet"
    DIAGNOSTIC_CONTROLS_SUPPORT_LEVELS = "diagnostic-controls-support-levels.parquet"
    DIAGNOSTIC_CONTROLS_SUPPORT = "diagnostic-controls-support.parquet"
    DIAGNOSTIC_SYNTHESIS_CELLS = "diagnostic-synthesis-cells.parquet"
    DIAGNOSTIC_SYNTHESIS_TAXONOMY = "diagnostic-synthesis-family-taxonomy.parquet"
    DIAGNOSTIC_SYNTHESIS_FAMILY_CTK = "diagnostic-synthesis-family-ctk.parquet"
    DIAGNOSTIC_SYNTHESIS_LARGE_CTK = "diagnostic-synthesis-large-family-ctk.parquet"
    DIAGNOSTIC_SYNTHESIS_LARGE_TAXONOMY = "diagnostic-synthesis-large-family-taxonomy.parquet"
    DIAGNOSTIC_SYNTHESIS_RANK = "diagnostic-synthesis-rank-concordance.parquet"
    DIAGNOSTIC_SYNTHESIS_LARGE_ASSOCIATIONS = (
        "diagnostic-synthesis-large-family-associations.parquet"
    )


class Device(StrEnum):
    CPU = "cpu"
    CUDA = "cuda"


class Column(StrEnum):
    REFERENCE = "reference"
    REMOVED_FAMILY = "removed_family"
    REPLACEMENT_FAMILY = "replacement_family"
    REMOVED_PERIOD = "removed_period"
    REPLACEMENT_PERIOD = "replacement_period"
    FEATURE_IMBALANCE = "client_mean_absolute_feature_prevalence_gap"
    SHA256 = "sha256"
    ROW = "row"
    ROW_POSITION = "row_position"
    SOURCE_ROW = "source_row"
    REPRESENTATION = "representation"
    GROUP = "group"
    BASELINE = "baseline"
    PACKAGE = "package"
    PACKAGE_ID = "package_id"
    MARKETS = "markets"
    MARKET_COUNT = "market_count"
    LABEL = "label"
    FAMILY = "family"
    VT_COUNT = "vt_count"
    YEAR_MONTH = "year_month"
    CLIENT = "client"
    TEMPORAL_ROLE = "temporal_role"
    TEMPORAL_GROUP_ROLES = "temporal_group_roles"
    REPRESENTATION_ROW = "representation_row"
    TEMPORAL_QUARANTINED_ROWS = "temporal_quarantined_rows"
    TEMPORAL_QUARANTINED_GROUPS = "temporal_quarantined_groups"
    TEMPORAL_LAYOUT = "temporal_layout"
    TEMPORAL_CLIENT = "temporal_client"
    TEMPORAL_SUPPORTED = "temporal_supported"
    TEMPORAL_EVALUABLE = "temporal_evaluable"
    TEMPORAL_OWN_EVALUABLE = "temporal_own_evaluable"
    TEMPORAL_BUDGET_VALID = "temporal_absent_budget_valid"
    TEMPORAL_SELECTED_FAMILIES = "temporal_selected_families"
    TEMPORAL_REQUESTED_FAMILIES = "temporal_requested_families"
    TEMPORAL_SELECTED = "temporal_selected"
    TEMPORAL_SELECTED_LAYOUT = "temporal_selected_layout"
    TEMPORAL_FIT_END = "temporal_fit_end"
    TEMPORAL_CALIBRATION_END = "temporal_calibration_end"
    FIT_BENIGN = "fit_benign"
    FIT_MALWARE = "fit_malware"
    TEST_BENIGN = "test_benign"
    TEST_MALWARE = "test_malware"
    FEATURE_ID = "feature_id"
    COMPONENT = "component"
    ROLE = "role"
    ROWS = "rows"
    MALWARE_ROWS = "malware_rows"
    BENIGN_ROWS = "benign_rows"
    PACKAGES = "packages"
    SEED = "seed"
    SALT = "salt"
    FAMILY_SET = "family_set"
    REASON = "reason"
    ELIGIBLE = "eligible"
    MEAN = "mean"
    MARGIN = "margin"
    FIT_ROWS = "fit_rows"
    TARGET_FIT_ROWS = "target_fit_rows"
    PEER_FIT_ROWS = "peer_fit_rows"
    TARGET_TEST_ROWS = "target_test_rows"
    FEDERATION_TEST_ROWS = "federation_test_rows"
    TARGET_SHARE = "target_share"
    TOTAL_FIT_ROWS = "total_fit_rows"
    EXPERIMENT = "experiment"
    MODE = "mode"
    LEARNER = "learner"
    CONDITION = "condition"
    DOSE = "dose"
    ALPHA = "alpha"
    METRIC = "metric"
    VALUE = "value"
    STATUS = "status"
    POPULATION = "population"
    HITS = "hits"
    TRIALS = "trials"
    UNIQUE_HITS = "unique_hits"
    UNIQUE_TRIALS = "unique_trials"
    SENSITIVITY = "sensitivity"
    OPERATING_STATUS = "operating_status"
    CALIBRATION_BENIGN = "calibration_benign"
    CALIBRATION_EXCEEDANCES = "calibration_exceedances"
    CALIBRATION_TIES = "calibration_ties"
    CALIBRATION_COUNTS_RECORDED = "calibration_counts_recorded"
    CALIBRATION_STRICT_FPR = "calibration_strict_fpr"
    CALIBRATION_INCLUSIVE_FPR = "calibration_inclusive_fpr"
    CALIBRATION_TIE_FRACTION = "calibration_tie_fraction"
    CALIBRATION_RECORDED_ROWS = "calibration_recorded_rows"
    CALIBRATION_MAX_TIE_FRACTION = "calibration_max_tie_fraction"
    FEATURE_NAME = "feature_name"
    MAPPED_NAME = "mapped_name"
    SOURCE_FEATURE_ID = "source_feature_id"
    FIT_PRESENT = "fit_present"
    FEATURE_MAPPING_SHA256 = "feature_mapping_sha256"
    FEATURE_MATRIX_SHA256 = "feature_matrix_sha256"
    FEATURE_DEFINITION = "feature_definition"
    BENIGN_TEST = "benign_test"
    REQUESTED_ALPHA = "requested_alpha"
    CLIENT_REALISED_FPR = "realised_fpr"
    CLIENT_FPR_DEVIATION = "fpr_deviation"
    FPR_IID_CI_LOW = "fpr_iid_wilson_ci_low"
    FPR_IID_CI_HIGH = "fpr_iid_wilson_ci_high"
    FPR_IID_CI_LEVEL = "fpr_iid_wilson_ci_level"
    FPR_IID_CI_ASSUMPTIONS = "fpr_iid_wilson_ci_assumptions"
    FPR_BREACH = "fpr_breach"
    MAX_FPR_DEVIATION = "max_abs_fpr_deviation"
    MAX_CLIENT_FPR = "max_realised_fpr"
    INVALID_OPERATING_POINTS = "invalid_operating_points"
    BREACHES = "breaches"
    PHASE = "phase"
    LOSS = "loss"
    NONFINITE_BATCHES = "nonfinite_batches"
    PARAMETERS_FINITE = "parameters_finite"
    RECORDS = "records"
    FIRST_LOSS = "first_loss"
    FINAL_LOSS = "final_loss"
    FLAGGED = "flagged"
    SCORE = "score"
    TARGET_CLIENT = "target_client"
    NOVELTY = "novelty"
    RECALL = "recall"
    AUROC = "auroc"
    AUPRC = "auprc"
    LINKED_VT = "linked_vt_detection"
    PARAMETER = "parameter"
    TUNING_VALUE = "tuning_value"
    SPLIT = "split"
    SELECTED = "selected"
    CALIBRATION_AUROC = "calibration_auroc"
    MEDIAN_DIFFERENCE = "median_difference"
    CI_HIGH = "ci_high"
    RECALL_STD = "recall_std"
    CLASSIFICATION = "classification"
    EFFECT_SIZE = "effect_size"
    THRESHOLD = "threshold"
    DESCRIPTOR = "descriptor"
    EFFECTIVE_DOSE = "effective_dose"
    CTK_GAIN = "ctk_gain"
    SEED_COUNT = "seed_count"
    ELIGIBLE_PAIRS = "eligible_pairs"
    OWN_DOMAIN_PAIRS = "own_domain_pairs"
    RANK = "rank"
    CTK_SD = "ctk_sd"
    MIN_TRIALS = "min_trials"
    MEETS_THRESHOLD = "meets_threshold"
    CI_LOW = "ci_low"
    CONTRAST_FAMILY = "contrast_family"
    MEAN_DIFFERENCE = "mean_difference"
    POSITIVE_SEEDS = "positive_seeds"
    P_HOLM = "p_holm"
    P_VALUE = "p_value"
    ABSENT_RECALL = "absent_recall"
    ESTIMAND = "estimand"
    FULL_RECALL = "full_recall"
    LOCAL_RECALL = "local_recall"
    PEER_RECALL = "peer_recall"
    DOSE_LEVEL = "dose_level"
    LEVEL_EFFECTIVE_DOSE = "level_effective_dose"
    MEETS_DOSE_CRITERION = "meets_dose_criterion"
    MICRO_POOLED_CTK_GAIN = "micro_pooled_ctk_gain"
    EVIDENCE_CLASS = "evidence_class"
    KNOWN_LOCAL_RECALL = "known_local_recall"
    KNOWN_PEER_RECALL = "known_peer_recall"
    BENIGN_FPR = "benign_fpr"
    POOLING_CI_LOW = "pooling_ci_low"
    POOLING_CI_HIGH = "pooling_ci_high"
    CTK_CI_LOW = "ctk_ci_low"
    CTK_CI_HIGH = "ctk_ci_high"
    KNOWN_FAMILY_CHANGE = "known_family_change"
    KNOWN_FAMILY_CHANGE_CI_LOW = "known_family_change_ci_low"
    KNOWN_FAMILY_CHANGE_CI_HIGH = "known_family_change_ci_high"
    SCOPE_ORDER = "scope_order"
    COMPARISON = "comparison"
    MEASURE = "measure"
    SCOPE = "scope"
    SEEDS_SELECTED = "seeds_selected"
    MEAN_LOCAL_RECALL = "mean_local_recall"
    POOLING_GAIN = "pooling_gain"
    TOTAL_GAIN = "total_gain"
    FAMILIES = "families"
    CLIENTS = "clients"
    MEAN_FPR = "mean_realised_fpr"
    WORST_FPR = "mean_worst_client_fpr"
    FPR_DEVIATION = "mean_fpr_deviation_from_target"
    VALID_RUNS = "valid_operating_runs"
    RUNS = "runs"
    LINEAR_FULL_RECALL = "linear_full_recall"
    TREES_FULL_RECALL = "trees_full_recall"
    AGGREGATION = "aggregation"
    OBSERVATIONS = "observations"
    OBSERVATIONS_MET = "observations_meeting_criterion"
    MINUEND = "minuend"
    SUBTRAHEND = "subtrahend"
    DIFFERENCE = "difference"
    REPAIR = "repair"
    NEW_CAPABILITY = "new_capability"
    CTK_HARM = "ctk_harm"
    CONTRAST = "contrast"
    LEVEL = "level"
    MEAN_CTK = "mean_ctk"
    TARGET_ROWS = "target_rows"
    PEER_ROWS = "peer_rows"
    TRAIN_ROWS = "train_rows"
    VOLUME_IDENTICAL = "volume_identical"
    ELIGIBLE_SEEDS = "eligible_seeds"
    ELIGIBLE_FRACTION = "eligible_seed_fraction"
    STABLE = "eligible_in_every_seed"
    MEASURED_SEEDS = "measured_seeds"
    ELIGIBLE_TEST_ROWS = "eligible_target_test_rows"
    MIN_ELIGIBLE_PAIRS = "min_eligible_pairs"
    MEAN_ELIGIBLE_PAIRS = "mean_eligible_pairs"
    MAX_ELIGIBLE_PAIRS = "max_eligible_pairs"
    MIN_ELIGIBLE_TEST_ROWS = "min_eligible_target_test_rows"
    MEAN_ELIGIBLE_TEST_ROWS = "mean_eligible_target_test_rows"


class LogEvent(StrEnum):
    SNAPSHOT_VERIFIED = "snapshot-verified"
    COMMAND_STARTED = "command-started"
    COMMAND_FINISHED = "command-finished"
    COMMAND_FAILED = "command-failed"
    CACHE_INVALIDATED = "cache-invalidated"
    DOCTOR_CHECKED = "doctor-checked"
    SOURCE_FINGERPRINTED = "source-fingerprinted"
    LAMDA_LOADED = "lamda-loaded"
    ANDROZOO_SCANNED = "androzoo-scanned"
    LINKAGE_AUDITED = "linkage-audited"
    CLIENTS_ASSIGNED = "clients-assigned"
    IDENTITIES_BUILT = "identities-built"
    FAMILIES_SELECTED = "families-selected"
    PARTITION_BUILT = "partition-built"
    REPRESENTATION_BUILT = "representation-built"
    STAGE_REUSED = "stage-reused"
    STAGE_BUILT = "stage-built"
    STAGE_FAILED = "stage-failed"
    CHECK_REJECTED = "check-rejected"
    OPERATION_STARTED = "operation-started"
    OPERATION_FINISHED = "operation-finished"
    OPERATION_FAILED = "operation-failed"
    CURVE_FIT_SKIPPED = "curve-fit-skipped"
    CAMPAIGN_RUN_RECORDED = "campaign-run-recorded"
    PLAN_WRITTEN = "plan-written"
    TEMPORAL_AUDITED = "temporal-audited"
    PROVISIONAL_REPORT_WRITTEN = "provisional-report-written"
    RUN_PLANNED = "run-planned"
    RUN_PLANNED_INFEASIBLE = "run-planned-infeasible"
    RUN_STARTED = "run-started"
    RUN_REUSED = "run-reused"
    RUN_INFEASIBLE = "run-infeasible"
    EXPOSURE_SELECTED = "exposure-selected"
    ARM_TRAINED = "arm-trained"
    FEDERATED_ROUND = "federated-round"
    EVALUATION_FINISHED = "evaluation-finished"
    VALIDATION_PASSED = "validation-passed"
    VALIDATION_FAILED = "validation-failed"
    OPERATING_POINT_UNRESOLVED = "operating-point-unresolved"
    RUN_FINISHED = "run-finished"
    SOURCES_DIRTY = "sources-dirty"
    RUNS_WITHOUT_EXECUTION_RECORD = "runs-without-execution-record"
    STATUS_SUMMARIZED = "status-summarized"
    EVIDENCE_COLLECTED = "evidence-collected"
    RUN_STALE = "run-stale"
    ANALYSIS_STAGE_FINISHED = "analysis-stage-finished"
    REPORT_STAGE_FINISHED = "report-stage-finished"
    HYPERPARAMETER_SELECTED = "hyperparameter-selected"
    FREEZE_DRIFT = "freeze-drift"
    FAIRNESS_UNAVAILABLE = "fairness-unavailable"
    TABLES_WRITTEN = "tables-written"
    FIGURES_WRITTEN = "figures-written"
    REPORT_WRITTEN = "report-written"
    PROMOTION_DECIDED = "promotion-decided"


class LogField(StrEnum):
    COMMAND = "command"
    OPERATION = "operation"
    STAGE = "stage"
    DATASET = "dataset"
    CLIENT = "client"
    SEED = "seed"
    SALT = "salt"
    EXPERIMENT = "experiment"
    MODE = "mode"
    ARM = "arm"
    LEARNER = "learner"
    CONDITION = "condition"
    DOSE = "dose"
    CONFIG_FINGERPRINT = "config_fingerprint"
    DEVICE = "device"
    FAMILY_SET = "family_set"
    ROWS = "rows"
    FILES = "files"
    BYTES = "bytes"
    COUNT = "count"
    REUSED = "reused"
    SECONDS = "seconds"
    PATH = "path"
    STATUS = "status"
    REASON = "reason"
    CHECK = "check"
    DETAIL = "detail"
    PASSED = "passed"
    ATTEMPT = "attempt"
    TRAIN_ROWS = "train_rows"
    ROUND = "round"
    TARGETS = "targets"
    ELIGIBLE = "eligible"
    FEATURES = "features"
    COMPONENTS = "components"
    LARGEST = "largest"
    RUNS = "runs"
    INFEASIBLE = "infeasible"
    COMPLETED = "completed"
    BLOCKS = "blocks"
    UNMATCHED = "unmatched"
    ALPHA = "alpha"
    FAILED = "failed"
    BUDGET = "budget"
    ARMS = "arms"
    ERROR = "error"
    THROUGHPUT = "throughput"
    PARAMETER = "parameter"
    VALUE = "value"
    CALIBRATION_AUROC = "calibration_auroc"


class CliCommand(StrEnum):
    DOCTOR = "doctor"
    PREPROCESS = "preprocess"
    PLAN = "plan"
    SMOKE = "smoke"
    RUN = "run"
    STATUS = "status"
    REPORT = "report"
    TEMPORAL_AUDIT = "temporal-audit"
    PROVISIONAL_REPORT = "provisional-report"
    CAMPAIGN = "campaign"
    SNAPSHOT = "snapshot"


class DoctorCheck(StrEnum):
    PYTHON_VERSION = "python-version"
    CONFIG_VALID = "config-valid"
    RAW_LAMDA = "raw-lamda"
    RAW_ANDROZOO = "raw-androzoo"
    RAW_MCNDROID = "raw-mcndroid"
    COMPUTE_DEVICE = "compute-device"
    GIT_REVISION = "git-revision"
    GIT_SOURCES_CLEAN = "git-sources-clean"


class WorkspaceDirectory(StrEnum):
    DATA = "data"
    RAW = "raw"
    CONFIGS = "configs"
    OUTPUTS = "outputs"
    LOGS = "logs"
    PREPROCESSING = "preprocessing"
    PROVISIONAL = "provisional"
    SOURCE_SNAPSHOT = "source-snapshot"
    SNAPSHOTS = "ctk-android-snapshots"
    RECOVERED_RUN = "run"
    LINKAGE = "linkage"
    CACHE = "cache"
    PLANS = "plans"
    ANALYSIS = "analysis"
    STATISTICS = "statistics"
    REPORT = "report"
    RESULTS = "results"
    SOURCE = "src"
    TESTS = "tests"
    TYPINGS = "typings"
    QUALITY = "quality"
    PYTHON_CACHE = "__pycache__"
    VENV = ".venv"
    TABLES = "tables"
    FIGURES = "figures"
    METRICS = "metrics"
    SCORES = "scores"
    MODELS = "models"


class SourceFile(StrEnum):
    PROJECT_MARKER = "pyproject.toml"
    LOCKFILE = "uv.lock"
    PYTHON_GLOB = "*.py"
    YAML_GLOB = "*.yaml"
    LAMDA_FEATURE_MAPPING = "feature_mapping.csv"
    EVERY_FILE = "*"
    LAMDA_PARQUET_GLOB = "*/*.parquet"
    LAMDA_NPZ_GLOB = "NPZ_Version/npz_{release}/*_X_*.npz"
    LAMDA_SPLIT_PARQUET = "{release}/{year}/{year}_{split}.parquet"
    ANDROZOO_ARCHIVE = "latest.csv.gz"
    SNAPSHOT_MANIFEST = ".ctk-source-snapshot.json"
    PYTHON_VERSION = ".python-version"
    GITIGNORE = ".gitignore"
    README = "README.md"
    LICENSE = "LICENSE"
    CITATION = "CITATION.cff"
    PACKAGE_NAME = "ctk_android"
    MODULE_FILE = "__file__"


class FileSuffix(StrEnum):
    PARQUET = ".parquet"
    CSV = ".csv"
    JSONL = ".jsonl"
    PDF = ".pdf"
    PNG = ".png"
    TORCH = ".pt"
    FAMILY_SET = "-family-set.json"


class NameFragment(StrEnum):
    SEED = "seed-"
    SALT = "-salt-"
    SEPARATOR = "-"
    ARM_SEPARATOR = "__"
    DOSE = "dose-"
    ALL_DOSE = "all"
    CAMPAIGN = "campaign-"
    RECOVERY = "recovered-"


class LamdaRelease(StrEnum):
    BASELINE = "Baseline"
    VARIANCE_0_0001 = "var_thresh_0.0001"
    VARIANCE_0_01 = "var_thresh_0.01"


class LogLevel(StrEnum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class SourceFamilyLabel(StrEnum):
    EMPTY = ""
    UNKNOWN = "unknown"
    BENIGN = "benign"


class Verdict(StrEnum):
    PASS = "PASS"
    FAIL = "FAIL"


class TrackedPackage(StrEnum):
    NUMPY = "numpy"
    POLARS = "polars"
    SCIKIT_LEARN = "scikit-learn"


class ByteBlock(IntEnum):
    ANDROZOO_SCAN = 1 << 26
    HASH_CHUNK = 1 << 22


class RowBlock(IntEnum):
    SCORING = 1 << 13
    STANDARDISATION = 1 << 14


class DeterminismSetting(StrEnum):
    CUBLAS_ENVIRONMENT = "CUBLAS_WORKSPACE_CONFIG"
    CUBLAS_WORKSPACE = ":4096:8"


class TrainingPhase(StrEnum):
    SCORER = "scorer"
    FEDERATED_CLIENT = "federated-client"
    FEDERATED_GLOBAL = "federated-global"
    FINETUNE = "finetune"
    TREES = "trees"


class OptimizationStatus(StrEnum):
    COMPLETED = "completed"
    NON_FINITE_LOSS = "non-finite-loss"
    NON_FINITE_PARAMETERS = "non-finite-parameters"


class Display(IntEnum):
    FINGERPRINT_PREFIX = 12


class PythonRequirement(IntEnum):
    MAJOR = 3
    MINOR = 12


class Tolerance(float, Enum):
    PARTITION_FRACTIONS = 1e-9
    THROUGHPUT_FLOOR = 1e-9
    SUMMARY_REPLAY = 1e-9
    VARIANCE_FLOOR = 1e-10
    WARM_START_FLOOR = 0.01
    STANDARD_DEVIATION_FLOOR = 1e-6
    TARGET_POWER = 0.8


class Separator(StrEnum):
    NULL = "\0"
    NEWLINE = "\n"
    COLON = ":"
    COLON_SPACE = ": "
    COMMA = ","
    PIPE = "|"
    ARROW = "->"
    SPACE = " "
    DOT = "."


class FormatSpec(StrEnum):
    THREE_DIGITS = "03d"
    TWO_DECIMALS = ".2f"


class TextEncoding(StrEnum):
    UTF8 = "utf-8"


class GitArgument(StrEnum):
    GIT = "git"
    DIRECTORY = "-C"
    REV_PARSE = "rev-parse"
    SHOW_TOPLEVEL = "--show-toplevel"
    HEAD = "HEAD"
    STATUS = "status"
    PORCELAIN = "--porcelain"
    PATHSPEC = "--"
    LS_FILES = "ls-files"
    CACHED = "--cached"
    OTHERS = "--others"
    EXCLUDE_STANDARD = "--exclude-standard"
    NULL = "-z"
    ALL_UNTRACKED = "--untracked-files=all"
    BRANCH = "branch"
    SHOW_CURRENT = "--show-current"


class UvArgument(StrEnum):
    UV = "uv"
    SYNC = "sync"
    LOCKED = "--locked"
    CHECK = "--check"
    OFFLINE = "--offline"
    NO_CONFIG = "--no-config"


class EnvironmentVariable(StrEnum):
    CAMPAIGN_DISK_BUDGET = "CTK_CAMPAIGN_DISK_BUDGET_BYTES"
    UV_PROJECT_ENVIRONMENT = "UV_PROJECT_ENVIRONMENT"
    PYTHONPATH = "PYTHONPATH"
    PYTHONHOME = "PYTHONHOME"


class CommandTimeout(IntEnum):
    ENVIRONMENT_CHECK = 60


class ErrorMessage(StrEnum):
    CAMPAIGN_DISK_BUDGET = "set CTK_CAMPAIGN_DISK_BUDGET_BYTES to a reviewed positive byte budget"
    CAMPAIGN_DISK_INSUFFICIENT = (
        "campaign disk budget requires {required} bytes but only {available} bytes are available"
    )
    CAMPAIGN_DISK_CHANGED = "campaign disk budget changed during preflight"
    CAMPAIGN_DISK_UNAVAILABLE = "cannot check available campaign disk space at {path}"
    RESUME_PROVISIONAL_ONLY = "run recovery is available only in a verified provisional snapshot"
    SNAPSHOT_ENVIRONMENT = "snapshot environment does not match its locked dependencies: {path}"
    SNAPSHOT_INVALID = "source snapshot is incomplete, changed, or unsafe: {path}"
    SNAPSHOT_EXISTS = "snapshot destination already exists and does not match: {path}"
    SNAPSHOT_GIT_FAILED = "cannot enumerate the source checkout: {path}"
    BLEND_SPEC_INVALID = "blend is not supported for this experiment design or fairness grid"
    POST_HOC_LEARNER = "a score combination is derived from saved scores and cannot be trained"
    SCORE_REPLAY_MISMATCH = "saved scores do not reproduce the stored run: {path}"
    BLEND_WEIGHT_INVALID = "local-heavy blend requires its own explicitly configured weight"
    INVALID_INFERENCE_SEEDS = "inference requires finite effects and one observation per seed"
    UNPAIRED_MATCHED_ARMS = "matched control requires both arms for every seed and evaluation cell"
    UNPAIRED_PERSONALIZATION = "local-heavy blend comparison has unpaired seeds"
    UNPAIRED_SHARE_SEEDS = "share contrasts require exactly one matching observation per seed"
    MISALIGNED_DIAGNOSTIC_SCORES = (
        "diagnostic score rows do not match across arms for a target client"
    )
    TEMPORAL_REPRESENTATION = (
        "temporal audit supports the call-graph overlap or the full LAMDA static population"
    )
    TEMPORAL_PERMISSION_MAPPING = "invalid or incomplete fixed temporal permission mapping: {path}"
    TEMPORAL_PREPARATION_FAILED = "temporal permission study is not ready: {checks}"
    TEMPORAL_SELECTION_INVALID = "expected one structurally valid temporal candidate, found {count}"
    TEMPORAL_CHECKS_INVALID = "temporal preparation requires the complete set of protocol checks"
    TEMPORAL_PREPARATION_MISSING = "the temporal study must be prepared before planning"
    TEMPORAL_TARGETS_CHANGED = "temporal targets no longer match the recorded plan"
    TEMPORAL_SPEC_INVALID = "temporal experiment configuration does not match its fixed protocol"
    INVALID_CALIBRATION_COUNTS = "invalid or incomplete calibration exceedance and tie counts"
    INCONSISTENT_OPERATING_SCHEMA = "operating-point artifacts have incompatible schemas"
    MATCHED_PROVISIONAL_MISSING = "matched-control reporting input is missing: {path}"
    MATCHED_PROVISIONAL_INVALID = "matched-control reporting input failed validation: {path}"
    MATCHED_PROVISIONAL_NO_CELLS = "completed matched controls contain no evaluable paired cells"
    SOURCE_CHANGED_DURING_SNAPSHOT = "source changed while creating the working snapshot: {path}"
    SUMMARY_REPLAY_MISMATCH = "metrics recomputed from stored counts differ from the stored summary"
    EVIDENCE_OUTPUT_CHANGED = "recorded run output is missing or changed: {path}"
    PARTITION_SCORES_INCONSISTENT = (
        "partition comparison input scores, rows, or stored metrics are inconsistent"
    )
    WORKING_SOURCES_INCOMPLETE = (
        "provisional report requires source files, configuration, project marker and lockfile"
    )
    INVALID_TEMPORAL_ROWS = "temporal assignments and identity rows must be unique"
    INVALID_TEMPORAL_REFERENCE = (
        "matched reference requires aligned, isolated chronological groups and all three roles"
    )
    INVALID_TEMPORAL_REFERENCE_FEATURES = (
        "matched reference requires verified temporal preparation, "
        "binary permission matrix and configuration"
    )
    TEMPORAL_REFERENCE_REQUIRES_PREPARATION = "--reference-seed requires --prepare-permissions"
    INVALID_TEMPORAL_FEATURES = "retained temporal rows must have feature identities"
    TEMPORAL_WIDE_ALIGNMENT = "wide static features must cover every app exactly once: {path}"
    TEMPORAL_FEATURE_SET_INVALID = "wide temporal features apply only to temporal experiments"
    TEMPORAL_WIDE_RELEASE_MISSING = "wide temporal experiments require temporal_wide_release"
    INVALID_TEMPORAL_CUTOFFS = "temporal cutoffs must be valid and strictly increasing months"
    INVALID_DIAGNOSTIC_VALUE = "diagnostic table contains a non-numeric effect value"
    NO_PROJECT_ROOT = "no {marker} above {start}"
    NO_LAMDA_FILES = "no LAMDA parquet files found"
    NO_MCNDROID_FILES = "no McNdroid {kind} files found under {path}"
    REPRESENTATION_MISSING = "representation namespace missing at {path}; run preprocess first"
    ALIGNMENT_MISSING = "{count} overlap rows are missing from the {kind} shards"
    OVERLAP_EMPTY = "no LAMDA row is present in all three McNdroid representations"
    UNKNOWN_REPRESENTATION = "{representation} has no feature loader"
    FEATURE_COLUMNS_DIFFER = "{name}: feature columns differ"
    STAGE_VALIDATION = "{stage}: {check} {detail}"
    PLAN_MISSING = "no plan for mode {mode}; run plan first"
    RUN_NOT_PLANNED = "run {experiment} seed {seed} is not in the {mode} plan"
    EXPERIMENT_NOT_RUNNABLE = (
        "{experiment} has no campaign runs; smoke-only experiments run through ctk-android smoke"
    )
    RUN_ALREADY_ACTIVE = "another process holds the lock at {path}"
    COMPLETED_RUN_STALE = (
        "completed run at {path} has changed or invalid provenance; preserve it or explicitly "
        "request overwrite after protecting its evidence"
    )
    NONCOMPLETED_RUN_EXISTS = (
        "run at {path} has an existing non-completed or invalid status; protect its partial "
        "evidence before explicitly requesting overwrite"
    )
    RUN_ORPHANED_OUTPUTS = (
        "run at {path} has artifacts without a status; preserve them before retrying"
    )
    CAMPAIGN_SOURCE_CHANGED = "campaign source files changed during execution"
    CAMPAIGN_SOURCE_INCOMPLETE = "campaign source inventory is incomplete"
    CAMPAIGN_EMPTY = "campaign has no configured runs"
    CAMPAIGN_COLLISION = "campaign contains duplicate run identities or output paths: {path}"
    CAMPAIGN_RETRY_EXHAUSTED = "campaign lock retries exhausted"
    CAMPAIGN_SOURCES_DIRTY = "campaign requires a clean, committed source and configuration tree"
    CAMPAIGN_EXISTING_INVALID = "existing campaign run is incompatible or incomplete: {path}"
    CAMPAIGN_PLANNED_INFEASIBLE = "campaign plan has no eligible targets for {path}"
    PLAN_STALE = (
        "the {mode} plan or its source, configuration or inputs changed; run plan {mode} again"
    )
    RUNS_NOT_COMPLETE = (
        "{missing} of {expected} configured runs are not completed; "
        "run ctk-android status and finish them first"
    )
    SOURCES_DIRTY = "uncommitted changes in src, configs or pyproject.toml; commit before reporting"
    RUN_SOURCES_DIRTY = "{count} runs were executed from uncommitted sources"
    RUN_REVISIONS_DIFFER = "runs were executed from {count} different source revisions"
    RUN_EXECUTIONS_MISSING = "execution provenance is missing for {count} runs"
    RUN_REVISION_MISMATCH = (
        "run revision {run_revision} differs from analysis revision {analysis_revision}"
    )
    RUN_SNAPSHOTS_INVALID = "source snapshots are missing, changed or mismatched for {count} runs"
    RUN_INPUTS_INVALID = "processed input inventories are missing or mismatched for {count} runs"
    EVIDENCE_BLOCKED = "{study} evidence is blocked: {blocks}"
    RESULTS_INVALID = "results validation failed: {failed}"
    STAGE_REQUIRES = "report stage {stage} needs {required} to finish first"
    NEEDS_FEDERATED = "{learner} needs a federated model"
    NEEDS_LOCAL = "blend needs local models"
    STALE_PREPROCESSING = "unreadable provenance at {path}; run preprocess again"
    NO_EVIDENCE = "no completed {mode} runs to analyse; run the planned experiments first"
    PARAMETRIC_ONLY = "federated averaging needs parametric models"
    FINETUNE_NETWORK = "fine-tuning needs a network"
    CLASS_COUNTS = "training rows have class counts {counts}"
    EMPTY_SCORER = "scorer has neither network nor trees"
    PARTITION_ATTEMPTS = "partition attempts must be positive"
    FRACTIONS_SUM = "partition fractions must sum to one"
    SEED_ROLES = "seed roles must be disjoint"
    SMOKE_INCOMPLETE = "smoke workflow incomplete: {detail}"
    NO_MATCHED_REPLACEMENT = "not enough non-target same-class fit rows for client {client}"
    NO_PLACEBO = "no placebo family fits {family}: need {need} peer rows"


class DetailMessage(StrEnum):
    REFERENCE_POPULATION = "randomized study preserves the retained chronological rows: {valid}"
    REFERENCE_GROUP_ISOLATION = "identity groups occupy exactly one randomized role: {valid}"
    REFERENCE_FEATURES = "randomized and chronological studies share the feature matrix: {valid}"
    REFERENCE_SUPPORT = "fixed targets and clients meet randomized support checks: {valid}"
    TEMPORAL_PERMISSION_REFERENCE = "https://doi.org/10.1049/iet-ifs.2013.0095"
    FPR_IID_INTERVAL = (
        "Conditional on the chosen threshold and independent identically distributed benign "
        "test rows; excludes threshold uncertainty and dependence between observations."
    )
    TEMPORAL_CLIENTS = "selected {actual} supported clients; at least {required} are required"
    TEMPORAL_FAMILIES = "selected {actual} fit-eligible families; configured set size is {required}"
    TEMPORAL_BUDGET = "all selected clients retain the configured absence-arm fit budget: {valid}"
    TEMPORAL_COVERAGE = "{actual} selected families meet the federation-wide test support rule"
    TEMPORAL_OWN_COVERAGE = (
        "{actual} selected target cells meet both federation-wide and own-domain test support rules"
    )
    TEMPORAL_STATIC_PROVENANCE = (
        "released LAMDA feature selection may use data beyond the temporal fit period; "
        "fit-period feature construction must be established"
    )
    TEMPORAL_WIDE_FEATURES = (
        "vocabulary fitted on training rows only, from {features} static features of {release}"
    )
    TEMPORAL_FIXED_PERMISSIONS = (
        "fixed 2014 permission list: {count} features verified against the recorded "
        "mapping and feature matrix"
    )
    TEMPORAL_CHRONOLOGY = "all retained dates match their assigned chronological roles: {valid}"
    TEMPORAL_IDENTITY_ISOLATION = "every retained identity component belongs to one role: {valid}"
    TEMPORAL_ROW_ALIGNMENT = (
        "retained rows and representation indices are uniquely aligned: {valid}"
    )
    FEATURE_CONTRACT = "rows={rows} features={features} non_binary_cells_binarized={binarized}"
    SHA_UNIQUE = "unique={unique} of {total}"
    LABEL_RULE = "malware>={malware_min}={malware_ok} benign=={benign_vt}={benign_ok}"
    LINKAGE = "matched={matched} unmatched={unmatched} unique_links={unique} vt_agrees={agrees}"
    CROSSING = "crossing={crossing}"
    GROUP_CROSSING = "grouping={grouping} crossing={crossing}"
    FEATURE_CROSSING = "crossing={crossing} enforced={enforced}"
    CLIENTS_PRESENT = "clients={clients}"
    FAMILY_SETS = "disjoint family sets, overlap={overlap}"
    HIDDEN_ZERO = "target training exposure to hidden families is zero"
    PEER_SUPPORT = "peer support >= {minimum} in fit pool and present in training"
    ABSENT_EVERYWHERE = "target families absent from every client in the absent-everywhere arms"
    SIZES = "per-client training sizes {sizes}"
    BLEND_COMPONENT_ROWS = "blend local and shared components use identical condition-specific rows"
    FIT_ONLY = "all training rows belong to the fit role"
    CALIBRATION_ROWS = (
        "calibration rows are own-client rows; thresholds use only their benign subset"
    )
    HIDDEN_TEST_ONLY = "evaluated hidden-family rows belong to the test partition"
    OPERATING_DEVIATION = "max |realised FPR - alpha| = {deviation}"
    FILE_COUNT = "{count} files, {missing} missing"
    RESULTS_DIGESTS = "{entries} manifest entries, {bad} missing or changed"
    RESULTS_STRAY = "{count} files under results/ are not listed in any manifest"
    RESULTS_STUDIES = "{recorded} of {expected} studies recorded in study provenance"
    RESULTS_CONFIRMATORY = "{missing} expected confirmatory evidence files are absent"
    RESULTS_SOURCES = "analysis revision {revision}, sources clean {clean}"
    NOT_A_CHECKOUT = "not a git checkout"
    CONFIG_FINGERPRINT = "configuration fingerprint {prefix}"
    MCNDROID_FILES = "{kind} shards found"
    MCNDROID_NOT_REQUIRED = "no configured experiment uses a McNdroid representation"
    MCNDROID_MISSING = "{kind} shards missing under {path}"
    SOURCES_CLEAN = "src, configs and pyproject.toml match HEAD"
    SOURCES_DIRTY = "uncommitted changes in src, configs or pyproject.toml"
    DEVICE = "available {available}, configured {configured}"
    DOSE_REALISED = "peer rows of every hidden family equal the requested dose {dose}"
    DOSE_TARGET_ZERO = "target holds no rows of its hidden family at dose {dose}"
    DOSE_ZERO_IS_ABSENT = "dose 0 rows are identical to the family-absent-everywhere rows"
    REPLACEMENT_MATCHED = (
        "paired arms retain the same rows except same-client same-class replacements"
    )
    PLACEBO_COUNTS = "placebo rows per peer equal the hidden family rows under peer-present"
    PLACEBO_VALID = "placebo families are not hidden in this run and each is used once"
    PLACEBO_HIDDEN_ZERO = "no client trains on a hidden family in the placebo arm"
    FOCAL_REMOVED = "no client trains on the focal family in its focal arm"
    FOCAL_KEPT = "clients without focal family rows keep their peer-present rows"
    REPRESENTATION_ALIGNED = (
        "{representations} matrices have {rows} rows in overlap order; sha256 unique={unique}"
    )


class CliMessage(StrEnum):
    SNAPSHOT_DONE = "Verified source snapshot: {directory}"
    CAMPAIGN_DONE = "Campaign journal: {journal}; completed={completed} total={total}"
    CAMPAIGN_PREFLIGHT = "Campaign preflight passed for {count} runs; no training started"
    PROVISIONAL_REPORT_DONE = "Provisional analysis written to {directory}"
    TEMPORAL_CLIENT_AUDIT = "Temporal client-support audit"
    TEMPORAL_FAMILY_AUDIT = "Temporal family selection and test coverage audit"
    TEMPORAL_NO_FAMILIES = "No fit-eligible temporal families; no temporal run is ready."
    TEMPORAL_REFERENCE = (
        "Matched-population randomized split diagnostic, seed={seed}; "
        "no models trained and no comparison evidence produced:"
    )
    TEMPORAL_REFERENCE_CLIENTS = "Randomized reference client support:"
    TEMPORAL_REFERENCE_TARGETS = "Randomized reference fixed-target support:"
    TEMPORAL_REFERENCE_READY = "Reference support checks passed: {ready}"
    TEMPORAL_REFERENCE_IDENTITY = "Reference identity (diagnostic only):"
    TEMPORAL_PERMISSION_AUDIT = "Fixed 2014 permission features (diagnostic only):"
    TEMPORAL_EFFECTIVE_CONFIG = "Temporal audit effective configuration fingerprint: {fingerprint}"
    TEMPORAL_PREPARED = (
        "Temporal permission data prepared in memory: rows={rows} features={features} "
        "targets={targets}; no training or persistent study artifacts were produced."
    )
    DOCTOR_LINE = "{verdict} {check}: {detail}"
    STAGE_LINE = "{stage} reused={reused} {directory}"
    PLANNED = "{count} runs planned for {mode}"
    SMOKE_LINE = "smoke {status} {directory}"
    RUN_LINE = "{experiment} mode={mode} seed={seed} salt={salt} {status}"
    FAILURE_LINE = "{reason}: {error}"
    STATUS_LINE = (
        "{state} {experiment} modes={modes} expected={expected} completed={completed} "
        "missing={missing} failed={failed} infeasible={infeasible} invalid={invalid}"
    )
    STATUS_TOTAL_LINE = (
        "{state} total experiments={experiments} expected={expected} completed={completed} "
        "missing={missing} failed={failed} infeasible={infeasible} invalid={invalid}"
    )
    REPORT_STAGE_LINE = "report stage {stage} finished"
    REPORT_DONE_LINE = "report complete; evidence written to results/"


class LibraryOption:
    APPEND_TEXT: Final = "a"
    UNIQUE_FIRST: Final = "first"
    MONTH_FORMAT: Final = "%Y-%m"
    JOIN_LEFT: Final = "left"
    JOIN_ANTI: Final = "anti"
    JOIN_SEMI: Final = "semi"
    JOIN_INNER: Final = "inner"
    JOIN_ONE_TO_ONE: Final = "1:1"
    SPARSE_CSR: Final = "csr"
    LBFGSB: Final = "L-BFGS-B"
    JOIN_CROSS: Final = "cross"
    SORT_STABLE: Final = "stable"
    RANK_DENSE: Final = "dense"
    QUANTILE_HIGHER: Final = "higher"
    SEARCH_RIGHT: Final = "right"
    READ_BINARY: Final = "rb"
    DUMP_JSON: Final = "json"
    FORBID_EXTRA: Final = "forbid"
    VALIDATE_AFTER: Final = "after"
    MMAP_READ: Final = "r"
    BCA: Final = "BCa"
    BBOX_TIGHT: Final = "tight"
    LINE_DASHED: Final = "--"
    LINE_DOTTED: Final = ":"
    MARKER_CIRCLE: Final = "o"
    MARKER_SQUARE: Final = "s"
    NEUTRAL_COLOR: Final = "grey"
    AXIS_X: Final = "x"
    AXIS_Y: Final = "y"
    UPPER_CENTER: Final = "upper center"
    ALIGN_RIGHT: Final = "right"
    ALIGN_CENTER: Final = "center"
    CELL_TEXT_COLOR: Final = "white"
    OFFSET_POINTS: Final = "offset points"
    THRESHOLD_COLOR: Final = "black"
    SCALE_SYMLOG: Final = "symlog"
    ASPECT_AUTO: Final = "auto"
    TIMESTAMP_ISO: Final = "iso"
    WILCOXON_EXACT: Final = "exact"
    WILCOXON_GREATER: Final = "greater"
    WILCOXON_TWO_SIDED: Final = "two-sided"
    AGGREGATE_MEAN: Final = "mean"
    CONCAT_DIAGONAL_RELAXED: Final = "diagonal_relaxed"
    WARNINGS_IGNORE: Final = "ignore"
    WARNINGS_ALWAYS: Final = "always"
    ORDER_LEFT: Final = "left"


class Pattern(StrEnum):
    SHA256 = r"^[0-9a-f]{64}$"
    YEAR_MONTH = r"^\d{4}-\d{2}$"
    FEATURE_COLUMN = r"^feat_\d+$"


class FeatureNaming(StrEnum):
    PREFIX = "feat_"
    NPZ_SPLIT_SEPARATOR = "_X_"


class MarketCount(IntEnum):
    SINGLE = 1


class ConfigField(StrEnum):
    ELIGIBILITY = "eligibility"
    PROJECT = "project"
    TEMPORAL_REPRESENTATION = "temporal_representation"
    TEMPORAL_WIDE_RELEASE = "temporal_wide_release"


class RecordField(StrEnum):
    FEATURES = "features"
    VALIDATIONS = "validations"
    SOURCES = "sources"


class SignTail(StrEnum):
    GREATER = "greater"
    TWO_SIDED = "two-sided"


class DoseAnchor(IntEnum):
    ZERO = 0
    LOW = 50
    MID = 100
    HIGH = 200


class ConsistencyMeasure(StrEnum):
    REALISED_DOSE = "realised-effective-dose-equals-level"
    TARGET_ZERO = "target-holds-no-hidden-family-rows"
    VOLUME = "training-volume-identical-across-levels"


class FamilySetScope(StrEnum):
    POOLED = "pooled-family-sets"
    PRIMARY_SET = "primary-set"
    REPLICATION_SET = "replication-set"


class DesignContrastFamily(StrEnum):
    DOSE_ONSET = "dose-onset"
    DOSE_SATURATION = "dose-saturation"
    PLACEBO = "placebo"
    ROBUST_AGGREGATION = "robust-aggregation"
    DESCRIPTIVE = "descriptive"


class DesignContrast(StrEnum):
    DOSE_CTK = "ctk-at-dose"
    NATURAL_CTK = "ctk-natural-peer-present"
    INCREMENT_50_100 = "increment-50-to-100"
    INCREMENT_100_200 = "increment-100-to-200"
    ZERO_VERSUS_ABSENT = "dose-zero-minus-absent"
    PLACEBO_EFFECT = "placebo-effect"
    CTK_MEAN = "ctk-mean-aggregation"
    CTK_TRIMMED = "ctk-trimmed-mean-aggregation"
    CTK_MEDIAN = "ctk-median-aggregation"
    CTK_MINUS_PLACEBO = "ctk-minus-placebo-effect"
    TRIMMED_MINUS_MEAN = "ctk-trimmed-minus-ctk-mean"
    MEDIAN_MINUS_MEAN = "ctk-median-minus-ctk-mean"


class Estimand(StrEnum):
    TOTAL_GAIN = "total-gain"
    POOLING_GAIN = "pooling-gain"
    CTK_GAIN = "ctk-gain"
    CTK_SHARE = "ctk-share"
    ORACLE_GAP_RECOVERY = "oracle-gap-recovery"
    LOCAL_DEFICIT = "local-deficit"
    FOCAL_CTK_GAIN = "focal-ctk-gain"
    OTHER_REMOVAL_GAIN = "other-removal-gain"
    POOLING_SHARE = "pooling-share"


class StatisticsLimit(IntEnum):
    BCA_SEEDS = 3
    ASSOCIATION_FAMILIES = 4
    CLUSTER_CHUNK = 100
    FISHER_OFFSET = 3


class EvidenceClass(StrEnum):
    ORIGINAL_CONFIRMATORY = "original-confirmatory"
    CONFIRMATORY_SENSITIVITY = "confirmatory-sensitivity"
    POST_CONFIRMATORY = "post-confirmatory-reanalysis"
    CONFIRMATORY_SEEDS = "mixed-confirmatory-seeds"
    PROSPECTIVE_STUDY = "prospective-study"
    POST_HOC_DIAGNOSTIC = "post-hoc-diagnostic"


class VarianceSource(StrEnum):
    FAMILY = "family"
    SEED = "seed"
    RESIDUAL = "family-by-seed-residual"


class VarianceComponent(StrEnum):
    FAMILY = "family"
    CLIENT = "client"
    FAMILY_BY_CLIENT = "family-by-client"
    SEED = "seed"
    RESIDUAL = "residual-family-client-seed"


class TransferScope(StrEnum):
    CELL = "client-family-cell"
    FAMILY = "family"
    CLIENT = "client"
    OVERALL = "overall"


class MaskingContrast(StrEnum):
    PEER_VERSUS_LOCAL = "peer-versus-local"
    PEER_VERSUS_FAMILY_ABSENT = "peer-versus-family-absent"


class FamilyPredictor(StrEnum):
    LOCAL_RECALL = "local-recall"
    POOLING_GAIN = "pooling-gain"


class FamilyOutcomeMeasure(StrEnum):
    CTK_GAIN = "ctk-gain"
    TOTAL_GAIN = "total-gain"


class LargeFamilyMeasure(StrEnum):
    FAMILIES_PLANNED = "families-planned"
    FAMILIES_DEFINED = "families-with-defined-ctk"
    FAMILIES_WITH_DESCRIPTOR = "families-with-descriptor"
    MEAN_SUPPORT = "mean-federation-test-support"
    MIN_SUPPORT = "min-federation-test-support"
    RHO = "spearman-rho"
    RHO_CI_LOW = "spearman-rho-ci-low"
    RHO_CI_HIGH = "spearman-rho-ci-high"
    RHO_CI_WIDTH = "spearman-rho-ci-width"
    RHO_P_VALUE = "spearman-p-value"
    RHO_PERMUTATION_P = "spearman-permutation-p-value"
    SEEDS_WITH_RHO = "seed-level-rho-seeds"
    SEED_RHO_MIN = "seed-level-rho-min"
    SEED_RHO_MEDIAN = "seed-level-rho-median"
    SEED_RHO_MAX = "seed-level-rho-max"
    SEED_RHO_POSITIVE = "seed-level-rho-positive-seeds"
    CTK_MEAN = "family-ctk-mean"
    CTK_SD = "family-ctk-sd"
    CTK_NOISE_SD = "family-ctk-within-family-seed-sd"
    CTK_SIGNAL_SD = "family-ctk-noise-corrected-signal-sd"
    CTK_RELIABILITY = "family-ctk-reliability"
    FAMILIES_ABOVE_THRESHOLD = "families-with-abs-ctk-at-least-threshold"
    DESCRIPTOR_SD = "descriptor-sd"
    DESCRIPTOR_IQR = "descriptor-iqr"
    DESCRIPTOR_DISTINCT = "descriptor-distinct-values"
    EXPECTED_CI_WIDTH = "expected-rho-ci-width"
    MIN_DETECTABLE_RHO = "min-detectable-abs-rho"
    STABILITY_FAMILIES = "sensitivity-frozen-families-checked"
    STABILITY_SEEDS = "sensitivity-fresh-seeds-checked"
    STABLE_FAMILIES = "sensitivity-families-eligible-in-every-seed"
    MEAN_ELIGIBLE_FRACTION = "sensitivity-mean-eligible-seed-fraction"
    MIN_ELIGIBLE_FRACTION = "sensitivity-min-eligible-seed-fraction"
    STABLE_RHO = "sensitivity-stable-families-spearman-rho"
    STABLE_RHO_CI_LOW = "sensitivity-stable-families-spearman-rho-ci-low"
    STABLE_RHO_CI_HIGH = "sensitivity-stable-families-spearman-rho-ci-high"
    STABLE_RHO_CI_WIDTH = "sensitivity-stable-families-spearman-rho-ci-width"
    STABLE_RHO_P_VALUE = "sensitivity-stable-families-spearman-p-value"


class PrecisionRho(float, Enum):
    NULL = 0.0
    WEAK = 0.3
    MODERATE = 0.5
    STRONG = 0.7


class IntervalStatus(StrEnum):
    EXPLORATORY_BCA = "exploratory-bca-interval"
    OMITTED_NOT_COMPUTABLE = "interval-omitted-not-computable"


class TradeoffComparison(StrEnum):
    VERSUS_LOCAL = "versus-local"
    VERSUS_FEDAVG = "versus-fedavg"
    VERSUS_BLEND = "versus-blend"


class TradeoffMeasure(StrEnum):
    FEDERATION_UNSEEN_RECALL_CHANGE = "federation-unseen-recall-change"
    OWN_DOMAIN_UNSEEN_RECALL_CHANGE = "own-domain-unseen-recall-change"
    WORST_CLIENT_UNSEEN_RECALL_CHANGE = "worst-client-unseen-recall-change"
    CTK_GAIN = "paired-seed-ctk-gain"
    POOLING_GAIN = "paired-seed-pooling-gain"
    KNOWN_FAMILY_RECALL_CHANGE = "known-family-recall-change"
    REALISED_FPR_CHANGE = "realised-fpr-change"
    FULL_EXPOSURE_GAP = "full-exposure-gap"
    ORACLE_GAP_RECOVERY = "oracle-gap-recovery"


class RobustnessScope(StrEnum):
    PRIMARY_FAMILY_SET = "primary-family-set"
    REPLICATION_FAMILY_SET = "replication-family-set"
    LINEAR_MODEL = "linear-model"
    TREE_MODEL = "gradient-boosted-tree-model"
    LOWER_TRAINING_SUPPORT = "lower-training-support"
    LOW_FAMILY_SUPPORT = "low-family-support"
    HIGH_FAMILY_SUPPORT = "high-family-support"
    PARTITION_SALT = "partition-salt"
    PACKAGE_ONLY_GROUPING = "package-only-grouping"
    NATURAL_SCARCITY = "natural-scarcity"
    PERMUTATION_CONTROL = "family-label-permutation-control"


class CtkAggregation(StrEnum):
    PAIRED_SEED_MACRO = "paired-seed-macro"
    MICRO_POOLED = "micro-pooled"


class Sensitivity(StrEnum):
    ALL_FAMILIES = "all-families"
    TOP_FAMILY_REMOVAL = "top-family-removal"
    DEDUPLICATED_TEST = "deduplicated-test"


class FprSensitivityScenario(StrEnum):
    ALL_SEEDS = "all-seeds"
    VALID_FPR_ONLY = "valid-fpr-only"
    LEAVE_ONE_SEED_OUT = "leave-one-seed-out"
    VALID_FPR_LEAVE_ONE_OUT = "valid-fpr-leave-one-out"


class StatisticalWarning(StrEnum):
    DEGENERATE_BCA = "DegenerateDataWarning"


class ReportTable(StrEnum):
    FAMILY_CLIENT_CTK = "family-client-ctk"
    CTK_VARIANCE = "ctk-variance-components"
    FAMILY_ASSOCIATIONS = "family-associations"
    CLIENT_CTK = "client-ctk-analysis"
    ANCHORED_WORST_CLIENT = "anchored-worst-client"
    ANCHORED_CLIENT_SELECTION = "anchored-client-selection"
    ARM_TRADEOFF = "federated-arm-tradeoff"
    ROBUSTNESS_SYNTHESIS = "ctk-robustness-synthesis"
    FAMILY_PATTERNS = "family-mechanism-patterns"
    NATURAL_COMPARISON = "natural-scarcity-comparison"
    PERMUTATION_AUDIT = "permutation-control-audit"
    MECHANISM_HEADROOM = "mechanism-headroom"
    OPERATING_FIDELITY = "operating-point-fidelity"
    DATASET_CLIENT_AUDIT = "dataset-client-audit"
    PRIMARY_ARM_COMPARISON = "primary-arm-comparison"
    COLLABORATION_DECOMPOSITION = "collaboration-decomposition"
    PEER_DOSE_RESPONSE = "peer-dose-response"
    FAMILY_LEVEL = "family-level"
    ROBUSTNESS = "robustness"


class ReportFigure(StrEnum):
    COLLABORATION_DECOMPOSITION = "collaboration-decomposition"
    MEAN_VERSUS_WORST_CLIENT = "mean-versus-worst-client"
    OWN_DOMAIN_VERSUS_FEDERATION_WIDE = "own-domain-versus-federation-wide"
    PEER_DOSE_RESPONSE = "peer-dose-response"
    FAMILY_RESCUE_MAP = "family-rescue-map"
    FEATURE_NOVELTY_VERSUS_CTK_GAIN = "feature-novelty-versus-ctk-gain"
    KNOWN_VERSUS_UNSEEN_TRADEOFF = "known-versus-unseen-tradeoff"
    CLIENT_CTK_ANALYSIS = "client-ctk-analysis"
    CTK_ROBUSTNESS_FOREST = "ctk-robustness-forest"
    FEDERATED_ARM_TRADEOFF = "federated-arm-tradeoff"
    NATURAL_VERSUS_CONTROLLED = "natural-versus-controlled"


class EvidenceFigure(StrEnum):
    EXACT_DOSE_RESPONSE = "exact-dose-response"
    PLACEBO_CONTROLS = "placebo-negative-controls"
    ROBUST_AGGREGATION = "robust-aggregation-controls"
    LARGE_FAMILY_CTK = "large-family-ctk-heterogeneity"
    REPRESENTATION_COMPARISON = "representation-comparison"
    FPR_CLIENT_DIAGNOSTICS = "fpr-client-diagnostics"


class FamilyOutcome(StrEnum):
    RESCUED = "rescued"
    POORLY_RESCUED = "poorly-rescued-under-full-exposure"
    NOT_CLASSIFIABLE = "not-classifiable-without-full-exposure"


class DoseLevel(StrEnum):
    ALL_AVAILABLE = "all-available"
    NATURAL = "natural"


class PlotGeometry(float, Enum):
    WIDTH = 8.0
    HEIGHT = 4.5
    BAR_WIDTH = 0.35
    DPI = 200.0
    MARKER_SIZE = 60.0
    TICK_ROTATION = 45.0
    FOREST_WIDTH = 12.0
    FOREST_ROW_HEIGHT = 0.3
    FOREST_MARGIN = 2.0
    FOREST_LEFT = 0.45
    PANEL_WIDTH = 13.0
    PANEL_HEIGHT = 7.0
    SMALL_FONT = 7.0
    GRID_ALPHA = 0.3
    PANEL_SPACE = 0.55
    THIN_LINE = 0.8
    TITLE_TOP = 0.85
    HEADROOM = 1.3
    CAP_SIZE = 3.0
    VERTICAL_ROTATION = 90.0
    LEGEND_ANCHOR_X = 0.5
    LEGEND_ANCHOR_Y = -0.05
    UNIT_CEILING = 1.0
    LABEL_OFFSET = 5.0
    CELL_FONT = 8.0


class SubplotGrid(IntEnum):
    ROWS = 1
    COLUMNS = 2
    THREE_COLUMNS = 3
    PANEL_ROWS = 2
    PANEL_COLUMNS = 3


class PlotText(StrEnum):
    DECOMPOSITION_TITLE = "Collaboration decomposition (federation-wide unseen-family recall)"
    RECALL = "Recall"
    FNR = "False-negative rate"
    LOCAL = "Local baseline"
    POOLING = "Generic pooling gain"
    CTK = "Complementary threat-knowledge gain"
    FULL_CEILING = "Full-exposure ceiling"
    MEAN_VERSUS_WORST_TITLE = "Mean versus worst client"
    MEAN_CLIENT = "Mean client"
    WORST_CLIENT = "Worst client"
    DOMAIN_TITLE = "Seed-paired complementary gain: own-domain versus federation-wide"
    OWN_DOMAIN = "Own-domain"
    FEDERATION_WIDE = "Federation-wide"
    GAIN = "Gain in recall"
    DOSE_TITLE = "Peer-exposure dose response"
    DOSE_NO_DATA_TITLE = "Peer-exposure dose response (no dose runs in this mode)"
    EFFECTIVE_DOSE = "Effective peer samples of the family"
    RESCUE_TITLE = "Family rescue map (FedAvg)"
    ABSENT = "No-family"
    PEER = "Peer-family"
    FULL = "Full exposure"
    NOVELTY_TITLE = "Training-only feature novelty versus complementary gain"
    NOVELTY = "Novelty score"
    TRADEOFF_TITLE = "Known-family recall versus unseen-family recall"
    KNOWN_RECALL = "Known-family recall"
    UNSEEN_RECALL = "Unseen-family recall"
    FOREST_TITLE = "Complementary-knowledge gain across every robustness scope"
    FOREST_AXIS = "Complementary-knowledge recall gain (peer-family minus no-family)"
    FOREST_ROW = "{scope} | {detail} | {learner} | alpha {alpha}"
    FOREST_SALT = "{detail}, salt {salt}"
    PRACTICAL_THRESHOLD = "Practical threshold (+0.03)"
    PAIRED_SEED_LEGEND = "Seed-paired macro estimand (BCa 95% interval)"
    MICRO_POOLED_LEGEND = "Micro-pooled hits/trials estimand (BCa 95% interval)"
    NATURAL_TITLE = "Controlled exposure versus natural scarcity (FedAvg, separate estimands)"
    CONTROLLED_LABEL = "Controlled exposure"
    NATURAL_LABEL = "Natural scarcity"
    CLIENT_TITLE = (
        "Post-confirmatory client-level analysis, FedAvg federation-wide (class C; "
        "exploratory small-n BCa intervals, seeds per client differ)"
    )
    CLIENT_KNOWN_TITLE = "Known-family recall change versus local, by client and arm"
    ESTIMAND_TOTAL = "Total gain"
    ESTIMAND_POOLING = "Pooling gain"
    ESTIMAND_CTK = "CTK gain"
    DOSE_EXACT_TITLE = "Exact peer-dose response of complementary gain (pooled family sets)"
    DOSE_LEVEL = "Exact peer samples of the hidden family"
    CTK_AT_DOSE = "Family-macro CTK gain at the exact dose (unseen-family recall difference)"
    FAMILY_MACRO_GAIN = "Family-macro gain (unseen-family recall difference)"
    FAMILY_CTK_GAIN = "Family CTK gain (peer-family minus no-family recall)"
    PLACEBO_TITLE = "Placebo control: hiding an unrelated family gives no complementary gain"
    PLACEBO_EFFECT = "Placebo effect"
    CTK_MINUS_PLACEBO = "CTK gain minus placebo"
    AGGREGATION_TITLE = "Robust aggregation controls (FedAvg CTK gain)"
    AGG_MEAN = "Weighted mean"
    AGG_TRIMMED = "Trimmed mean"
    AGG_MEDIAN = "Coordinate median"
    LARGE_TITLE = "Family-level CTK heterogeneity across the 32 large-family sets (FedAvg)"
    LARGE_RANKED = "Family CTK gain, mean over seeds (bar = seed SD)"
    LARGE_BELOW = "Below practical threshold"
    LARGE_ABOVE = "At or above practical threshold"
    REPRESENTATION_TITLE = "Representation comparison (priority and contrast macros)"
    REPRESENTATION_CTK = "FedAvg CTK gain (family-macro, federation-wide)"
    REPRESENTATION_FULL = "Central full-exposure recall (family-macro, federation-wide)"
    PRIORITY = "Priority families"
    CONTRAST = "Contrast families"
    FPR_TITLE = "Realised benign FPR by client at the primary alpha (all operating statuses)"
    FPR_REQUESTED = "Requested alpha"
    FPR_TOLERANCE = "Tolerance band"
    FPR_BAR_LABEL = "{measure} ({scope})"
    FPR_CLIENT = "Mean realised benign FPR of the client"
    FPR_WORST = "Highest observed FPR in any arm"
    CONFIRMATORY_SCOPE = "Confirmatory"
    DESIGN_STUDIES_SCOPE = "Design studies"
    TRADEOFF_SUPTITLE = (
        "Federated arms versus local (seed-paired, BCa 95% interval). "
        "Descriptive trade-off; no score or ranking is defined"
    )


class ResultsDirectory(StrEnum):
    EVIDENCE = "evidence"
    STATISTICS = "statistics"
    GATES = "gates"
    TABLES = "tables"
    FIGURES = "figures"
    PROVENANCE = "provenance"
    PERMUTATION_CONTROL = "permutation-control"
    DESIGN_STUDIES = "design-studies"
    TEMPORAL = "temporal"
    EVIDENCE_STATISTICS = "evidence-statistics"


class ResultsFile(StrEnum):
    MANIFEST = "manifest.json"
    SOURCE_DATA = "source-data.json"
    CODE = "code.json"
    DOSE_CODE = "dose-code.json"
    CONTROLS_CODE = "controls-code.json"
    MATCHED_REPLACEMENT_CODE = "matched-replacement-code.json"
    TEMPORAL_CODE = "temporal-code.json"
    REPRESENTATION_CODE = "representation-code.json"
    DIAGNOSTICS_CODE = "diagnostics-code.json"
    STUDY_PROVENANCE = "study-provenance.json"
    ENVIRONMENT = "environment.json"
    PROTOCOL = "protocol.json"
    RUN_PROVENANCE = "run-provenance.json"
    SEED_STATUS = "seed-status.csv"
    PERMUTATION_AUDIT_CSV = "permutation-control-audit.csv"
    VALIDATION = "report-validation.json"


class PromotionBlock(StrEnum):
    NOT_CONFIRMATORY = "not-confirmatory"
    NOT_DESIGN_STUDIES = "not-design-studies"
    RUNS_INCOMPLETE = "runs-incomplete"
    VALIDATION_FAILED = "validation-failed"
    PROVENANCE_STALE = "provenance-stale"
    ROW_LEVEL_DATA = "row-level-data"
    NO_ELIGIBLE_CELLS = "no-eligible-cells"
    INVALID_EVIDENCE_CLASS = "invalid-evidence-class"


class PromotionState(StrEnum):
    PROMOTED = "promoted"
    BLOCKED = "blocked"


class AnalysisStage(StrEnum):
    DECOMPOSITION = "decomposition"
    STATISTICS = "statistics"
    POST_CONFIRMATORY = "post-confirmatory"
    FAMILY_EFFECTS = "family-effects"
    DOSE_RESPONSE = "dose-response"
    NOVELTY = "novelty"
    ROBUSTNESS = "robustness"
    CLUSTER_BOOTSTRAP = "cluster-bootstrap"
    HIDDEN_FAMILY = "hidden-family"
    LARGE_FAMILY = "large-family"
    EXACT_DOSE = "exact-dose"
    PLACEBO_CONTROLS = "placebo-controls"
    REPRESENTATION = "representation"
    DIAGNOSTICS = "diagnostics"


class ReportStage(StrEnum):
    DEVELOPMENT = "development"
    CONFIRMATORY = "confirmatory"
    HIDDEN_FAMILY = "hidden-family"
    PERMUTATION_CONTROL = "permutation-control"
    LARGE_FAMILY = "large-family"
    EXACT_DOSE = "exact-dose"
    CONTROLS = "controls"
    REPRESENTATION = "representation"
    TEMPORAL = "temporal"
    DIAGNOSTICS = "diagnostics"
    EVIDENCE_STATISTICS = "evidence-statistics"
    EVIDENCE_FIGURES = "evidence-figures"
    VALIDATION = "validation"


class PermutationOutcome(StrEnum):
    EQUIVALENT = "equivalent"
    EXCEEDS_BAND = "exceeds-band"
    UNRESOLVED = "unresolved"


class TunedParameter(StrEnum):
    LOCAL_EPOCHS = "local-epochs"
    FINETUNE_EPOCHS = "finetune-epochs"
    FEDPROX_STRENGTH = "fedprox-strength"
    AGGREGATION = "aggregation"
    FOCAL_TARGET = "focal-target"


class PartitionSourceStatus(StrEnum):
    NOT_ASSESSED = "not-assessed"
    CLEAN_REVISIONS_RECORDED = "clean-revisions-recorded"
    DIRTY_SOURCES_NOT_VERIFIED = "dirty-sources-not-verified"


class PartitionEvidenceStatus(StrEnum):
    NOT_RUN = "not-run"
    INCOMPLETE = "incomplete"
    COMPLETE = "complete"


class MatchedProvisionalField(StrEnum):
    SOURCE_MATCHES_CURRENT = "sources_match_current"
    BLOCKER = "blocker"
    INPUTS = "inputs"
    OUTPUTS = "outputs"


class PartitionComparisonStatus(StrEnum):
    MATCHED = "matched"
    REFERENCE_ONLY = "reference-only"
    ALTERNATIVE_ONLY = "alternative-only"
    NO_COMMON_TEST_ROWS = "no-common-test-rows"
    INVALID_THRESHOLD = "invalid-threshold"


class DiagnosticColumn(StrEnum):
    PARTITION_STATUS = "partition_status"
    REFERENCE_TEST_ROWS = "reference_test_rows"
    ALTERNATIVE_TEST_ROWS = "alternative_test_rows"
    COMMON_TEST_ROWS = "common_test_rows"
    REFERENCE_LOCAL_THRESHOLD = "reference_local_threshold"
    REFERENCE_ABSENT_THRESHOLD = "reference_absent_threshold"
    REFERENCE_PEER_THRESHOLD = "reference_peer_threshold"
    ALTERNATIVE_LOCAL_THRESHOLD = "alternative_local_threshold"
    ALTERNATIVE_ABSENT_THRESHOLD = "alternative_absent_threshold"
    ALTERNATIVE_PEER_THRESHOLD = "alternative_peer_threshold"
    REFERENCE_LOCAL_HITS = "reference_local_hits"
    REFERENCE_ABSENT_HITS = "reference_absent_hits"
    REFERENCE_PEER_HITS = "reference_peer_hits"
    ALTERNATIVE_LOCAL_HITS = "alternative_local_hits"
    ALTERNATIVE_ABSENT_HITS = "alternative_absent_hits"
    ALTERNATIVE_PEER_HITS = "alternative_peer_hits"
    REFERENCE_CTK = "reference_ctk"
    ALTERNATIVE_CTK = "alternative_ctk"
    PARTITION_CTK_DIFFERENCE = "partition_ctk_difference"
    REFERENCE_POOLING = "reference_pooling"
    ALTERNATIVE_POOLING = "alternative_pooling"
    PARTITION_POOLING_DIFFERENCE = "partition_pooling_difference"
    REFERENCE_TOTAL_GAIN = "reference_total_gain"
    ALTERNATIVE_TOTAL_GAIN = "alternative_total_gain"
    PARTITION_TOTAL_DIFFERENCE = "partition_total_difference"
    ARM = "arm"
    SET = "set"
    N = "sample_count"
    SEEDS = "seeds"
    MEAN = "mean"
    MEDIAN = "median"
    POSITIVE = "positive_count"
    READING = "reading"
    REFERENCE = "reference"
    DIFF = "difference"
    BENIGN_TEST = "benign_test_rows"
    POSITIVE_TEST = "positive_test_rows"
    CALIBRATED_RECALL = "calibrated_recall"
    CALIBRATED_FPR = "calibrated_fpr"
    EQUAL_FPR_RECALL = "equal_fpr_recall"
    UNSEEN_AUROC = "unseen_auroc"
    UNSEEN_AVERAGE_PRECISION = "unseen_average_precision"
    UNSEEN_POSITIVE_FRACTION = "unseen_positive_fraction"
    REFERENCE_RECALL = "reference_threshold_recall"
    REFERENCE_FPR = "reference_threshold_fpr"
    REFERENCE_THRESHOLD = "absent_reference_threshold"
    REFERENCE_STATUS = "absent_reference_calibration_status"
    STORED_RECALL = "stored_recall"
    STORED_FPR = "stored_fpr"
    STORED_TRIALS = "stored_trials"
    SCORES = "score_count"
    NONFINITE = "nonfinite"
    MINIMUM = "minimum"
    MAXIMUM = "maximum"
    ABOVE_LARGE = "absolute_above_1000"
    ABOVE_EXTREME = "absolute_above_10000"
    STATISTIC = "statistic"
    UNSTABLE = "unstable"
    CTK = "ctk"
    RANK_NOVELTY = "rank_novelty"
    RANK_CTK = "rank_ctk"
    RANK_PRODUCT = "rank_product"
    LEAVE_ONE_OUT_RHO = "leave_one_out_rho"
    INFLUENCE = "influence"
    INFLUENCE_RANK = "influence_rank"
    LEVERAGE = "leverage"
    COOK_DISTANCE_LIKE = "cook_distance_like"
    PAIRS = "pairs"
    TOTAL_TRIALS = "total_trials"
    MEAN_TRIALS = "mean_trials"
    DOSE_CODE = "dose_code"
    SEGMENT = "segment"
    INCREMENT = "increment"
    PER_UNIT = "per_ten_doses"
    PER_UNIT_LOW = "per_ten_doses_low"
    PER_UNIT_HIGH = "per_ten_doses_high"
    CTK_TOP_LOW = "ctk_top_dose_ci_low"
    CTK_TOP_HIGH = "ctk_top_dose_ci_high"
    NATURAL_CTK = "natural_ctk"
    ONSET_MEAN = "onset_mean"
    ONSET_INTERVAL = "onset_interval"
    RESPONSE_CLASS = "response_class"
    CONFIRMATORY_CTK = "confirmatory_ctk"
    SENSITIVITY = "sensitivity"
    OMITTED_SEED = "omitted_seed"
    MAX_LEARNER = "max_learner"
    MAX_CONDITION = "max_condition"
    MACRO_FPR = "macro_fpr"
    MACRO_DEVIATION = "macro_deviation"
    CLIENT_LEARNER = "client_learner"
    CLIENT_CONDITION = "client_condition"
    CLIENT_FPR = "client_fpr"
    VALIDATION_DETAIL = "validation_detail"
    CONFIRMATORY_NOVELTY = "novelty_confirmatory"
    DOSE_NOVELTY = "novelty_dose_runs"
    OUTCOME = "outcome"
    PREDICTOR = "predictor"
    RHO = "spearman_rho"
    FIT_LEVEL = "fit_level"
    CURVE = "curve"
    UNITS = "units"
    AIC = "aic_"
    CV_MSE = "cross_validation_mse_"
    EMAX = "emax"
    ED50 = "ed50"
    LOG_SLOPE = "log_slope"
    EMAX_LOW = "emax_low"
    EMAX_HIGH = "emax_high"
    ED50_LOW = "ed50_low"
    ED50_HIGH = "ed50_high"
    ED50_BEYOND_TOP = "probability_ed50_beyond_top_dose"
    ED50_AT_BOUND = "probability_ed50_at_bound"
    ED50_IDENTIFIED = "ed50_identified"
    EQUIVALENT_DOSE = "equivalent_effective_dose"
    EQUIVALENT_LOW = "equivalent_effective_dose_low"
    EQUIVALENT_HIGH = "equivalent_effective_dose_high"
    EQUIVALENT_BEYOND_TOP = "probability_equivalent_dose_beyond_top_dose"
    VARIANCE_BETWEEN = "variance_between_family"
    VARIANCE_WITHIN = "variance_within_seed"
    ICC = "icc_family"
    ICC_LOW = "icc_low"
    ICC_HIGH = "icc_high"
    ETA_SQUARED = "eta_squared_family"
    PLACEBO_EFFECT = "placebo_effect"
    CTK_MINUS_PLACEBO = "ctk_minus_placebo"
    CTK_MEAN = "ctk_mean"
    CTK_TRIMMED = "ctk_trimmed_mean"
    CTK_MEDIAN = "ctk_median"
    TRIMMED_MINUS_MEAN = "trimmed_minus_mean"
    MEDIAN_MINUS_MEAN = "median_minus_mean"
    REALLOCATED = "reallocated"
    NEED = "need"
    REALLOCATED_SHARE = "reallocated_share"
    IS_REALLOCATED = "is_reallocated"
    PEERS = "peer_count"
    SUBSTANTIAL_PEERS = "substantial_peer_count"
    TOP_SHARE = "top_share"
    PLACEBO_FAMILY = "placebo_family"
    CENTROID_DISTANCE = "centroid_distance"
    NEAREST_KNOWN_DISTANCE = "nearest_known_distance"
    PLACEBO_RANK = "placebo_rank"
    HIDDEN_PEER_FIT = "hidden_peer_fit"
    PLACEBO_PEER_FIT = "placebo_peer_fit"
    FIT_RATIO = "fit_ratio"
    GATE = "gate"
    STRATUM = "stratum"
    CELLS = "cells"
    EQUIVALENT = "equivalent"
    BEYOND_MEAN = "ctk_minus_placebo_mean"
    BEYOND_LOW = "ctk_minus_placebo_low"
    BEYOND = "beyond"
    SLOPE = "slope"
    SLOPE_LOW = "slope_low"
    SLOPE_HIGH = "slope_high"
    INTERCEPT = "intercept"
    OTHER_SUFFIX = "_not_reallocated"
    MEAN_SUFFIX = "_mean"
    LOW_SUFFIX = "_low"
    HIGH_SUFFIX = "_high"
    SEEDS_SUFFIX = "_seeds"
    POSITIVE_SUFFIX = "_positive_count"
    PEER_SUPPORT = "peer_support"
    TARGET_SUPPORT_PRESENT = "target_support_peer_present"
    TARGET_SUPPORT_FULL = "target_support_full"
    CENTRAL_FULL_RECALL = "central_full_recall"
    POOLING = "pooling"
    TOTAL = "total"
    HEADROOM = "headroom"
    RESIDUAL_GAP = "residual_gap"
    FULL_CENTRAL = "full_central"
    FULL_LINEAR = "full_linear"
    FULL_TREES = "full_trees"
    POOR_CLASSES = "poor_class_count"
    CLASSES = "class_count"
    LABEL_COUNT = "label_count"
    LABELS = "labels"
    LOG_ROWS = "log_rows"
    LARGE_FAMILY_CTK = "large_family_ctk"


class InfluenceStatistic(StrEnum):
    RHO_ALL = "rho-all-families"
    RHO_STABLE = "rho-stable-families"
    JACKKNIFE_SE = "jackknife-se"
    JACKKNIFE_BIAS_CORRECTED = "jackknife-bias-corrected-rho"
    LEAVE_ONE_OUT_MIN = "leave-one-out-rho-min"
    LEAVE_ONE_OUT_MEDIAN = "leave-one-out-rho-median"
    LEAVE_ONE_OUT_MAX = "leave-one-out-rho-max"
    WEIGHTED_SEED_COUNT = "weighted-rho-seed-count"
    WEIGHTED_SQRT_TRIALS = "weighted-rho-sqrt-total-trials"
    WEIGHTED_INVERSE_VARIANCE = "weighted-rho-inverse-variance"
    SEED_RHO = "per-seed-rho"
    SEED_PAIR_MIN = "seed-pair-rank-rho-min"
    SEED_PAIR_MEDIAN = "seed-pair-rank-rho-median"
    SEED_PAIR_MEAN = "seed-pair-rank-rho-mean"
    SEED_PAIR_MAX = "seed-pair-rank-rho-max"
    SEED_PAIR_NEGATIVE = "seed-pair-negative-count"
    KENDALL_W = "kendall-w"
    KENDALL_IMPLIED_RHO = "kendall-implied-mean-rho"
    KENDALL_CHI2 = "kendall-chi2"
    KENDALL_P = "kendall-p"
    VARIANCE_BETWEEN = "variance-between-families"
    VARIANCE_WITHIN = "mean-within-family-variance"
    ERROR_VARIANCE = "mean-error-variance-of-mean"
    VARIANCE_RELIABILITY = "variance-reliability"
    SPLIT_HALF_RELIABILITY = "split-half-rank-reliability"
    DISATTENUATED_VARIANCE = "disattenuated-rho-variance-reliability"
    DISATTENUATED_RANK = "disattenuated-rho-rank-reliability"


class DiagnosticSeed(IntEnum):
    INFLUENCE = 20260925
    DOSE = 20260925
    ASSOCIATION = 20260925
    CONTROLS = 20240501
    SLOPE = 1
    TAXONOMY = 7
    RANK_CONCORDANCE = 3


class DiagnosticResamples(IntEnum):
    INFLUENCE = 10000
    SPLIT_HALF = 2000
    DOSE_FIT = 2000
    SLOPE = 2000
    RANK_CONCORDANCE = 2000
    TAXONOMY = 4000


class DiagnosticLimit(IntEnum):
    CLIENT_SEEDS = 5
    FIT_SEEDS = 4
    DOSE_UNIT = 10
    ISOTONIC_DECIMALS = 10
    EARLY_ONSET = 25
    PEER_MIN_ROWS = 30
    POOR_CLASSES = 2
    EMAX_EVALUATIONS = 20000


class KendallConstant(IntEnum):
    NUMERATOR = 12
    CUBE = 3


class DoseCode(IntEnum):
    NATURAL = -1


class DoseFitLevel(StrEnum):
    FAMILY_MACRO = "family-macro"
    FAMILY = "family"


class DoseModel(StrEnum):
    LOG_LINEAR = "log"
    EMAX = "emax"
    ISOTONIC = "iso"


class DoseResponseClass(StrEnum):
    NONRESPONSIVE = "nonresponsive"
    EARLY = "early(<=25)"
    LATE = "late(50-200)"


class DoseRole(StrEnum):
    PRIMARY = "PRIMARY"
    SECONDARY = "secondary"


class EmaxBound(float, Enum):
    START_FLOOR = 0.01
    TOP_LOW = -1.0
    TOP_HIGH = 5.0
    HALF_LOW = 1e-3
    HALF_HIGH = 1e5
    HALF_AT_BOUND = 9e4


class EmaxStart(IntEnum):
    HALF_5 = 5
    HALF_25 = 25
    HALF_100 = 100
    HALF_400 = 400
    HALF_2000 = 2000


class ControlArm(StrEnum):
    PLACEBO = "PL"
    PRESENT_MEAN = "P_mean"
    PRESENT_TRIMMED = "P_trim"
    PRESENT_MEDIAN = "P_med"
    ABSENT_MEAN = "A_mean"
    ABSENT_TRIMMED = "A_trim"
    ABSENT_MEDIAN = "A_med"


class PeerShare(float, Enum):
    SINGLE = 0.9
    DOMINANT = 0.6


class ReallocationStratum(StrEnum):
    REALLOCATED = "realloc"
    NOT_REALLOCATED = "norealloc"
    DIFFERENCE = "diff(re-no)"


class SupportStratum(StrEnum):
    SINGLE = "single-peer(>=90%)"
    DOMINANT = "dominant(60-90%)"
    SPREAD = "spread(<60%)"
    SINGLE_PEER = "single>=0.9"
    MULTI_PEER = "multi<0.9"


class TaxonomyLabel(StrEnum):
    EXPOSURE_LIMITED = "exposure_limited"
    REPRESENTATION_LIMITED = "representation_limited"
    POOR_FULL_SINGLE_CLASS = "poor_full_single_class"
    LOW_HEADROOM = "low_headroom"
    POOLING_RESPONSIVE = "pooling_responsive"
    NEGATIVE_TRANSFER_SENSITIVE = "negative_transfer_sensitive"
    EXPOSURE_LIMITED_INTERVAL = "exposure_limited_ci"
    NEGATIVE_TRANSFER_INTERVAL = "negative_transfer_sensitive_ci"
    POOLING_RESPONSIVE_INTERVAL = "pooling_responsive_ci"


class OperatingReading(StrEnum):
    CALIBRATED = "calibrated"
    EQUAL_TEST_FPR = "equal-test-fpr"
    ABSENT_REFERENCE_THRESHOLD = "absent-reference-threshold"


class ScoreMagnitude(float, Enum):
    LARGE = 1e3
    EXTREME = 1e4


class StudyName(StrEnum):
    PERMUTATION_CONTROL = "permutation-control"
    LARGE_FAMILY = "large-family"
    EXACT_DOSE = "exact-dose"
    PLACEBO_CONTROLS = "placebo-controls"
    MATCHED_REPLACEMENT = "matched-replacement"
    TEMPORAL = "temporal"
    REPRESENTATION = "representation"
    DIAGNOSTICS = "diagnostics"
