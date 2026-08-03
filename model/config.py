from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from torch import Tensor


@dataclass(frozen=True)
class RSVideoConfig:
    hidden_dim: int
    num_heads: int = 8
    max_background_slots: int = 32
    budget_ratio: float = 0.40
    cell_top_ratio: float = 0.25
    alpha_sal: float = 1.0
    alpha_rel: float = 1.0
    alpha_chg: float = 1.0
    alpha_cell: float = 1.0
    eps: float = 1e-6

    def __post_init__(self) -> None:
        if self.hidden_dim <= 0:
            raise ValueError("hidden_dim must be positive")
        if self.num_heads <= 0 or self.hidden_dim % self.num_heads != 0:
            raise ValueError("num_heads must divide hidden_dim")
        if self.max_background_slots <= 0:
            raise ValueError("max_background_slots must be positive")
        if not 0.0 < self.budget_ratio <= 1.0:
            raise ValueError("budget_ratio must be in (0, 1]")
        if not 0.0 < self.cell_top_ratio <= 1.0:
            raise ValueError("cell_top_ratio must be in (0, 1]")
        if self.eps <= 0.0:
            raise ValueError("eps must be positive")


@dataclass
class RSVideoOutput:
    tokens: Tensor
    scores: Tensor
    selected_indices: list[Tensor]
    residual_indices: list[Tensor]
    saliency: Tensor
    relevance: Tensor
    change: Tensor
    cell_prior: Tensor
    beta_alpha: Tensor
    beta_beta: Tensor
    gamma: Tensor
    num_local: Tensor
    num_background: Tensor


@dataclass(frozen=True)
class ParsedEvidence:
    valid: bool
    answer: str | None
    times: frozenset[int]
    regions: frozenset[int]
    reason: str = ""
