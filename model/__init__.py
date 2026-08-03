"""RSVideo model, evidence, and reward utilities."""

from .config import ParsedEvidence, RSVideoConfig, RSVideoOutput
from .evidence import parse_evidence_tag
from .rewards import (
    compute_evidence_reward,
    compute_total_reward,
)


def __getattr__(name: str):
    """Load PyTorch-backed APIs only when a caller asks for them."""

    if name == "RSVideo":
        from .core import RSVideo

        return RSVideo
    if name == "map_annotations_to_tokens":
        from .evidence import map_annotations_to_tokens

        return map_annotations_to_tokens
    if name in {"compute_background_reward", "grpo_advantages"}:
        from . import rewards

        return getattr(rewards, name)
    if name == "compute_evidence_cost":
        from .rewards import compute_evidence_cost

        return compute_evidence_cost
    raise AttributeError(name)

__all__ = [
    "ParsedEvidence",
    "RSVideo",
    "RSVideoConfig",
    "RSVideoOutput",
    "compute_background_reward",
    "compute_evidence_cost",
    "compute_evidence_reward",
    "compute_total_reward",
    "grpo_advantages",
    "map_annotations_to_tokens",
    "parse_evidence_tag",
]
