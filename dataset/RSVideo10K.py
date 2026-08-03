#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any, Iterable, Mapping, Sequence


SPLITS = ("train", "val", "test")
OPTION_KEYS = ("A", "B", "C", "D", "E")
DEFAULT_TARGETS = {"train": 5651, "val": 2391, "test": 2731}
DEFAULT_EXPECTED_LEAVES = 26
DEFAULT_MIN_PER_LEAF = 20
DEFAULT_EXPECTED_SEGMENTS = 4629
CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
DRIVE_RE = re.compile(r"^[A-Za-z]:")
PRIVATE_PATH_RE = re.compile(
    r"(?:^|[\s\"'=])(?:[A-Za-z]:[\\/]|/(?:home|users|srv|mnt|tmp|var)/|\\\\)",
    re.IGNORECASE,
)
REQUIRED_FIELDS = (
    "item_id",
    "split",
    "language",
    "leaf_id",
    "question",
    "options",
    "answer",
    "segment_id",
    "evidence",
)
PUBLIC_RECORD_FIELDS = (
    "item_id",
    "benchmark",
    "version",
    "language",
    "split",
    "leaf_id",
    "leaf_name",
    "capability_level",
    "evaluation_dimension",
    "evaluation_dimension_abbr",
    "task_id",
    "task_name",
    "fine_grained_leaf_id",
    "fine_grained_leaf_name",
    "source",
    "segment_id",
    "question_type",
    "question",
    "options",
    "answer",
    "answer_text",
    "evidence",
)


class ReleaseError(RuntimeError):
    """Raised when an input cannot produce a valid public release."""


@dataclass(frozen=True)
class BuildConfig:
    """Public, deterministic release requirements."""

    version: str = "rsvideo10k_10773_v1"
    targets: Mapping[str, int] = field(
        default_factory=lambda: dict(DEFAULT_TARGETS)
    )
    expected_leaves: int = DEFAULT_EXPECTED_LEAVES
    min_per_leaf: int = DEFAULT_MIN_PER_LEAF
    expected_segments: int = DEFAULT_EXPECTED_SEGMENTS


@dataclass(frozen=True)
class RecordSource:
    """A normalized record and the input root that owns its media."""

    row: dict[str, Any]
    root: Path
    split: str
    origin: str


def _clean(value: Any) -> Any:
    """Strip private keys and normalize public whitespace recursively."""

    if isinstance(value, str):
        return " ".join(value.split())
    if isinstance(value, Mapping):
        return {
            str(key): _clean(item)
            for key, item in value.items()
            if not str(key).startswith("_")
        }
    if isinstance(value, list):
        return [_clean(item) for item in value]
    return value


def _require_text(record: Mapping[str, Any], key: str) -> str:
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ReleaseError(f"field {key!r} must be a non-empty string")
    return value.strip()


def safe_relative_path(value: Any, *, field_name: str = "path") -> PurePosixPath:
    """Return a normalized relative POSIX path or reject the reference."""

    if not isinstance(value, str) or not value.strip():
        raise ReleaseError(f"{field_name} must be a non-empty relative path")
    normalized = value.strip().replace("\\", "/")
    if normalized.startswith("/") or DRIVE_RE.match(normalized):
        raise ReleaseError(f"{field_name} must not be absolute")
    path = PurePosixPath(normalized)
    if any(part in ("", ".", "..") for part in path.parts):
        raise ReleaseError(f"{field_name} contains an unsafe component")
    if not path.parts or path.parts[0] != "media":
        raise ReleaseError(f"{field_name} must be rooted below media/")
    if len(path.parts) < 2:
        raise ReleaseError(f"{field_name} must name a file below media/")
    return path


def _check_english_public_text(record: Mapping[str, Any]) -> None:
    texts: list[str] = []
    for key in ("question", "leaf_name", "task_name", "category_name"):
        value = record.get(key)
        if isinstance(value, str):
            texts.append(value)
    options = record.get("options")
    if isinstance(options, Mapping):
        texts.extend(value for value in options.values() if isinstance(value, str))
    if any(CJK_RE.search(text) for text in texts):
        raise ReleaseError("public English text contains CJK characters")


def _iter_strings(value: Any) -> Iterable[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, Mapping):
        for item in value.values():
            yield from _iter_strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _iter_strings(item)


def _check_no_absolute_path_leak(record: Mapping[str, Any]) -> None:
    if any(PRIVATE_PATH_RE.search(value) for value in _iter_strings(record)):
        raise ReleaseError("public record contains an absolute path")


def normalize_record(
    raw: Mapping[str, Any], expected_split: str, version: str
) -> dict[str, Any]:
    """Validate and canonicalize one public benchmark record."""

    if expected_split not in SPLITS:
        raise ReleaseError(f"unsupported split: {expected_split!r}")
    if not isinstance(raw, Mapping):
        raise ReleaseError("each JSONL row must be an object")
    missing = [key for key in REQUIRED_FIELDS if key not in raw]
    if missing:
        raise ReleaseError("missing required fields: " + ", ".join(missing))

    cleaned = _clean(raw)
    record = {
        key: cleaned[key] for key in PUBLIC_RECORD_FIELDS if key in cleaned
    }
    for key in ("item_id", "split", "language", "leaf_id", "question", "answer", "segment_id"):
        record[key] = _require_text(record, key)
    if record["split"] != expected_split:
        raise ReleaseError(
            f"record split {record['split']!r} does not match file split "
            f"{expected_split!r}"
        )
    if record["language"].lower() != "en":
        raise ReleaseError("language must be 'en'")

    options = record.get("options")
    if not isinstance(options, Mapping) or tuple(options.keys()) != OPTION_KEYS:
        if not isinstance(options, Mapping) or set(options) != set(OPTION_KEYS):
            raise ReleaseError("options must contain exactly A, B, C, D, and E")
        options = {key: options[key] for key in OPTION_KEYS}
    normalized_options: dict[str, str] = {}
    for key in OPTION_KEYS:
        value = options.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ReleaseError(f"option {key} must be a non-empty string")
        normalized_options[key] = " ".join(value.split())
    if len({value.casefold() for value in normalized_options.values()}) != len(
        OPTION_KEYS
    ):
        raise ReleaseError("option texts must be distinct ignoring case")
    if record["answer"] not in normalized_options:
        raise ReleaseError("answer must be one of A, B, C, D, or E")

    evidence = record.get("evidence")
    if not isinstance(evidence, Mapping):
        raise ReleaseError("evidence must be an object")
    video_path = safe_relative_path(evidence.get("video"), field_name="evidence.video")
    normalized_evidence = {"video": video_path.as_posix()}
    visual_mark = evidence.get("visual_mark")
    if visual_mark is not None:
        normalized_evidence["visual_mark"] = safe_relative_path(
            visual_mark, field_name="evidence.visual_mark"
        ).as_posix()
    elif "visual_mark" in evidence:
        normalized_evidence["visual_mark"] = None

    record["options"] = normalized_options
    record["evidence"] = normalized_evidence
    record["answer_text"] = normalized_options[record["answer"]]
    record["split"] = expected_split
    record["language"] = "en"
    record["version"] = version
    _check_english_public_text(record)
    _check_no_absolute_path_leak(record)
    return record


def load_jsonl(
    path: Path, expected_split: str, version: str
) -> list[dict[str, Any]]:
    """Load and normalize one split file with location-aware errors."""

    if not path.is_file():
        raise ReleaseError(f"missing required split file: en/{expected_split}.jsonl")
    records: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                raw = json.loads(line)
                records.append(normalize_record(raw, expected_split, version))
            except (json.JSONDecodeError, ReleaseError) as exc:
                raise ReleaseError(
                    f"invalid en/{expected_split}.jsonl line {line_number}: {exc}"
                ) from exc
    return records


def load_release(
    root: Path, origin: str, config: BuildConfig
) -> dict[str, list[RecordSource]]:
    """Load the three public split files from an input release root."""

    if origin not in ("base", "candidate"):
        raise ReleaseError("input origin must be base or candidate")
    root = root.resolve()
    loaded: dict[str, list[RecordSource]] = {split: [] for split in SPLITS}
    for split in SPLITS:
        for record in load_jsonl(
            root / "en" / f"{split}.jsonl", split, config.version
        ):
            loaded[split].append(
                RecordSource(
                    row=record, root=root, split=split, origin=origin
                )
            )
    return loaded


def canonical_json(value: Any, *, indent: int | None = None) -> str:
    """Serialize public metadata and hashing inputs deterministically."""

    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        indent=indent,
        separators=None if indent is not None else (",", ":"),
    ) + "\n"


def stable_public_record_digest(row: Mapping[str, Any]) -> str:
    return hashlib.sha256(canonical_json(row).encode("utf-8")).hexdigest()


def question_options_signature(row: Mapping[str, Any]) -> str:
    """Hash the normalized semantic question and answer choices."""

    question = " ".join(str(row["question"]).split()).casefold()
    options = row["options"]
    payload = {
        "question": question,
        "options": [
            " ".join(str(options[key]).split()).casefold() for key in OPTION_KEYS
        ],
    }
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


def _empty_split_map() -> dict[str, list[RecordSource]]:
    return {split: [] for split in SPLITS}


def _check_split_mapping(
    records: Mapping[str, Sequence[RecordSource]], name: str
) -> None:
    missing = [split for split in SPLITS if split not in records]
    extra = [split for split in records if split not in SPLITS]
    if missing or extra:
        raise ReleaseError(
            f"{name} split mapping is invalid (missing={len(missing)}, "
            f"extra={len(extra)})"
        )


def validate_base(
    base: Mapping[str, Sequence[RecordSource]], config: BuildConfig
) -> None:
    """Validate immutable-base invariants before candidate selection."""

    _check_split_mapping(base, "base")
    ids: set[str] = set()
    signatures: set[str] = set()
    segment_splits: dict[str, str] = {}
    video_splits: dict[str, str] = {}
    video_segments: dict[str, str] = {}
    for split in SPLITS:
        records = base[split]
        if len(records) > config.targets[split]:
            raise ReleaseError(f"base {split} count exceeds configured target")
        for source in records:
            row = source.row
            if source.split != split or row.get("split") != split:
                raise ReleaseError("base source split mismatch")
            item_id = str(row["item_id"])
            signature = question_options_signature(row)
            segment = str(row["segment_id"])
            video = str(row["evidence"]["video"])
            if item_id in ids:
                raise ReleaseError("duplicate item_id in base release")
            if signature in signatures:
                raise ReleaseError("duplicate question/options in base release")
            if segment in segment_splits and segment_splits[segment] != split:
                raise ReleaseError("base segment_id crosses splits")
            if video in video_splits and video_splits[video] != split:
                raise ReleaseError("base media reference crosses splits")
            if video in video_segments and video_segments[video] != segment:
                raise ReleaseError("base media reference maps to multiple segments")
            ids.add(item_id)
            signatures.add(signature)
            segment_splits[segment] = split
            video_splits[video] = split
            video_segments[video] = segment


def _base_indexes(
    base: Mapping[str, Sequence[RecordSource]],
) -> tuple[set[str], set[str], dict[str, str], dict[str, str]]:
    ids: set[str] = set()
    signatures: set[str] = set()
    segment_splits: dict[str, str] = {}
    video_splits: dict[str, str] = {}
    for split in SPLITS:
        for source in base[split]:
            row = source.row
            ids.add(str(row["item_id"]))
            signatures.add(question_options_signature(row))
            segment_splits[str(row["segment_id"])] = split
            video_splits[str(row["evidence"]["video"])] = split
    return ids, signatures, segment_splits, video_splits


def prepare_candidates(
    base: Mapping[str, Sequence[RecordSource]],
    candidate_releases: Iterable[Mapping[str, Sequence[RecordSource]]],
) -> dict[str, list[RecordSource]]:
    """Flatten, base-filter, logically deduplicate, and sort candidates."""

    ids, signatures, segment_splits, video_splits = _base_indexes(base)
    grouped: dict[tuple[str, str], list[RecordSource]] = defaultdict(list)
    for release in candidate_releases:
        _check_split_mapping(release, "candidate")
        for split in SPLITS:
            for source in release[split]:
                row = source.row
                item_id = str(row["item_id"])
                signature = question_options_signature(row)
                segment = str(row["segment_id"])
                video = str(row["evidence"]["video"])
                if item_id in ids or signature in signatures:
                    continue
                if segment in segment_splits and segment_splits[segment] != split:
                    continue
                if video in video_splits and video_splits[video] != split:
                    continue
                digest = stable_public_record_digest(row)
                grouped[(split, digest)].append(source)

    prepared = _empty_split_map()
    for (split, _digest), duplicates in grouped.items():
        chosen = min(
            duplicates,
            key=lambda source: (
                source.root.as_posix().casefold(),
                str(source.row["item_id"]),
            ),
        )
        prepared[split].append(chosen)
    for split in SPLITS:
        prepared[split].sort(
            key=lambda source: (
                str(source.row["leaf_id"]),
                str(source.row["item_id"]),
                stable_public_record_digest(source.row),
            )
        )
    return prepared


def _candidate_conflicts(
    source: RecordSource,
    ids: set[str],
    signatures: set[str],
    segment_splits: Mapping[str, str],
    video_splits: Mapping[str, str],
) -> bool:
    row = source.row
    split = source.split
    item_id = str(row["item_id"])
    signature = question_options_signature(row)
    segment = str(row["segment_id"])
    video = str(row["evidence"]["video"])
    return (
        item_id in ids
        or signature in signatures
        or (segment in segment_splits and segment_splits[segment] != split)
        or (video in video_splits and video_splits[video] != split)
    )


def select_records(
    base: Mapping[str, Sequence[RecordSource]],
    candidates: Mapping[str, Sequence[RecordSource]],
    config: BuildConfig,
) -> dict[str, list[RecordSource]]:
    """Fill each split deterministically while balancing leaves and clips."""

    validate_base(base, config)
    _check_split_mapping(candidates, "candidate")
    selected = {split: list(base[split]) for split in SPLITS}
    ids, signatures, segment_splits, video_splits = _base_indexes(selected)
    leaf_counts: dict[str, Counter[str]] = {
        split: Counter(str(source.row["leaf_id"]) for source in selected[split])
        for split in SPLITS
    }
    remaining = {
        split: sorted(
            candidates[split],
            key=lambda source: (
                str(source.row["leaf_id"]),
                str(source.row["item_id"]),
                stable_public_record_digest(source.row),
            ),
        )
        for split in SPLITS
    }

    for split in SPLITS:
        while len(selected[split]) < config.targets[split]:
            viable = [
                source
                for source in remaining[split]
                if not _candidate_conflicts(
                    source, ids, signatures, segment_splits, video_splits
                )
            ]
            current_segments = len(segment_splits)
            if current_segments >= config.expected_segments:
                viable = [
                    source
                    for source in viable
                    if str(source.row["segment_id"]) in segment_splits
                ]
            if not viable:
                missing = config.targets[split] - len(selected[split])
                raise ReleaseError(
                    f"candidate shortage for {split}: {missing} records remain"
                )

            def score(source: RecordSource) -> tuple[Any, ...]:
                row = source.row
                segment = str(row["segment_id"])
                prefer_new = current_segments < config.expected_segments
                segment_preference = int(
                    (prefer_new and segment in segment_splits)
                    or (not prefer_new and segment not in segment_splits)
                )
                return (
                    leaf_counts[split][str(row["leaf_id"])],
                    segment_preference,
                    str(row["leaf_id"]),
                    str(row["item_id"]),
                    stable_public_record_digest(row),
                )

            chosen = min(viable, key=score)
            remaining[split].remove(chosen)
            selected[split].append(chosen)
            row = chosen.row
            item_id = str(row["item_id"])
            signature = question_options_signature(row)
            segment = str(row["segment_id"])
            video = str(row["evidence"]["video"])
            ids.add(item_id)
            signatures.add(signature)
            segment_splits[segment] = split
            video_splits[video] = split
            leaf_counts[split][str(row["leaf_id"])] += 1

    if len(segment_splits) != config.expected_segments:
        raise ReleaseError(
            "unique segment target not met: "
            f"expected {config.expected_segments}, observed {len(segment_splits)}"
        )
    for split in SPLITS:
        selected[split].sort(
            key=lambda source: (
                str(source.row["leaf_id"]),
                str(source.row["item_id"]),
                stable_public_record_digest(source.row),
            )
        )
    return selected


def selection_summary(
    selected: Mapping[str, Sequence[RecordSource]],
) -> dict[str, Any]:
    """Return aggregate public selection statistics."""

    all_rows = [source.row for split in SPLITS for source in selected[split]]
    return {
        "counts": {split: len(selected[split]) for split in SPLITS},
        "total": len(all_rows),
        "unique_segments": len({str(row["segment_id"]) for row in all_rows}),
        "leaf_counts": {
            split: dict(
                sorted(
                    Counter(
                        str(source.row["leaf_id"])
                        for source in selected[split]
                    ).items()
                )
            )
            for split in SPLITS
        },
    }


def _media_references(row: Mapping[str, Any]) -> list[str]:
    evidence = row["evidence"]
    references = [str(evidence["video"])]
    if evidence.get("visual_mark"):
        references.append(str(evidence["visual_mark"]))
    return references


def _duplicate_value_count(values: Iterable[str]) -> int:
    return sum(count - 1 for count in Counter(values).values() if count > 1)


def audit_records(
    selected: Mapping[str, Sequence[RecordSource]],
    config: BuildConfig,
    output_root: Path | None = None,
) -> dict[str, Any]:
    """Compute all publication gates without exposing construction paths."""

    _check_split_mapping(selected, "selected")
    rows_by_split = {
        split: [source.row for source in selected[split]] for split in SPLITS
    }
    rows = [row for split in SPLITS for row in rows_by_split[split]]
    counts = {split: len(rows_by_split[split]) for split in SPLITS}
    item_ids = [str(row.get("item_id", "")) for row in rows]
    signatures: list[str] = []
    invalid_contract: list[str] = []
    cjk_examples: list[str] = []
    unsafe_examples: list[str] = []
    segment_splits: dict[str, set[str]] = defaultdict(set)
    media_splits: dict[str, set[str]] = defaultdict(set)
    missing_media: list[str] = []
    leaf_counts: dict[str, dict[str, int]] = {}
    answer_counts: Counter[str] = Counter()

    for split in SPLITS:
        leaf_counts[split] = dict(
            sorted(Counter(str(row.get("leaf_id", "")) for row in rows_by_split[split]).items())
        )
        for row in rows_by_split[split]:
            item_id = str(row.get("item_id", ""))
            try:
                normalized = normalize_record(row, split, config.version)
                if normalized != row:
                    invalid_contract.append(item_id)
                signatures.append(question_options_signature(row))
            except (ReleaseError, KeyError, TypeError):
                invalid_contract.append(item_id)
            if CJK_RE.search(canonical_json(row)):
                cjk_examples.append(item_id)
            answer_counts[str(row.get("answer", ""))] += 1
            segment = str(row.get("segment_id", ""))
            segment_splits[segment].add(split)
            evidence = row.get("evidence")
            if not isinstance(evidence, Mapping):
                continue
            for key in ("video", "visual_mark"):
                reference = evidence.get(key)
                if reference is None:
                    continue
                try:
                    relative = safe_relative_path(
                        reference, field_name=f"evidence.{key}"
                    )
                except ReleaseError:
                    unsafe_examples.append(item_id)
                    continue
                relative_text = relative.as_posix()
                media_splits[relative_text].add(split)
                if output_root is not None and not (
                    output_root.joinpath(*relative.parts).is_file()
                ):
                    missing_media.append(relative_text)

    observed_leaves = sorted(
        {leaf for split_counts in leaf_counts.values() for leaf in split_counts}
    )
    under_minimum = [
        f"{split}:{leaf}"
        for split in SPLITS
        for leaf in observed_leaves
        if leaf_counts[split].get(leaf, 0) < config.min_per_leaf
    ]
    cross_split_segments = sorted(
        segment for segment, splits in segment_splits.items() if len(splits) > 1
    )
    cross_split_media = sorted(
        reference for reference, splits in media_splits.items() if len(splits) > 1
    )
    duplicate_ids = _duplicate_value_count(item_ids)
    duplicate_signatures = _duplicate_value_count(signatures)
    violations: list[str] = []
    if counts != dict(config.targets):
        violations.append("split_counts")
    if len(observed_leaves) != config.expected_leaves:
        violations.append("leaf_count")
    if under_minimum:
        violations.append("minimum_per_leaf")
    if len(segment_splits) != config.expected_segments:
        violations.append("unique_segments")
    if duplicate_ids:
        violations.append("duplicate_item_ids")
    if duplicate_signatures:
        violations.append("duplicate_question_options")
    if cross_split_segments:
        violations.append("cross_split_segments")
    if cross_split_media:
        violations.append("cross_split_media")
    if invalid_contract:
        violations.append("record_contract")
    if cjk_examples:
        violations.append("cjk_public_text")
    if unsafe_examples:
        violations.append("unsafe_media_paths")
    if missing_media:
        violations.append("missing_media")

    return {
        "status": "passed" if not violations else "failed",
        "version": config.version,
        "target_counts": dict(config.targets),
        "counts": counts,
        "total_item_count": len(rows),
        "expected_leaf_count": config.expected_leaves,
        "observed_leaf_count": len(observed_leaves),
        "leaf_counts": leaf_counts,
        "minimum_per_leaf": config.min_per_leaf,
        "under_minimum_count": len(under_minimum),
        "under_minimum_examples": under_minimum[:20],
        "answer_counts": dict(sorted(answer_counts.items())),
        "expected_unique_segments": config.expected_segments,
        "unique_video_segments": len(segment_splits),
        "duplicate_item_id_count": duplicate_ids,
        "duplicate_question_options_count": duplicate_signatures,
        "cross_split_segment_count": len(cross_split_segments),
        "cross_split_segment_examples": cross_split_segments[:20],
        "cross_split_media_count": len(cross_split_media),
        "cross_split_media_examples": cross_split_media[:20],
        "invalid_record_count": len(invalid_contract),
        "invalid_record_examples": invalid_contract[:20],
        "cjk_public_text_count": len(cjk_examples),
        "cjk_public_text_examples": cjk_examples[:20],
        "unsafe_media_path_count": len(unsafe_examples),
        "unsafe_media_path_examples": unsafe_examples[:20],
        "missing_media_count": len(missing_media),
        "missing_media_examples": sorted(set(missing_media))[:20],
        "violations": violations,
    }


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _source_media_path(root: Path, reference: str) -> tuple[Path, PurePosixPath]:
    relative = safe_relative_path(reference, field_name="media reference")
    resolved_root = root.resolve()
    source = resolved_root.joinpath(*relative.parts)
    if not source.is_file():
        raise ReleaseError(f"missing referenced media: {relative.as_posix()}")
    resolved_source = source.resolve()
    if not resolved_source.is_relative_to(resolved_root):
        raise ReleaseError(f"media reference escapes input root: {relative.as_posix()}")
    return resolved_source, relative


def materialize_media(
    selected: Mapping[str, Sequence[RecordSource]], output_root: Path
) -> int:
    """Hard-link selected media when possible and safely fall back to copies."""

    claims: dict[str, tuple[int, str]] = {}
    created = 0
    for split in SPLITS:
        for source_record in selected[split]:
            for reference in _media_references(source_record.row):
                source, relative = _source_media_path(source_record.root, reference)
                key = relative.as_posix()
                fingerprint = (source.stat().st_size, _sha256_file(source))
                if key in claims:
                    if claims[key] != fingerprint:
                        raise ReleaseError(f"conflicting media content: {key}")
                    continue
                destination = output_root.joinpath(*relative.parts)
                destination.parent.mkdir(parents=True, exist_ok=True)
                try:
                    os.link(source, destination)
                except OSError:
                    shutil.copy2(source, destination)
                claims[key] = fingerprint
                created += 1
    return created


def _write_jsonl(path: Path, sources: Sequence[RecordSource]) -> tuple[int, str]:
    data = "".join(canonical_json(source.row) for source in sources).encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return len(data), hashlib.sha256(data).hexdigest()


def write_package(
    selected: Mapping[str, Sequence[RecordSource]],
    output_root: Path,
    config: BuildConfig,
) -> dict[str, Any]:
    """Write and audit a package inside an invocation-owned temporary root."""

    file_entries: dict[str, dict[str, Any]] = {}
    for split in SPLITS:
        relative = f"en/{split}.jsonl"
        size, digest = _write_jsonl(output_root / relative, selected[split])
        file_entries[relative] = {
            "bytes": size,
            "records": len(selected[split]),
            "sha256": digest,
        }
    media_file_count = materialize_media(selected, output_root)
    audit = audit_records(selected, config, output_root)
    if audit["status"] != "passed":
        joined = ", ".join(audit["violations"])
        raise ReleaseError(f"release audit failed: {joined}")
    manifest = {
        "format": "RSVideo10K public release",
        "version": config.version,
        "status": "passed",
        "counts": audit["counts"],
        "total_item_count": audit["total_item_count"],
        "unique_video_segments": audit["unique_video_segments"],
        "media_file_count": media_file_count,
        "files": file_entries,
    }
    (output_root / "manifest.json").write_text(
        canonical_json(manifest, indent=2), encoding="utf-8", newline="\n"
    )
    (output_root / "publication_audit.json").write_text(
        canonical_json(audit, indent=2), encoding="utf-8", newline="\n"
    )
    marker = {"status": "passed", "version": config.version}
    (output_root / "PACKAGE_AUDIT_PASSED").write_text(
        canonical_json(marker), encoding="utf-8", newline="\n"
    )
    return audit


def _validate_config(config: BuildConfig) -> None:
    if set(config.targets) != set(SPLITS):
        raise ReleaseError("targets must define train, val, and test exactly")
    if any(
        not isinstance(value, int) or isinstance(value, bool) or value < 0
        for value in config.targets.values()
    ):
        raise ReleaseError("split targets must be non-negative integers")
    for name, value in (
        ("expected_leaves", config.expected_leaves),
        ("min_per_leaf", config.min_per_leaf),
        ("expected_segments", config.expected_segments),
    ):
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            raise ReleaseError(f"{name} must be a non-negative integer")
    if not isinstance(config.version, str) or not config.version.strip():
        raise ReleaseError("version must be a non-empty string")


def build_release(
    base_root: Path,
    candidate_roots: Sequence[Path],
    output_root: Path,
    config: BuildConfig,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Build the release transactionally, or only validate it in dry-run mode."""

    _validate_config(config)
    output_root = output_root.resolve()
    if output_root.exists():
        raise ReleaseError("formal output already exists")
    if not candidate_roots:
        raise ReleaseError("at least one candidate root is required")

    base = load_release(Path(base_root), "base", config)
    validate_base(base, config)
    ordered_roots = sorted(
        (Path(root) for root in candidate_roots),
        key=lambda path: path.resolve().as_posix().casefold(),
    )
    candidate_releases = [
        load_release(root, "candidate", config) for root in ordered_roots
    ]
    candidates = prepare_candidates(base, candidate_releases)
    selected = select_records(base, candidates, config)
    memory_audit = audit_records(selected, config)
    if memory_audit["status"] != "passed":
        joined = ", ".join(memory_audit["violations"])
        raise ReleaseError(f"release audit failed: {joined}")
    if dry_run:
        return memory_audit

    output_root.parent.mkdir(parents=True, exist_ok=True)
    temporary = Path(
        tempfile.mkdtemp(
            prefix=f".{output_root.name}.building-", dir=output_root.parent
        )
    )
    try:
        final_audit = write_package(selected, temporary, config)
        temporary.replace(output_root)
        return final_audit
    finally:
        if temporary.exists():
            shutil.rmtree(temporary)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Build an anonymous, deterministic RSVideo10K release from a "
            "prepared base release and vetted candidate releases."
        )
    )
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument(
        "--candidates", type=Path, action="append", required=True
    )
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--version", default="rsvideo10k_10773_v1")
    parser.add_argument("--target-train", type=int, default=5651)
    parser.add_argument("--target-val", type=int, default=2391)
    parser.add_argument("--target-test", type=int, default=2731)
    parser.add_argument(
        "--expected-leaves", type=int, default=DEFAULT_EXPECTED_LEAVES
    )
    parser.add_argument(
        "--min-per-leaf", type=int, default=DEFAULT_MIN_PER_LEAF
    )
    parser.add_argument(
        "--expected-segments", type=int, default=DEFAULT_EXPECTED_SEGMENTS
    )
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    config = BuildConfig(
        version=args.version,
        targets={
            "train": args.target_train,
            "val": args.target_val,
            "test": args.target_test,
        },
        expected_leaves=args.expected_leaves,
        min_per_leaf=args.min_per_leaf,
        expected_segments=args.expected_segments,
    )
    try:
        summary = build_release(
            args.base,
            args.candidates,
            args.output,
            config,
            dry_run=args.dry_run,
        )
    except ReleaseError as exc:
        sys.stderr.write(canonical_json({"error": str(exc), "status": "failed"}))
        return 2
    sys.stdout.write(canonical_json(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
