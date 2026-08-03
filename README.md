# RSVideo: Evidence-Aware Visual Token Selection for Video Reasoning

<p align="center">
  A minimal, modular research-code release for evidence-aware visual token selection, response parsing, reward calculation, and RSVideo10K data preparation.
</p>

<p align="center">
  <a href="https://github.com/HongjieZhou0329/RSVideo"><img src="https://img.shields.io/badge/Release-source--only-2f6f9f" alt="Source-only release"></a>
  <a href="https://github.com/HongjieZhou0329/RSVideo/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.10%2B-blue.svg" alt="Python 3.10+"></a>
</p>

## 🔥 News

- **2026.08** — The minimal source-code release is available on GitHub.
- This release focuses on a clean package boundary and data-free smoke tests. Videos, private benchmark records, checkpoints, and experiment outputs are intentionally not included.

## 🌞 Overview

RSVideo is organized around evidence-aware visual token selection for video reasoning. Given visual tokens and a question representation, the model estimates token-level evidence, allocates a fixed visual budget between local evidence and compact background context, and returns the selected/compressed representation together with diagnostic scores.

The release also provides lightweight utilities for parsing canonical temporal/regional evidence tags and computing evidence-aware rewards. The `dataset/` package contains the validation, deterministic selection, audit, and materialization helpers used to prepare an RSVideo10K-style public release.

This repository is a **minimal source release**. It provides the reusable implementation and release contracts, but it does not claim benchmark results and does not bundle the private or media-heavy assets required for a full experiment.

## 🧱 Repository Structure

```text
RSVideo/
├── model/
│   ├── config.py       # Dataclasses and validated model configuration
│   ├── core.py         # RSVideo visual token selection and compression module
│   ├── evidence.py     # Canonical response parsing and token-mask utilities
│   ├── rewards.py      # Evidence, background, cost, and advantage functions
│   ├── smoke_test.py   # Tiny deterministic end-to-end model check
│   └── RSVideo.py      # Backward-compatible executable entry point
├── dataset/
│   ├── schema.py       # Record types, constants, and path validation
│   ├── loader.py       # JSONL loading and deterministic record hashing
│   ├── selection.py    # Candidate preparation and deterministic selection
│   ├── audit.py        # Aggregate dataset audits and summaries
│   ├── materialize.py  # Media/package writing helpers
│   └── RSVideo10K.py   # Backward-compatible dataset CLI entry point
├── tests/              # Data-free unit tests for the public package surface
├── docs/               # Release design and implementation notes
├── requirements.txt    # Runtime dependency floor
├── pyproject.toml      # Editable-install metadata
└── LICENSE             # MIT license
```

The split modules are the preferred import locations. The original entry-point filenames remain available for existing scripts:

```python
from model import RSVideo, RSVideoConfig, parse_evidence_tag
from dataset import BuildConfig, load_release, select_records
```

Key implementation files: [`model/core.py`](model/core.py), [`model/evidence.py`](model/evidence.py), [`model/rewards.py`](model/rewards.py), [`dataset/RSVideo10K.py`](dataset/RSVideo10K.py), and [`tests/`](tests/).

## 🖼️ Figures

The [`figures/`](figures/) directory contains the figures accompanying the RSVideo release, including the pipeline overview, dataset overview, qualitative visualizations, and radar/hot-map summaries:

- [`fig1.pdf`](figures/fig1.pdf)
- [`PIPELINE.pdf`](figures/PIPELINE.pdf)
- [`RSVideo.pdf`](figures/RSVideo.pdf)
- [`rsv10k-overview.pdf`](figures/rsv10k-overview.pdf)
- [`hot.pdf`](figures/hot.pdf)
- [`radar.pdf`](figures/radar.pdf)
- [`leaf/`](figures/leaf/) — fine-grained task/category figures

## 🔨 Usage

### Installation

The model implementation requires Python 3.10+ and PyTorch.

```bash
python -m venv .venv

# Linux/macOS
source .venv/bin/activate

# Windows PowerShell
# .\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

For an editable local installation:

```bash
python -m pip install -e .
```

### Package Tests

The included tests do not require the private benchmark data or video files:

```bash
python -m unittest discover -s tests -v
```

### Model Smoke Test

After installing PyTorch, run the small deterministic model check:

```bash
python model/RSVideo.py
```

The smoke test exercises the model entry point and verifies the shape/selection path on synthetic inputs. It is a packaging check, not a benchmark evaluation.

### Dataset CLI

Inspect the release-preparation command and its options with:

```bash
python dataset/RSVideo10K.py --help
```

The dataset helpers can also be imported directly:

```python
from pathlib import Path

from dataset import BuildConfig, load_release, selection_summary

config = BuildConfig(version="rsvideo10k_10773_v1")
splits = load_release(Path("release-root"), config=config)
print(selection_summary(splits))
```

## 📦 Dataset Contract

The release builder expects a prepared dataset root with English split files and relative media references:

```text
release-root/
├── en/
│   ├── train.jsonl
│   ├── val.jsonl
│   └── test.jsonl
└── media/
    └── ...
```

Each public record must use relative `media/...` paths. The validation layer checks, among other constraints:

- required record fields and supported split names;
- safe relative paths without absolute-path or traversal leaks;
- English public text and well-formed multiple-choice options;
- evidence references for videos and optional visual marks;
- duplicate identities, split conflicts, and stable public-record hashes.

The complete contract is documented in the function docstrings in [`dataset/schema.py`](dataset/schema.py) and [`dataset/RSVideo10K.py`](dataset/RSVideo10K.py).

## 🔁 Reproducibility

- Evaluation-mode budget allocation is deterministic by default.
- Dataset selection and public-record digests use canonical JSON and stable sorting.
- Tests use synthetic, data-free inputs and are safe to run before preparing the private/media-heavy dataset.
- Full benchmark reproduction requires the separately prepared dataset, model configuration, hardware environment, and experiment scripts maintained by the project.

## ⭐ Citation

If you use this repository in an academic project, please cite the associated RSVideo paper when the final bibliographic record is available. The citation block below is intentionally omitted until the authoritative paper metadata is finalized; this release does not fabricate author, venue, or arXiv information.

## 🎺 Statement

This repository is provided as a compact research-code release for inspection, extension, and reproducibility work. For questions, bug reports, or collaboration requests, please open an issue in the [RSVideo repository](https://github.com/HongjieZhou0329/RSVideo).

## License

Released under the MIT License. See [`LICENSE`](LICENSE).
