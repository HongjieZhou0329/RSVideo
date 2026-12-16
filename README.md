# RSVideo: Are Your Vision-Language Models Ready for Remote Sensing Videos?

<p align="center">
  A modular research-code release for evidence-aware visual token selection, response parsing, reward calculation, and RSVideo10K data preparation.
</p>

<p align="center">
  <a href="https://arxiv.org/abs/2608.02039"><img src="https://img.shields.io/badge/arXiv-2608.02039-B31B1B?logo=arxiv&amp;logoColor=white" alt="arXiv: 2608.02039"></a>
  <a href="https://hongjiezhou0329.github.io/RSVideo/"><img src="https://img.shields.io/badge/Project%20Page-RSVideo-007C91?logo=githubpages&amp;logoColor=white" alt="RSVideo Project Page"></a>
  <a href="https://huggingface.co/datasets/HongjieZhou0329/RSVideo-Bench"><img src="https://img.shields.io/badge/Hugging%20Face-RSVideo--Bench-FFD21E?logo=huggingface" alt="RSVideo-Bench on Hugging Face"></a>
  <a href="https://github.com/HongjieZhou0329/RSVideo/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.10%2B-blue.svg" alt="Python 3.10+"></a>
</p>

## 🔥 News

- **2026.12** — 🎉 [RSVideo](https://arxiv.org/abs/2608.02039) has been accepted to **AAAI 2027**!

- **2026.12** — [RSVideo-Bench](https://huggingface.co/datasets/HongjieZhou0329/RSVideo-Bench) is now publicly available on Hugging Face!

- **2026.08** — The source code is available on GitHub.

## 🌞 Overview

RSVideo is organized around evidence-aware visual token selection for video reasoning. Given visual tokens and a question representation, the model estimates token-level evidence, allocates a fixed visual budget between local evidence and compact background context, and returns the selected/compressed representation together with diagnostic scores.

The release also provides lightweight utilities for parsing canonical temporal/regional evidence tags and computing evidence-aware rewards. The `dataset/` package contains the validation, deterministic selection, audit, and materialization helpers used to prepare an RSVideo10K-style public release.

This repository is a **source release**. It provides the reusable implementation and release contracts, but it does not claim benchmark results and does not bundle the private or media-heavy assets required for a full experiment.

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
├── figures/             # Paper figures and README-friendly previews
│   ├── preview/         # Cropped PNG previews used below
│   └── leaf/            # 26 fine-grained task examples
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

## 🖼️ Visual Summary

The release includes the companion figures used to explain the method, dataset construction, task coverage, and qualitative evidence visualizations. The PNGs below are cropped, README-friendly previews; the original PDFs remain available for download in [`figures/`](figures/).

### Method Overview

<p align="center">
  <img src="figures/preview/RSVideo.png" alt="RSVideo method overview" width="100%">
</p>

RSVideo combines visual and question representations with a policy-based visual token selector. The selector focuses on spatiotemporal evidence using global saliency, question relevance, temporal change, evidence-score fusion, and region priors. It then compresses valuable background context under a question-conditioned token budget before passing sparse visual tokens to the language model. The implementation boundary is exposed through [`model/core.py`](model/core.py), [`model/evidence.py`](model/evidence.py), and [`model/rewards.py`](model/rewards.py).

Download the original figure: [`RSVideo.pdf`](figures/RSVideo.pdf).

### Dataset Construction

<p align="center">
  <img src="figures/preview/PIPELINE.png" alt="RSVideo dataset construction pipeline" width="100%">
</p>

The dataset workflow covers source registration and decoding, data cleaning, spatiotemporal evidence annotation, question-and-answer correction, quality gates, independent review, and non-overlapping split release. The resulting public-facing artifacts are represented by the RSVideo-Instruct and RSVideo-Bench labels in the figure; the media-heavy source data and benchmark records are not bundled in this code release.

Download the original figure: [`PIPELINE.pdf`](figures/PIPELINE.pdf).

### Dataset Overview and Task Coverage

<p align="center">
  <img src="figures/preview/rsv10k-overview.png" alt="RSVideo10K dataset overview" width="100%">
</p>

The overview organizes the task space into perception and reasoning branches with 26 leaf-level tasks. The examples cover scene and target perception, action understanding, temporal ordering, trajectory reasoning, spatiotemporal localization, cross-window consistency, and constraint relaxation. The figure also summarizes the released visual evidence statistics and source composition.

Download the original figure: [`rsv10k-overview.pdf`](figures/rsv10k-overview.pdf).

### Evidence Focusing Visualization

<p align="center">
  <img src="figures/preview/hot.png" alt="Evidence focusing visualization" width="100%">
</p>

This qualitative visualization compares raw visual information with attention or evidence maps from two training stages on spatial, temporal, and cross-window questions. It is included as an interpretive companion figure; the source-only release does not include the private experiment logs or the original visualization pipeline.

Download the original figure: [`hot.pdf`](figures/hot.pdf).

### Benchmark Visualizations

<p align="center">
  <img src="figures/preview/fig1.png" alt="RSVideo-Bench and Video-MME comparison" width="100%">
</p>

<p align="center">
  <img src="figures/preview/radar.png" alt="Capability breakdown radar chart" width="100%">
</p>

These figures are included to document the accompanying release materials and the intended benchmark/task dimensions. They are not regenerated by the data-free smoke tests in this repository, and this source-only package does not claim to reproduce the plotted numbers without the separately prepared benchmark data, checkpoints, and experiment configuration.

Original figures: [`fig1.pdf`](figures/fig1.pdf) and [`radar.pdf`](figures/radar.pdf).

### Representative Task Examples

<p align="center">
  <img src="figures/preview/leaf_contact_sheet.png" alt="RSVideo task examples contact sheet" width="80%">
</p>

The 26 task examples use a consistent format: video-frame evidence, a question with plausible distractors, task taxonomy labels, and the verified answer. The complete PDF catalog is available in [`figures/README.md`](figures/README.md), including scene perception, action understanding, temporal reasoning, trajectory reasoning, and cross-window constraint tasks.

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

If you find RSVideo helpful, please give it a ⭐ and cite it as follows:

[Paper](https://arxiv.org/abs/2608.02039)

```bibtex
@misc{zhou2026rsvideo,
  title         = {RSVideo: Are Your Vision-Language Models Ready for Remote Sensing Videos?},
  author        = {Hongjie Zhou and Shiqin Wang and Haoyang Chen and Haonan Guo and Di Wang and Juhua Liu and Fu Lin and Yong Luo},
  year          = {2026},
  eprint        = {2608.02039},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CV},
  url           = {https://arxiv.org/abs/2608.02039}
}
```

The citation follows the metadata published on arXiv:2608.02039.

## 🎺 Statement

This repository is provided as a compact research-code release for inspection, extension, and reproducibility work. For questions, bug reports, or collaboration requests, please open an issue in the [RSVideo repository](https://github.com/HongjieZhou0329/RSVideo).

## License

Released under the MIT License. See [`LICENSE`](LICENSE).
