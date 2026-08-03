from __future__ import annotations

import math

import torch
from torch import Tensor, nn
import torch.nn.functional as F

from .config import RSVideoConfig, RSVideoOutput


class RSVideo(nn.Module):
    def __init__(self, config: RSVideoConfig) -> None:
        super().__init__()
        self.config = config
        dim = config.hidden_dim

        self.visual_projection = nn.Linear(dim, dim, bias=False)
        self.question_projection = nn.Linear(dim, dim, bias=False)
        self.change_projection = nn.Linear(dim, dim, bias=False)

        allocator_hidden = max(32, dim // 2)
        self.budget_mlp = nn.Sequential(
            nn.Linear(dim + 4, allocator_hidden),
            nn.GELU(),
            nn.Linear(allocator_hidden, 2),
        )
        self.background_projection = nn.Linear(dim, dim, bias=False)
        self.background_slots = nn.Parameter(
            torch.empty(config.max_background_slots, dim)
        )
        nn.init.normal_(self.background_slots, std=0.02)
        self.background_attention = nn.MultiheadAttention(
            dim,
            config.num_heads,
            batch_first=True,
        )

    def _normalize(self, values: Tensor) -> Tensor:
        mean = values.mean(dim=-1, keepdim=True)
        std = values.std(dim=-1, keepdim=True, unbiased=False)
        return (values - mean) / (std + self.config.eps)

    def _validate_inputs(
        self,
        visual_tokens: Tensor,
        question: Tensor,
        visual_attentions: Tensor,
        time_ids: Tensor,
        region_ids: Tensor,
    ) -> tuple[int, int, int]:
        if visual_tokens.ndim != 3:
            raise ValueError(
                "visual_tokens must have shape [batch, length, hidden_dim], "
                f"got {tuple(visual_tokens.shape)}"
            )
        batch, length, dim = visual_tokens.shape
        if question.shape != (batch, dim):
            raise ValueError(
                f"question must have shape {(batch, dim)}, got {tuple(question.shape)}"
            )
        if dim != self.config.hidden_dim:
            raise ValueError(
                f"visual hidden dimension must be {self.config.hidden_dim}, got {dim}"
            )
        if not visual_tokens.is_floating_point() or not question.is_floating_point():
            raise ValueError("visual_tokens and question must be floating-point tensors")
        if visual_tokens.dtype != question.dtype:
            raise ValueError("visual_tokens and question must have the same dtype")
        if not visual_attentions.is_floating_point():
            raise ValueError("visual_attentions must be a floating-point tensor")
        expected_attention_tail = (batch, length, length)
        if (
            visual_attentions.ndim != 5
            or visual_attentions.shape[1] != batch
            or tuple(visual_attentions.shape[-2:]) != (length, length)
        ):
            raise ValueError(
                "visual_attentions must have shape "
                "[layers, batch, heads, length, length] with tail "
                f"{expected_attention_tail}, got {tuple(visual_attentions.shape)}"
            )
        if visual_attentions.shape[0] < 1 or visual_attentions.shape[2] < 1:
            raise ValueError("visual_attentions requires at least one layer and head")
        if time_ids.shape != (batch, length):
            raise ValueError(
                f"time_ids must have shape {(batch, length)}, got {tuple(time_ids.shape)}"
            )
        if region_ids.shape != (batch, length):
            raise ValueError(
                "region_ids must have shape "
                f"{(batch, length)}, got {tuple(region_ids.shape)}"
            )
        devices = {
            visual_tokens.device,
            question.device,
            visual_attentions.device,
            time_ids.device,
            region_ids.device,
        }
        if len(devices) != 1:
            raise ValueError("all RSVideo inputs must be on the same device")
        if time_ids.is_floating_point() or region_ids.is_floating_point():
            raise ValueError("time_ids and region_ids must be integer tensors")
        if bool((time_ids < 0).any()) or bool((region_ids < 0).any()):
            raise ValueError("time_ids and region_ids must be non-negative")
        return batch, length, dim

    def compute_evidence_scores(
        self,
        visual_tokens: Tensor,
        question: Tensor,
        visual_attentions: Tensor,
        time_ids: Tensor,
        region_ids: Tensor,
    ) -> dict[str, Tensor]:
        """Compute token saliency, relevance, change, and Cell-enhanced scores."""

        batch, length, _ = self._validate_inputs(
            visual_tokens,
            question,
            visual_attentions,
            time_ids,
            region_ids,
        )

        saliency = visual_attentions.mean(dim=(0, 2, 3)).to(
            dtype=visual_tokens.dtype
        )

        visual_rel = F.normalize(
            self.visual_projection(visual_tokens),
            dim=-1,
            eps=self.config.eps,
        )
        question_rel = F.normalize(
            self.question_projection(question),
            dim=-1,
            eps=self.config.eps,
        )
        relevance = (visual_rel * question_rel[:, None, :]).sum(dim=-1)

        change_features = F.normalize(
            self.change_projection(visual_tokens),
            dim=-1,
            eps=self.config.eps,
        )
        pairwise_similarity = torch.bmm(
            change_features,
            change_features.transpose(1, 2),
        )
        time_delta = (time_ids[:, :, None] - time_ids[:, None, :]).abs()
        region_delta = (region_ids[:, :, None] - region_ids[:, None, :]).abs()
        diagonal = torch.eye(length, dtype=torch.bool, device=visual_tokens.device)
        diagonal = diagonal.unsqueeze(0)
        same_frame_neighbors = (time_delta == 0) & (region_delta <= 1) & ~diagonal
        adjacent_frame_neighbors = (time_delta == 1) & (region_delta <= 1)
        neighbor_mask = same_frame_neighbors | adjacent_frame_neighbors
        neighbor_similarity = pairwise_similarity.masked_fill(
            ~neighbor_mask,
            -torch.inf,
        )
        max_similarity = neighbor_similarity.max(dim=-1).values
        has_neighbor = neighbor_mask.any(dim=-1)
        change = torch.where(
            has_neighbor,
            1.0 - max_similarity,
            torch.zeros_like(max_similarity),
        )

        token_score = (
            self.config.alpha_sal * self._normalize(saliency)
            + self.config.alpha_rel * self._normalize(relevance)
            + self.config.alpha_chg * self._normalize(change)
        )

        cell_prior = torch.zeros_like(token_score)
        for batch_index in range(batch):
            cells = torch.stack(
                (time_ids[batch_index], region_ids[batch_index]),
                dim=-1,
            )
            for cell in torch.unique(cells, dim=0):
                mask = (cells == cell).all(dim=-1)
                count = int(mask.sum().item())
                top_count = max(1, math.ceil(self.config.cell_top_ratio * count))
                cell_value = torch.topk(
                    token_score[batch_index, mask], top_count
                ).values.mean()
                cell_prior[batch_index, mask] = cell_value

        cell_prior = self._normalize(cell_prior)
        scores = token_score + self.config.alpha_cell * cell_prior
        return {
            "saliency": saliency,
            "relevance": relevance,
            "change": change,
            "cell_prior": cell_prior,
            "scores": scores,
        }

    def allocate_budget(
        self,
        question: Tensor,
        scores: Tensor,
        deterministic: bool,
    ) -> tuple[Tensor, Tensor, Tensor, Tensor, Tensor, int]:
        """Allocate a fixed budget between local evidence and background slots."""

        if question.ndim != 2:
            raise ValueError(
                f"question must have shape [batch, hidden_dim], got {tuple(question.shape)}"
            )
        if scores.ndim != 2 or scores.shape[0] != question.shape[0]:
            raise ValueError(
                "scores must have shape [batch, length] with the same batch size "
                f"as question, got {tuple(scores.shape)}"
            )
        if question.shape[1] != self.config.hidden_dim:
            raise ValueError(
                f"question hidden dimension must be {self.config.hidden_dim}, "
                f"got {question.shape[1]}"
            )
        if question.device != scores.device:
            raise ValueError("question and scores must be on the same device")

        length = scores.shape[1]
        if length < 2:
            raise ValueError("RSVideo requires at least two visual tokens")
        top_count = max(1, math.ceil(0.1 * length))
        summary = torch.stack(
            (
                scores.mean(dim=-1),
                scores.std(dim=-1, unbiased=False),
                scores.max(dim=-1).values,
                torch.topk(scores, top_count, dim=-1).values.mean(dim=-1),
            ),
            dim=-1,
        )
        beta_parameters = F.softplus(
            self.budget_mlp(torch.cat((question, summary), dim=-1))
        ) + self.config.eps
        beta_alpha, beta_beta = beta_parameters.unbind(dim=-1)
        if deterministic:
            gamma = beta_alpha / (beta_alpha + beta_beta)
        else:
            gamma = torch.distributions.Beta(beta_alpha, beta_beta).rsample()

        budget = min(length, max(2, round(self.config.budget_ratio * length)))
        max_background = min(budget - 1, self.config.max_background_slots)
        num_background = torch.round(gamma * budget).long().clamp(1, max_background)
        num_local = budget - num_background
        return (
            beta_alpha,
            beta_beta,
            gamma,
            num_local,
            num_background,
            budget,
        )

    def forward(
        self,
        visual_tokens: Tensor,
        question: Tensor,
        visual_attentions: Tensor,
        time_ids: Tensor,
        region_ids: Tensor,
        deterministic: bool | None = None,
    ) -> RSVideoOutput:
        """Select local evidence and compress all residual visual context."""

        _, length, _ = self._validate_inputs(
            visual_tokens,
            question,
            visual_attentions,
            time_ids,
            region_ids,
        )
        if length < 2:
            raise ValueError("RSVideo requires at least two visual tokens")
        if deterministic is None:
            deterministic = not self.training

        evidence = self.compute_evidence_scores(
            visual_tokens,
            question,
            visual_attentions,
            time_ids,
            region_ids,
        )
        (
            beta_alpha,
            beta_beta,
            gamma,
            num_local,
            num_background,
            budget,
        ) = self.allocate_budget(question, evidence["scores"], deterministic)

        compressed_sequences: list[Tensor] = []
        selected_indices: list[Tensor] = []
        residual_indices: list[Tensor] = []
        for batch_index in range(visual_tokens.shape[0]):
            local_count = int(num_local[batch_index].item())
            background_count = int(num_background[batch_index].item())

            selected = torch.topk(
                evidence["scores"][batch_index],
                local_count,
                dim=-1,
            ).indices.sort().values
            residual_mask = torch.ones(
                length,
                dtype=torch.bool,
                device=visual_tokens.device,
            )
            residual_mask[selected] = False
            residual = torch.arange(length, device=visual_tokens.device)[residual_mask]

            local_tokens = visual_tokens[batch_index, selected]
            remaining_tokens = visual_tokens[batch_index, residual]
            queries = (
                self.background_slots[:background_count]
                + self.background_projection(question[batch_index]).unsqueeze(0)
            )
            background, _ = self.background_attention(
                queries.unsqueeze(0),
                remaining_tokens.unsqueeze(0),
                remaining_tokens.unsqueeze(0),
                need_weights=False,
            )
            compressed = torch.cat(
                (local_tokens, background.squeeze(0)),
                dim=0,
            )
            if compressed.shape[0] != budget:
                raise RuntimeError("internal budget partition does not match fixed budget")
            compressed_sequences.append(compressed)
            selected_indices.append(selected)
            residual_indices.append(residual)

        return RSVideoOutput(
            tokens=torch.stack(compressed_sequences, dim=0),
            scores=evidence["scores"],
            selected_indices=selected_indices,
            residual_indices=residual_indices,
            saliency=evidence["saliency"],
            relevance=evidence["relevance"],
            change=evidence["change"],
            cell_prior=evidence["cell_prior"],
            beta_alpha=beta_alpha,
            beta_beta=beta_beta,
            gamma=gamma,
            num_local=num_local,
            num_background=num_background,
        )
