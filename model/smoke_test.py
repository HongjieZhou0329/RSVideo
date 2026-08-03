from __future__ import annotations

import torch

from .config import RSVideoConfig
from .core import RSVideo
from .evidence import map_annotations_to_tokens, parse_evidence_tag
from .rewards import (
    compute_background_reward,
    compute_evidence_cost,
    compute_evidence_reward,
    compute_total_reward,
    grpo_advantages,
)


def run() -> None:
    """Exercise the complete core path with a tiny deterministic example."""

    torch.manual_seed(7)
    batch, length, dim = 2, 8, 16
    model = RSVideo(RSVideoConfig(hidden_dim=dim, num_heads=4)).eval()
    visual_tokens = torch.randn(batch, length, dim)
    question = torch.randn(batch, dim)
    raw_attention = torch.randn(2, batch, 3, length, length)
    visual_attentions = raw_attention.softmax(dim=-1)
    time_ids = torch.tensor(
        [[0, 0, 0, 0, 1, 1, 1, 1]], dtype=torch.long
    ).expand(batch, -1)
    region_ids = torch.tensor(
        [[0, 1, 2, 3, 0, 1, 2, 3]], dtype=torch.long
    ).expand(batch, -1)

    with torch.no_grad():
        first = model(
            visual_tokens,
            question,
            visual_attentions,
            time_ids,
            region_ids,
        )
        second = model(
            visual_tokens,
            question,
            visual_attentions,
            time_ids,
            region_ids,
        )

    budget = min(length, max(2, round(model.config.budget_ratio * length)))
    assert first.tokens.shape == (batch, budget, dim)
    assert torch.equal(first.tokens, second.tokens)
    assert bool(torch.isfinite(first.tokens).all())
    assert bool(torch.isfinite(first.scores).all())
    for batch_index in range(batch):
        local_count = int(first.num_local[batch_index])
        background_count = int(first.num_background[batch_index])
        assert local_count >= 1 and background_count >= 1
        assert local_count + background_count == budget
        selected = set(first.selected_indices[batch_index].tolist())
        residual = set(first.residual_indices[batch_index].tolist())
        assert not selected & residual
        assert selected | residual == set(range(length))

    parsed = parse_evidence_tag(
        "Evidence: T01/T01-R02/R03; Answer: C", num_frames=4, num_regions=5
    )
    invalid = parse_evidence_tag(
        "Evidence: T09-R02; Answer: C", num_frames=4, num_regions=5
    )
    assert parsed.valid and parsed.answer == "C"
    assert parsed.times == frozenset({1})
    assert parsed.regions == frozenset({2, 3})
    assert not invalid.valid

    target_mask = map_annotations_to_tokens(
        time_ids[0], region_ids[0], {1}, {2, 3}
    )
    evidence_reward = compute_evidence_reward(
        parsed.times, parsed.regions, {1}, {2, 3}
    )
    background_reward = compute_background_reward(
        first.residual_indices[0],
        target_mask,
        length,
        int(first.num_background[0]),
    )
    evidence_cost = compute_evidence_cost(
        parsed.times,
        parsed.regions,
        num_frames=4,
        num_regions=5,
        has_temporal=True,
        has_regional=True,
    )
    total_reward = compute_total_reward(
        answer_correct=True,
        evidence_valid=parsed.valid,
        evidence_reward=evidence_reward,
        background_reward=background_reward,
        evidence_cost=evidence_cost,
    )
    advantages = grpo_advantages(torch.tensor([total_reward, total_reward + 1.0]))
    assert bool(
        torch.isfinite(
            torch.tensor(
                [evidence_reward, background_reward, evidence_cost, total_reward]
            )
        ).all()
    )
    assert abs(float(advantages.mean())) < 1e-6
