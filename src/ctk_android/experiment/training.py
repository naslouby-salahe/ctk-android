import copy
import os
from dataclasses import dataclass, field

import numpy as np
import scipy.sparse as sp
import torch
from sklearn.ensemble import HistGradientBoostingClassifier
from torch import nn

from ctk_android import logs
from ctk_android.config import TrainingConfig
from ctk_android.enums import (
    Aggregation,
    ClientId,
    DeterminismSetting,
    Device,
    ErrorMessage,
    FailureReason,
    Learner,
    LogEvent,
    LogField,
    ModelFamily,
    OptimizationStatus,
    RowBlock,
    TemporalClientId,
    Tolerance,
    TrainingPhase,
)
from ctk_android.types import (
    AggregationRule,
    ClientIdentifier,
    CtkError,
    Epochs,
    EpochStat,
    FeatureCount,
    FeatureMatrix,
    FiniteParameters,
    FitTrace,
    InputTransform,
    LabelVector,
    LogitChunk,
    LogitVector,
    LossValue,
    ModelInputs,
    ProximalAnchor,
    ProximalStrength,
    RandomSeed,
    RoundIndex,
    RowCount,
    RowIndices,
    Scorer,
    SeedComponent,
    StateDict,
    Stepper,
    TrainingRecord,
    TrainingRows,
    TrainingTrace,
    TransformRule,
    WeightVector,
)


def configure_determinism() -> None:
    os.environ.setdefault(
        DeterminismSetting.CUBLAS_ENVIRONMENT, DeterminismSetting.CUBLAS_WORKSPACE
    )
    torch.use_deterministic_algorithms(True)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False


def resolve_device(requested: Device) -> Device:
    if requested is Device.CUDA and not torch.cuda.is_available():
        return Device.CPU
    return requested


@logs.step
def build_network(family: ModelFamily, features: FeatureCount, config: TrainingConfig) -> nn.Module:
    if family is ModelFamily.LINEAR:
        return nn.Linear(features, 1)
    layers: list[nn.Module] = []
    width = features
    for units in config.hidden_units:
        layers += [nn.Linear(width, units), nn.ReLU(), nn.Dropout(config.dropout)]
        width = units
    layers.append(nn.Linear(width, 1))
    return nn.Sequential(*layers)


@logs.step
def fit_transform(features: FeatureMatrix, rows: RowIndices, rule: TransformRule) -> InputTransform:
    block = sp.csr_matrix(features[rows], dtype=np.float64)
    columns = None
    if rule.min_prevalence is not None:
        prevalence = np.asarray((block > 0).sum(axis=0)).ravel() / rows.size
        columns = np.flatnonzero(prevalence >= rule.min_prevalence)
        block = sp.csr_matrix(block[:, columns])
    mean = np.asarray(block.mean(axis=0)).ravel()
    second = np.asarray(block.multiply(block).mean(axis=0)).ravel()
    spread = np.sqrt(np.maximum(second - mean**2, 0.0)) + Tolerance.STANDARD_DEVIATION_FLOOR
    return InputTransform(
        columns=columns, mean=mean.astype(np.float32), spread=spread.astype(np.float32)
    )


def input_width(features: FeatureMatrix, transform: InputTransform | None) -> FeatureCount:
    return features.shape[1] if transform is None else transform.mean.size


def model_inputs(
    features: FeatureMatrix, rows: RowIndices, transform: InputTransform | None
) -> ModelInputs:
    block = features[rows]
    if transform is not None and transform.columns is not None:
        block = block[:, transform.columns]
    dense = block.toarray() if sp.issparse(block) else np.asarray(block)
    values = dense.astype(np.float32)
    return values if transform is None else (values - transform.mean) / transform.spread


def _tensor(
    features: FeatureMatrix, rows: RowIndices, device: Device, transform: InputTransform | None
) -> torch.Tensor:
    return torch.as_tensor(model_inputs(features, rows, transform)).to(device)


def _optimizer(network: nn.Module, config: TrainingConfig) -> Stepper:
    return torch.optim.Adam(
        network.parameters(), lr=config.learning_rate, weight_decay=config.weight_decay
    )


def parameters_are_finite(network: nn.Module) -> FiniteParameters:
    flags = torch.stack([torch.isfinite(param).all() for param in network.parameters()])
    return flags.all().cpu().numpy().item()


def fit_epochs(
    network: nn.Module,
    features: FeatureMatrix,
    labels: LabelVector,
    rows: RowIndices,
    epochs: Epochs,
    config: TrainingConfig,
    seed: RandomSeed,
    device: Device,
    proximal: ProximalAnchor | None,
    transform: InputTransform | None,
) -> FitTrace:
    torch.default_generator.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    generator = torch.Generator().manual_seed(seed)
    inputs = _tensor(features, rows, device, transform)
    targets = torch.as_tensor(labels[rows].astype(np.float32)).to(device)
    network.to(device).train()
    optimizer = _optimizer(network, config)
    loss_fn = nn.BCEWithLogitsLoss()
    batches = -(-rows.size // config.batch_size)
    trace: list[EpochStat] = []
    for epoch in range(epochs):
        order = torch.randperm(rows.size, generator=generator).to(device)
        total = torch.zeros((), device=device)
        skipped = torch.zeros((), device=device, dtype=torch.int64)
        for start in range(0, rows.size, config.batch_size):
            batch = order[start : start + config.batch_size]
            optimizer.zero_grad()
            loss = loss_fn(network(inputs[batch]).squeeze(-1), targets[batch])
            if proximal is not None:
                penalty = sum(
                    ((param - proximal.state[name].to(device)) ** 2).sum()
                    for name, param in network.named_parameters()
                )
                loss = loss + 0.5 * proximal.strength * penalty
            loss.backward()
            optimizer.step()
            observed = loss.detach()
            finite = torch.isfinite(observed)
            total += torch.where(finite, observed, torch.zeros_like(observed))
            skipped += (~finite).to(torch.int64)
        broken = skipped.cpu().numpy().item()
        trace.append(
            EpochStat(
                epoch=epoch,
                loss=None if broken >= batches else total.cpu().numpy().item() / (batches - broken),
                nonfinite_batches=broken,
                parameters_finite=parameters_are_finite(network),
            )
        )
    network.eval()
    return tuple(trace)


def average_states(states: list[StateDict], weights: WeightVector) -> StateDict:
    normalised = torch.as_tensor((weights / weights.sum()).astype(np.float32))
    return {
        name: torch.stack(
            [state[name].to(Device.CPU) * normalised[index] for index, state in enumerate(states)]
        ).sum(dim=0)
        for name in states[0]
    }


def _robust(stack: torch.Tensor, rule: AggregationRule) -> torch.Tensor:
    if rule.rule is Aggregation.COORDINATE_MEDIAN:
        return stack.median(dim=0).values
    ordered = stack.sort(dim=0).values
    return ordered[rule.trim_per_side : stack.shape[0] - rule.trim_per_side].mean(dim=0)


def _robust_state(values: list[torch.Tensor], rule: AggregationRule) -> torch.Tensor:
    stack = torch.stack([value.to(Device.CPU) for value in values])
    if stack.dtype is torch.float32:
        return _robust(stack, rule)
    return _robust(stack.float(), rule).to(stack.dtype)


def robust_states(states: list[StateDict], rule: AggregationRule) -> StateDict:
    return {name: _robust_state([state[name] for state in states], rule) for name in states[0]}


@logs.step
def fit_trees(
    features: FeatureMatrix,
    labels: LabelVector,
    rows: RowIndices,
    config: TrainingConfig,
    seed: RandomSeed,
    transform: InputTransform | None,
) -> HistGradientBoostingClassifier:
    model = HistGradientBoostingClassifier(
        max_iter=config.trees.max_iter,
        max_depth=config.trees.max_depth,
        learning_rate=config.trees.learning_rate,
        random_state=seed,
    )
    model.fit(model_inputs(features, rows, transform), labels[rows])
    return model


def scorer_logits(scorer: Scorer, features: FeatureMatrix, rows: RowIndices) -> LogitVector:
    if scorer.trees is not None:
        return scorer.trees.decision_function(
            model_inputs(features, rows, scorer.transform)
        ).astype(np.float64)
    if scorer.network is None:
        raise ValueError(ErrorMessage.EMPTY_SCORER)
    scorer.network.to(scorer.device).eval()
    outputs: list[LogitChunk] = []
    with torch.no_grad():
        for start in range(0, rows.size, RowBlock.SCORING):
            chunk = _tensor(
                features, rows[start : start + RowBlock.SCORING], scorer.device, scorer.transform
            )
            outputs.append(scorer.network(chunk).squeeze(-1).cpu().numpy())
    return np.concatenate(outputs).astype(np.float64) if outputs else np.empty(0)


@dataclass(frozen=True)
class TrainingContext:
    features: FeatureMatrix
    labels: LabelVector
    config: TrainingConfig
    family: ModelFamily
    device: Device
    seed: RandomSeed
    transform_rule: TransformRule | None
    trace: TrainingTrace = field(default_factory=TrainingTrace)


def derive_seed(base: RandomSeed, *parts: SeedComponent) -> RandomSeed:
    return RandomSeed(np.random.SeedSequence([base, *parts]).generate_state(1)[0].item())


def _status(stat: EpochStat) -> OptimizationStatus:
    if stat.nonfinite_batches:
        return OptimizationStatus.NON_FINITE_LOSS
    if not stat.parameters_finite:
        return OptimizationStatus.NON_FINITE_PARAMETERS
    return OptimizationStatus.COMPLETED


def _records(
    trace: FitTrace,
    phase: TrainingPhase,
    client: ClientIdentifier | None,
    round_index: RoundIndex | None,
) -> list[TrainingRecord]:
    return [
        TrainingRecord(
            phase=phase,
            client=client,
            round=round_index,
            epoch=stat.epoch,
            loss=stat.loss,
            nonfinite_batches=stat.nonfinite_batches,
            parameters_finite=stat.parameters_finite,
            status=_status(stat),
        )
        for stat in trace
    ]


def learner_stream(learner: Learner) -> RandomSeed:
    return RandomSeed(list(Learner).index(learner) + 1)


def _require_both_classes(context: TrainingContext, rows: RowIndices) -> None:
    counts = np.bincount(context.labels[rows], minlength=2)
    if counts.min() < context.config.min_rows_per_class:
        raise CtkError(
            FailureReason.INSUFFICIENT_CALIBRATION,
            ErrorMessage.CLASS_COUNTS.format(counts=counts.tolist()),
        )


def _initial_network(
    context: TrainingContext, stream: RandomSeed, transform: InputTransform | None
) -> torch.nn.Module:
    torch.default_generator.manual_seed(derive_seed(context.seed, SeedComponent(stream)))
    return build_network(context.family, input_width(context.features, transform), context.config)


def _transform(context: TrainingContext, rows: RowIndices) -> InputTransform | None:
    rule = context.transform_rule
    return None if rule is None else fit_transform(context.features, rows, rule)


def train_scorer(
    context: TrainingContext,
    rows: RowIndices,
    epochs: Epochs,
    stream: RandomSeed,
    client: ClientIdentifier | None = None,
) -> Scorer:
    _require_both_classes(context, rows)
    transform = _transform(context, rows)
    if context.family is ModelFamily.GRADIENT_BOOSTED_TREES:
        trees = fit_trees(
            context.features,
            context.labels,
            rows,
            context.config,
            derive_seed(context.seed, SeedComponent(stream)),
            transform,
        )
        context.trace.record(
            [
                TrainingRecord(
                    phase=TrainingPhase.TREES,
                    client=client,
                    round=None,
                    epoch=trees.n_iter_,
                    loss=None,
                    nonfinite_batches=0,
                    parameters_finite=True,
                    status=OptimizationStatus.COMPLETED,
                )
            ]
        )
        return Scorer(
            family=context.family, network=None, trees=trees, device=Device.CPU, transform=transform
        )
    network = _initial_network(context, stream, transform)
    fitted = fit_epochs(
        network,
        context.features,
        context.labels,
        rows,
        epochs,
        context.config,
        derive_seed(context.seed, SeedComponent(stream), SeedComponent(1)),
        context.device,
        None,
        transform,
    )
    context.trace.record(_records(fitted, TrainingPhase.SCORER, client, None))
    return Scorer(
        family=context.family,
        network=network,
        trees=None,
        device=context.device,
        transform=transform,
    )


def pooled_rows(training: TrainingRows) -> RowIndices:
    return np.concatenate(
        [training[client] for client in (*ClientId, *TemporalClientId) if client in training]
    )


@logs.step
def train_federated(
    context: TrainingContext,
    training: TrainingRows,
    learner: Learner,
    strength: ProximalStrength,
    stream: RandomSeed,
    aggregation: AggregationRule | None = None,
) -> Scorer:
    if context.family is ModelFamily.GRADIENT_BOOSTED_TREES:
        raise CtkError(FailureReason.NOT_APPLICABLE_MODEL_FAMILY, ErrorMessage.PARAMETRIC_ONLY)
    for client in (*ClientId, *TemporalClientId):
        if client in training:
            _require_both_classes(context, training[client])
    transform = _transform(context, pooled_rows(training))
    global_net = _initial_network(context, stream, transform)
    weights = np.array(
        [training[client].size for client in (*ClientId, *TemporalClientId) if client in training],
        dtype=np.float64,
    )
    for round_index in range(context.config.federated_rounds):
        anchor = ProximalAnchor(
            state={k: v.detach().clone() for k, v in global_net.state_dict().items()},
            strength=strength,
        )
        states: list[StateDict] = []
        round_losses: list[LossValue | None] = []
        round_skipped: RowCount = 0
        for client_index, client in enumerate((*ClientId, *TemporalClientId)):
            if client not in training:
                continue
            local = copy.deepcopy(global_net)
            fitted = fit_epochs(
                local,
                context.features,
                context.labels,
                training[client],
                context.config.federated_local_epochs,
                context.config,
                derive_seed(
                    context.seed,
                    SeedComponent(stream),
                    SeedComponent(round_index),
                    SeedComponent(client_index),
                ),
                context.device,
                anchor if learner is Learner.FEDPROX else None,
                transform,
            )
            states.append({k: v.detach().cpu() for k, v in local.state_dict().items()})
            context.trace.record(
                _records(fitted, TrainingPhase.FEDERATED_CLIENT, client, round_index)
            )
            round_losses.append(fitted[-1].loss)
            round_skipped += sum(stat.nonfinite_batches for stat in fitted)
        global_net.load_state_dict(
            average_states(states, weights)
            if aggregation is None
            else robust_states(states, aggregation)
        )
        context.trace.record(
            [_round_record(global_net, round_index, round_losses, weights, round_skipped)]
        )
        logs.debug(
            LogEvent.FEDERATED_ROUND,
            {LogField.ROUND: round_index, LogField.LEARNER: learner, LogField.SEED: context.seed},
        )
    return Scorer(
        family=context.family,
        network=global_net,
        trees=None,
        device=context.device,
        transform=transform,
    )


def _round_record(
    network: torch.nn.Module,
    round_index: RoundIndex,
    client_losses: list[LossValue | None],
    weights: WeightVector,
    skipped: RowCount,
) -> TrainingRecord:
    losses = np.array([np.nan if loss is None else loss for loss in client_losses])
    valid = ~np.isnan(losses)
    finite = parameters_are_finite(network)
    if skipped:
        status = OptimizationStatus.NON_FINITE_LOSS
    elif not finite:
        status = OptimizationStatus.NON_FINITE_PARAMETERS
    else:
        status = OptimizationStatus.COMPLETED
    return TrainingRecord(
        phase=TrainingPhase.FEDERATED_GLOBAL,
        client=None,
        round=round_index,
        epoch=None,
        loss=np.average(losses[valid], weights=weights[valid]).item() if valid.any() else None,
        nonfinite_batches=skipped,
        parameters_finite=finite,
        status=status,
    )


def finetune(
    context: TrainingContext,
    scorer: Scorer,
    rows: RowIndices,
    epochs: Epochs,
    stream: RandomSeed,
    client: ClientIdentifier,
) -> Scorer:
    if scorer.network is None:
        raise CtkError(FailureReason.NOT_APPLICABLE_MODEL_FAMILY, ErrorMessage.FINETUNE_NETWORK)
    network = copy.deepcopy(scorer.network)
    fitted = fit_epochs(
        network,
        context.features,
        context.labels,
        rows,
        epochs,
        context.config,
        derive_seed(context.seed, SeedComponent(stream)),
        context.device,
        None,
        scorer.transform,
    )
    context.trace.record(_records(fitted, TrainingPhase.FINETUNE, client, None))
    return Scorer(
        family=context.family,
        network=network,
        trees=None,
        device=context.device,
        transform=scorer.transform,
    )
