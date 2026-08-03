from __future__ import annotations

import re
from typing import TYPE_CHECKING, Iterable

if TYPE_CHECKING:
    from torch import Tensor

from .config import ParsedEvidence


_EVIDENCE_PATTERN = re.compile(
    r"^\s*Evidence:\s*"
    r"(?:"
    r"(?P<times>T\d+(?:/T\d+)*)"
    r"(?:\s*-\s*(?P<regions>R\d+(?:/R\d+)*))?"
    r"|(?P<regions_only>R\d+(?:/R\d+)*)"
    r")"
    r"\s*;\s*Answer:\s*(?P<answer>[A-E])\s*$"
)


def _parse_index_list(value: str | None, prefix: str) -> frozenset[int]:
    if value is None:
        return frozenset()
    return frozenset(int(item) for item in re.findall(fr"{prefix}(\d+)", value))


def parse_evidence_tag(
    text: str,
    num_frames: int,
    num_regions: int,
) -> ParsedEvidence:
    """Parse and range-check a canonical evidence-and-answer response."""

    if num_frames <= 0 or num_regions <= 0:
        raise ValueError("num_frames and num_regions must be positive")
    if not isinstance(text, str):
        return ParsedEvidence(
            False,
            None,
            frozenset(),
            frozenset(),
            "response is not text",
        )

    match = _EVIDENCE_PATTERN.fullmatch(text)
    if match is None:
        return ParsedEvidence(
            False,
            None,
            frozenset(),
            frozenset(),
            "response does not match the canonical evidence format",
        )

    times = _parse_index_list(match.group("times"), "T")
    region_text = match.group("regions") or match.group("regions_only")
    regions = _parse_index_list(region_text, "R")
    answer = match.group("answer")
    if any(index < 0 or index >= num_frames for index in times):
        return ParsedEvidence(
            False,
            answer,
            times,
            regions,
            "temporal evidence index is out of range",
        )
    if any(index < 0 or index >= num_regions for index in regions):
        return ParsedEvidence(
            False,
            answer,
            times,
            regions,
            "regional evidence index is out of range",
        )
    return ParsedEvidence(True, answer, times, regions)


def _validated_indices(values: Iterable[int] | None, name: str) -> set[int] | None:
    if values is None:
        return None
    result = {int(value) for value in values}
    if any(value < 0 for value in result):
        raise ValueError(f"{name} must contain non-negative indices")
    return result


def _membership_mask(values: Tensor, candidates: set[int]) -> Tensor:
    mask = torch.zeros_like(values, dtype=torch.bool)
    for candidate in candidates:
        mask |= values == candidate
    return mask


def map_annotations_to_tokens(
    time_ids: Tensor,
    region_ids: Tensor,
    target_times: Iterable[int] | None,
    target_regions: Iterable[int] | None,
) -> Tensor:
    """Map available temporal/regional annotations to a token mask."""

    import torch

    if time_ids.ndim != 1 or region_ids.ndim != 1:
        raise ValueError("time_ids and region_ids must be one-dimensional")
    if time_ids.shape != region_ids.shape:
        raise ValueError("time_ids and region_ids must have identical shapes")
    if time_ids.device != region_ids.device:
        raise ValueError("time_ids and region_ids must be on the same device")
    if time_ids.is_floating_point() or region_ids.is_floating_point():
        raise ValueError("time_ids and region_ids must be integer tensors")

    times = _validated_indices(target_times, "target_times")
    regions = _validated_indices(target_regions, "target_regions")
    target_mask = torch.ones_like(time_ids, dtype=torch.bool)
    if times is not None:
        target_mask &= _membership_mask(time_ids, times)
    if regions is not None:
        target_mask &= _membership_mask(region_ids, regions)
    return target_mask
