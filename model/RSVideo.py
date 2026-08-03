"""Backward-compatible entrypoint for the split RSVideo implementation."""

if __package__ in (None, ""):
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from model.config import ParsedEvidence, RSVideoConfig, RSVideoOutput
from model.core import RSVideo
from model.evidence import map_annotations_to_tokens, parse_evidence_tag
from model.rewards import (
    compute_background_reward,
    compute_evidence_cost,
    compute_evidence_reward,
    compute_total_reward,
    grpo_advantages,
)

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


def _smoke_test() -> None:
    """Run the package smoke test from the compatibility path."""

    from model.smoke_test import run

    run()


if __name__ == "__main__":
    _smoke_test()
    print("RSVideo smoke test passed.")
