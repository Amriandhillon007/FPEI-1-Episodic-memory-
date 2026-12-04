"""Architecture-only MLP with dendritic-inspired binary branch gates.

No dataset loading, training loop, or experiment execution is included.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from enum import Enum
from math import isfinite
from typing import Final

import torch
from torch import Tensor, nn


class GateMode(str, Enum):
    """Training-time gate behavior; every mode uses binary gates at inference."""

    STRAIGHT_THROUGH = "straight_through"
    RELAXED = "relaxed"


@dataclass(frozen=True)
class MLPConfig:
    """Adjustable input, hidden-stage, output, and gate configuration.

    `gated_stages` uses one-based hidden-stage numbers. The 784-input, 10-output
    defaults are the proposed MNIST-shaped example, not fixed requirements.
    """

    input_features: int = 784
    hidden_features: tuple[int, ...] = (256, 256, 128, 128)
    output_classes: int = 10
    gated_stages: tuple[int, ...] = (2, 4)
    branch_count: int = 4
    gate_thresholds: tuple[float, ...] | None = None
    gate_mode: GateMode | str = GateMode.STRAIGHT_THROUGH

    def __post_init__(self) -> None:
        if self.input_features < 1:
            raise ValueError("input_features must be positive.")
        if not self.hidden_features or any(width < 1 for width in self.hidden_features):
            raise ValueError("hidden_features must contain positive widths.")
        if self.output_classes < 1:
            raise ValueError("output_classes must be positive.")
        if self.branch_count < 1:
            raise ValueError("branch_count must be positive.")
        if len(set(self.gated_stages)) != len(self.gated_stages):
            raise ValueError("gated_stages must not contain duplicates.")
        if any(
            stage < 1 or stage > len(self.hidden_features)
            for stage in self.gated_stages
        ):
            raise ValueError("gated_stages must identify existing one-based stages.")

        try:
            normalized_mode = GateMode(self.gate_mode)
        except ValueError as error:
            raise ValueError(f"Unsupported gate mode: {self.gate_mode!r}") from error
        object.__setattr__(self, "gate_mode", normalized_mode)

        if len(self.thresholds) != self.branch_count:
            raise ValueError("Provide one gate threshold per branch.")
        if any(
            not isfinite(value) or value < 0.0 or value > 1.0
            for value in self.thresholds
        ):
            raise ValueError("Gate thresholds must be finite values in [0, 1].")

    @property
    def thresholds(self) -> tuple[float, ...]:
        if self.gate_thresholds is not None:
            return self.gate_thresholds
        return (0.5,) * self.branch_count


_PRESET_WIDTHS: Final[dict[str, tuple[int, ...]]] = {
    "small": (128, 128),
    "medium": (256, 256, 128, 128),
    "deep": (384, 384, 256, 256, 128, 128),
    "extended": (512, 512, 384, 384, 256, 256, 128, 128),
}


def architecture_config(
    preset: str = "medium",
    *,
    input_features: int = 784,
    output_classes: int = 10,
    branch_count: int = 4,
    gate_thresholds: tuple[float, ...] | None = None,
    gate_mode: GateMode | str = GateMode.STRAIGHT_THROUGH,
) -> MLPConfig:
    """Create the proposed architecture presets with alternating stages."""
    try:
        hidden_features = _PRESET_WIDTHS[preset]
    except KeyError as error:
        choices = ", ".join(_PRESET_WIDTHS)
        raise ValueError(f"Unknown preset {preset!r}; choose from {choices}.") from error

    gated_stages = tuple(range(2, len(hidden_features) + 1, 2))
    return MLPConfig(
        input_features=input_features,
        hidden_features=hidden_features,
        output_classes=output_classes,
        gated_stages=gated_stages,
        branch_count=branch_count,
        gate_thresholds=gate_thresholds,
        gate_mode=gate_mode,
    )


class DendriticGatedBlock(nn.Module):
    """Branch transforms, binary branch gates, and somatic integration.

    Branch responses are computed before their gates are applied, matching the
    proposed branch-response/integration equation. This gates contributions;
    it does not yet skip the branch's computation.
    """

    def __init__(
        self,
        input_features: int,
        output_features: int,
        *,
        branch_count: int,
        thresholds: tuple[float, ...],
        gate_mode: GateMode,
    ) -> None:
        super().__init__()
        self.gate_mode = gate_mode
        self.branches = nn.ModuleList(
            nn.Linear(input_features, output_features)
            for _ in range(branch_count)
        )
        self.gate_scores = nn.Linear(input_features, branch_count)
        self.register_buffer(
            "thresholds",
            torch.tensor(thresholds, dtype=torch.float32),
        )
        self.branch_activation = nn.GELU()
        self.somatic_activation = nn.GELU()

    def forward(self, inputs: Tensor) -> tuple[Tensor, Tensor]:
        probabilities = torch.sigmoid(self.gate_scores(inputs))
        hard_gates = (probabilities >= self.thresholds).to(dtype=inputs.dtype)

        if not self.training:
            gates = hard_gates
        elif self.gate_mode is GateMode.STRAIGHT_THROUGH:
            gates = hard_gates - probabilities.detach() + probabilities
        else:
            gates = probabilities

        branch_responses = torch.stack(
            [self.branch_activation(branch(inputs)) for branch in self.branches],
            dim=1,
        )
        integrated = (branch_responses * gates.unsqueeze(-1)).sum(dim=1)
        return self.somatic_activation(integrated), hard_gates


class DendriticGatedMLP(nn.Module):
    """Configurable MLP with ordinary and dendritic-inspired hidden stages."""

    def __init__(self, config: MLPConfig) -> None:
        super().__init__()
        self.config = config
        gated_stages = set(config.gated_stages)
        stages: list[nn.Module] = []
        input_width = config.input_features

        for stage_number, output_width in enumerate(config.hidden_features, start=1):
            if stage_number in gated_stages:
                stage = DendriticGatedBlock(
                    input_width,
                    output_width,
                    branch_count=config.branch_count,
                    thresholds=config.thresholds,
                    gate_mode=GateMode(config.gate_mode),
                )
            else:
                stage = nn.Sequential(
                    nn.Linear(input_width, output_width),
                    nn.GELU(),
                )
            stages.append(stage)
            input_width = output_width

        self.stages = nn.ModuleList(stages)
        self.output_layer = nn.Linear(input_width, config.output_classes)

    def _flatten_and_validate(self, inputs: Tensor) -> Tensor:
        if inputs.ndim > 2:
            inputs = torch.flatten(inputs, start_dim=1)
        if inputs.ndim != 2 or inputs.shape[1] != self.config.input_features:
            raise ValueError(
                "Expected a batch with "
                f"{self.config.input_features} flattened features; "
                f"received shape {tuple(inputs.shape)}."
            )
        return inputs

    def forward_with_gates(self, inputs: Tensor) -> tuple[Tensor, tuple[Tensor, ...]]:
        hidden = self._flatten_and_validate(inputs)
        gate_trace: list[Tensor] = []

        for stage in self.stages:
            if isinstance(stage, DendriticGatedBlock):
                hidden, hard_gates = stage(hidden)
                gate_trace.append(hard_gates)
            else:
                hidden = stage(hidden)

        return self.output_layer(hidden), tuple(gate_trace)

    def forward(self, inputs: Tensor) -> Tensor:
        logits, _ = self.forward_with_gates(inputs)
        return logits


class PlainMLP(nn.Module):
    """Ordinary MLP control with configurable widths and no branch gates."""

    def __init__(self, config: MLPConfig) -> None:
        super().__init__()
        layers: list[nn.Module] = []
        input_width = config.input_features
        for output_width in config.hidden_features:
            layers.extend((nn.Linear(input_width, output_width), nn.GELU()))
            input_width = output_width
        self.features = nn.Sequential(*layers)
        self.output_layer = nn.Linear(input_width, config.output_classes)
        self.config = config

    def forward(self, inputs: Tensor) -> Tensor:
        if inputs.ndim > 2:
            inputs = torch.flatten(inputs, start_dim=1)
        if inputs.ndim != 2 or inputs.shape[1] != self.config.input_features:
            raise ValueError(
                "Expected a batch with "
                f"{self.config.input_features} flattened features; "
                f"received shape {tuple(inputs.shape)}."
            )
        return self.output_layer(self.features(inputs))


def count_parameters(model: nn.Module) -> int:
    """Count trainable parameters without running a forward pass."""
    return sum(
        parameter.numel()
        for parameter in model.parameters()
        if parameter.requires_grad
    )


def _configured_parameter_count(
    config: MLPConfig,
    *,
    include_gates: bool,
) -> int:
    total = 0
    input_width = config.input_features
    gated_stages = set(config.gated_stages) if include_gates else set()

    for stage_number, output_width in enumerate(config.hidden_features, start=1):
        if stage_number in gated_stages:
            total += config.branch_count * (input_width + 1) * output_width
            total += config.branch_count * (input_width + 1)
        else:
            total += (input_width + 1) * output_width
        input_width = output_width

    return total + (input_width + 1) * config.output_classes


@dataclass(frozen=True)
class ParameterMatch:
    """Plain-control widths selected to approach the gated model's size."""

    config: MLPConfig
    gated_parameters: int
    plain_parameters: int
    relative_difference: float


def parameter_matched_plain_config(gated_config: MLPConfig) -> ParameterMatch:
    """Find same-depth ordinary widths closest to the gated model's parameter count.

    Widths are uniformly scaled and rounded, then searched deterministically.
    This constructs a comparison configuration only; it does not train or run
    either network.
    """
    target = _configured_parameter_count(gated_config, include_gates=True)
    low = 0.0
    high = 1.0
    best: tuple[float, MLPConfig, int] | None = None

    def candidate(scale: float) -> tuple[MLPConfig, int]:
        widths = tuple(
            max(1, round(width * scale))
            for width in gated_config.hidden_features
        )
        plain_config = replace(
            gated_config,
            hidden_features=widths,
            gated_stages=(),
        )
        parameter_count = _configured_parameter_count(
            plain_config,
            include_gates=False,
        )
        return plain_config, parameter_count

    minimum_config, minimum_count = candidate(0.0)
    if minimum_count > target:
        raise ValueError("The gated model is smaller than the minimum plain control.")
    best = (abs(target - minimum_count), minimum_config, minimum_count)

    while candidate(high)[1] < target:
        high *= 2.0

    for _ in range(48):
        scale = (low + high) / 2.0
        plain_config, parameter_count = candidate(scale)
        difference = abs(target - parameter_count)
        if best is None or difference < best[0]:
            best = (difference, plain_config, parameter_count)
        if parameter_count < target:
            low = scale
        else:
            high = scale

    assert best is not None
    return ParameterMatch(
        config=best[1],
        gated_parameters=target,
        plain_parameters=best[2],
        relative_difference=best[0] / target,
    )


def build_medium_network(
    *,
    input_features: int = 784,
    output_classes: int = 10,
    gate_mode: GateMode | str = GateMode.STRAIGHT_THROUGH,
) -> DendriticGatedMLP:
    """Build the illustrative 784 → 256 → 256 → 128 → 128 → 10 network."""
    config = architecture_config(
        "medium",
        input_features=input_features,
        output_classes=output_classes,
        gate_mode=gate_mode,
    )
    return DendriticGatedMLP(config)


def build_cifar100_network(
    *,
    gate_mode: GateMode | str = GateMode.STRAIGHT_THROUGH,
) -> DendriticGatedMLP:
    """Build the medium MLP for 32x32 RGB images and 100 CIFAR classes."""
    return build_medium_network(
        input_features=3 * 32 * 32,
        output_classes=100,
        gate_mode=gate_mode,
    )
