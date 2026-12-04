"""Short CIFAR-100 training demonstration for the dendritic-gated MLP.

This is a functionality smoke test on a deterministic subset, not a benchmark.
It uses only the CIFAR-100 training split and does not download data.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import torch
from torch import nn
from torch.utils.data import DataLoader, Subset
from torchvision import datasets, transforms

if __package__:
    from .dendritic_gated_mlp import build_cifar100_network
else:
    from dendritic_gated_mlp import build_cifar100_network


def _parameter_norm(parameters: list[torch.Tensor]) -> float:
    squared_norm = sum(
        float(parameter.detach().pow(2).sum().item())
        for parameter in parameters
    )
    return math.sqrt(squared_norm)


def _gradient_norm(module: nn.Module) -> float:
    gradients = [
        parameter.grad
        for parameter in module.parameters()
        if parameter.grad is not None
    ]
    return _parameter_norm(gradients) if gradients else 0.0


def _load_training_subset(
    data_dir: Path,
    *,
    sample_count: int,
    batch_size: int,
    seed: int,
) -> DataLoader:
    if sample_count < 1:
        raise ValueError("sample_count must be positive.")
    if batch_size < 1:
        raise ValueError("batch_size must be positive.")

    transform = transforms.Compose(
        (
            transforms.ToTensor(),
            transforms.Normalize(
                mean=(0.5071, 0.4867, 0.4408),
                std=(0.2675, 0.2565, 0.2761),
            ),
        )
    )
    dataset = datasets.CIFAR100(
        root=str(data_dir),
        train=True,
        download=False,
        transform=transform,
    )
    if sample_count > len(dataset):
        raise ValueError(
            f"sample_count ({sample_count}) exceeds training examples "
            f"({len(dataset)})."
        )

    selector = torch.Generator().manual_seed(seed)
    indices = torch.randperm(len(dataset), generator=selector)[:sample_count].tolist()
    subset = Subset(dataset, indices)
    loader_generator = torch.Generator().manual_seed(seed + 1)
    return DataLoader(
        subset,
        batch_size=batch_size,
        shuffle=True,
        num_workers=0,
        generator=loader_generator,
        drop_last=False,
    )


def run_demo(args: argparse.Namespace) -> dict[str, object]:
    if args.steps < 1:
        raise ValueError("steps must be positive.")
    if args.learning_rate <= 0.0:
        raise ValueError("learning_rate must be positive.")
    if args.threads < 1:
        raise ValueError("threads must be positive.")

    torch.manual_seed(args.seed)
    torch.set_num_threads(args.threads)
    device = torch.device("cpu")
    loader = _load_training_subset(
        args.data_dir,
        sample_count=args.samples,
        batch_size=args.batch_size,
        seed=args.seed,
    )
    if args.steps > len(loader):
        raise ValueError(
            f"Requested {args.steps} steps, but the selected subset provides "
            f"only {len(loader)} batches."
        )

    model = build_cifar100_network().to(device)
    model.train()
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=args.learning_rate,
        weight_decay=args.weight_decay,
    )
    criterion = nn.CrossEntropyLoss()
    stage_parameters = [
        [parameter.detach().clone() for parameter in stage.parameters()]
        for stage in model.stages
    ]
    output_parameters = [
        parameter.detach().clone()
        for parameter in model.output_layer.parameters()
    ]

    history: list[dict[str, float | int]] = []
    for step, (images, labels) in enumerate(loader, start=1):
        if step > args.steps:
            break
        images = images.to(device)
        labels = labels.to(device)
        optimizer.zero_grad(set_to_none=True)

        logits, gate_trace = model.forward_with_gates(images)
        loss = criterion(logits, labels)
        loss.backward()

        gradient_norms = [
            _gradient_norm(stage)
            for stage in model.stages
        ]
        output_gradient_norm = _gradient_norm(model.output_layer)
        optimizer.step()

        accuracy = (logits.argmax(dim=1) == labels).float().mean().item()
        gate_open_rates = [gate.float().mean().item() for gate in gate_trace]
        record: dict[str, float | int] = {
            "step": step,
            "loss": float(loss.item()),
            "accuracy": float(accuracy),
            "stage_2_gate_open_rate": float(gate_open_rates[0]),
            "stage_4_gate_open_rate": float(gate_open_rates[1]),
            "stage_1_gradient_norm": float(gradient_norms[0]),
            "stage_2_gradient_norm": float(gradient_norms[1]),
            "stage_3_gradient_norm": float(gradient_norms[2]),
            "stage_4_gradient_norm": float(gradient_norms[3]),
            "output_gradient_norm": float(output_gradient_norm),
        }
        history.append(record)
        print(
            f"[step {step:02d}/{args.steps}] "
            f"loss={loss.item():.4f} accuracy={accuracy:.3f} "
            f"gate-open(stage2/stage4)="
            f"{gate_open_rates[0]:.3f}/{gate_open_rates[1]:.3f}"
        )

    stage_weight_deltas: dict[str, float] = {}
    for stage_number, (stage, initial_parameters) in enumerate(
        zip(model.stages, stage_parameters),
        start=1,
    ):
        deltas = [
            parameter.detach() - initial
            for parameter, initial in zip(stage.parameters(), initial_parameters)
        ]
        stage_weight_deltas[f"stage_{stage_number}"] = _parameter_norm(deltas)
    output_deltas = [
        parameter.detach() - initial
        for parameter, initial in zip(model.output_layer.parameters(), output_parameters)
    ]
    stage_weight_deltas["output"] = _parameter_norm(output_deltas)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    plot_path = args.output_dir / "training_dynamics.png"
    checkpoint_path = args.output_dir / "checkpoint.pt"
    model_config = {
        "input_features": model.config.input_features,
        "hidden_features": list(model.config.hidden_features),
        "output_classes": model.config.output_classes,
        "gated_stages": list(model.config.gated_stages),
        "branch_count": model.config.branch_count,
        "gate_thresholds": list(model.config.thresholds),
        "gate_mode": model.config.gate_mode.value,
    }
    torch.save(
        {
            "model_state_dict": model.state_dict(),
            "optimizer_state_dict": optimizer.state_dict(),
            "model_config": model_config,
            "seed": args.seed,
            "steps": len(history),
        },
        checkpoint_path,
    )

    steps = [int(item["step"]) for item in history]
    figure, axes = plt.subplots(2, 2, figsize=(12, 8), constrained_layout=True)
    figure.suptitle("CIFAR-100 dendritic-gated MLP: training smoke test")
    axes[0, 0].plot(steps, [float(item["loss"]) for item in history], marker="o")
    axes[0, 0].set_title("Training loss")
    axes[0, 0].set_xlabel("Update")
    axes[0, 0].set_ylabel("Cross-entropy")
    axes[0, 1].plot(
        steps,
        [float(item["accuracy"]) for item in history],
        marker="o",
        color="tab:green",
    )
    axes[0, 1].set_title("Training-batch accuracy")
    axes[0, 1].set_xlabel("Update")
    axes[0, 1].set_ylabel("Fraction correct")
    axes[0, 1].set_ylim(0, 1)
    axes[1, 0].plot(
        steps,
        [float(item["stage_2_gate_open_rate"]) for item in history],
        marker="o",
        label="Gated stage 2",
    )
    axes[1, 0].plot(
        steps,
        [float(item["stage_4_gate_open_rate"]) for item in history],
        marker="o",
        label="Gated stage 4",
    )
    axes[1, 0].set_title("Fraction of binary gates open")
    axes[1, 0].set_xlabel("Update")
    axes[1, 0].set_ylabel("Open-gate fraction")
    axes[1, 0].set_ylim(0, 1)
    axes[1, 0].legend()
    axes[1, 1].bar(
        list(stage_weight_deltas),
        list(stage_weight_deltas.values()),
        color="tab:purple",
    )
    axes[1, 1].set_title("Parameter change from initialization")
    axes[1, 1].set_ylabel("L2 norm of weight/bias delta")
    axes[1, 1].tick_params(axis="x", rotation=25)
    figure.savefig(plot_path, dpi=150)
    plt.close(figure)

    report: dict[str, object] = {
        "status": "training_functionality_smoke_test",
        "warning": (
            "Small training subset; metrics are not a benchmark or a "
            "generalization estimate."
        ),
        "dataset": "CIFAR-100 train split only",
        "device": str(device),
        "seed": args.seed,
        "samples": args.samples,
        "batch_size": args.batch_size,
        "steps": len(history),
        "gate_mode": "straight_through during training; binary at inference",
        "history": history,
        "parameter_delta_l2": stage_weight_deltas,
        "visualization": str(plot_path),
        "checkpoint": str(checkpoint_path),
    }
    report_path = args.output_dir / "training_metrics.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Layer parameter changes: {stage_weight_deltas}")
    print(f"Training visualization: {plot_path}")
    print(f"Model checkpoint: {checkpoint_path}")
    print(f"Training report: {report_path}")
    return report


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run a short CIFAR-100 training functionality demo."
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path("data/vision/cifar100"),
        help="Local CIFAR-100 root; downloads are disabled.",
    )
    parser.add_argument("--samples", type=int, default=2560)
    parser.add_argument("--steps", type=int, default=20)
    parser.add_argument("--batch-size", type=int, default=128)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--learning-rate", type=float, default=1e-3)
    parser.add_argument("--weight-decay", type=float, default=1e-4)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("artifacts/cifar100_training_demo"),
    )
    return parser.parse_args()


if __name__ == "__main__":
    run_demo(_parse_args())
