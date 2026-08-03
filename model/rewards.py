from __future__ import annotations

from typing import TYPE_CHECKING, Iterable

if TYPE_CHECKING:
    from torch import Tensor

from .evidence import _validated_indices


def _coverage(predicted: Iterable[int], target: Iterable[int]) -> float:
    predicted_set = {int(value) for value in predicted}
    target_set = {int(value) for value in target}
    if not target_set:
        return 0.0
    return len(predicted_set & target_set) / len(target_set)


def compute_evidence_reward(
    predicted_times: Iterable[int],
    predicted_regions: Iterable[int],
    target_times: Iterable[int] | None,
    target_regions: Iterable[int] | None,
) -> float:
    """Compute temporal/regional annotation coverage over available dimensions."""

    rewards: list[float] = []
    if target_times is not None:
        rewards.append(_coverage(predicted_times, target_times))
    if target_regions is not None:
        rewards.append(_coverage(predicted_regions, target_regions))
    return sum(rewards) / len(rewards) if rewards else 0.0


def compute_background_reward(
    residual_indices: Tensor,
    target_mask: Tensor,
    length: int,
    num_background: int,
) -> float:
    """Reward routing non-target tokens through compact background slots."""

    import torch

    if target_mask.ndim != 1 or target_mask.dtype != torch.bool:
        raise ValueError("target_mask must be a one-dimensional Boolean tensor")
    if length <= 0 or target_mask.numel() != length:
        raise ValueError("length must match target_mask")
    if num_background <= 0:
        raise ValueError("num_background must be positive")
    if residual_indices.ndim != 1:
        raise ValueError("residual_indices must be one-dimensional")
    if residual_indices.device != target_mask.device:
        raise ValueError("residual_indices and target_mask must share a device")
    if residual_indices.is_floating_point():
        raise ValueError("residual_indices must be an integer tensor")
    residual_indices = torch.unique(residual_indices.long())
    if residual_indices.numel() and bool(
        ((residual_indices < 0) | (residual_indices >= length)).any()
    ):
        raise ValueError("residual_indices contains an out-of-range index")

    background_mask = ~target_mask
    background_count = int(background_mask.sum().item())
    routed_background = int(background_mask[residual_indices].sum().item())
    routing = routed_background / background_count if background_count else 0.0
    intensity = residual_indices.numel() / (length * num_background)
    return float(routing + intensity)


def compute_evidence_cost(
    predicted_times: Iterable[int],
    predicted_regions: Iterable[int],
    num_frames: int,
    num_regions: int,
    has_temporal: bool,
    has_regional: bool,
) -> float:
    """Measure evidence breadth over the annotation dimensions that are available."""

    if num_frames <= 0 or num_regions <= 0:
        raise ValueError("num_frames and num_regions must be positive")
    costs: list[float] = []
    if has_temporal:
        times = _validated_indices(predicted_times, "predicted_times") or set()
        costs.append(len(times) / num_frames)
    if has_regional:
        regions = _validated_indices(predicted_regions, "predicted_regions") or set()
        costs.append(len(regions) / num_regions)
    return sum(costs) / len(costs) if costs else 0.0


def compute_total_reward(
    answer_correct: bool,
    evidence_valid: bool,
    evidence_reward: float,
    background_reward: float,
    evidence_cost: float,
    lambda_answer: float = 1.0,
    lambda_evidence: float = 1.0,
    lambda_background: float = 1.0,
    lambda_cost: float = 0.1,
) -> float:
    """Combine answer and gated evidence-aware reward terms."""

    answer_value = 1.0 if answer_correct else 0.0
    gate = 1.0 if answer_correct and evidence_valid else 0.0
    return float(
        lambda_answer * answer_value
        + gate
        * (
            lambda_evidence * evidence_reward
            + lambda_background * background_reward
            - lambda_cost * evidence_cost
        )
    )


def grpo_advantages(returns: Tensor, eps: float = 1e-6) -> Tensor:
    """Normalize returns within one response group using population variance."""

    import torch

    if returns.ndim != 1 or returns.numel() == 0:
        raise ValueError("returns must be a non-empty one-dimensional tensor")
    if not returns.is_floating_point():
        returns = returns.float()
    return (returns - returns.mean()) / (returns.std(unbiased=False) + eps)
