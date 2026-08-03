# RSVideo

Minimal research-code release for RSVideo-style visual token selection, evidence parsing, reward calculation, and RSVideo10K data packaging.

This repository intentionally contains source code only. Videos, benchmark JSONL files, model checkpoints, private paths, and experiment outputs are excluded from the release.

## What is included

- `model/`: PyTorch implementation of the RSVideo visual compression module.
- `model/evidence.py`: canonical temporal/regional evidence parsing and token-mask utilities.
- `model/rewards.py`: evidence-aware reward terms and group-normalized advantages.
- `dataset/`: RSVideo10K public-record validation, deterministic selection, auditing, and materialization helpers.
- `tests/`: small smoke tests that do not require the private benchmark data.

## Quick start

The model path requires Python 3.10+ and PyTorch.

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell
# .\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Run the data-free package tests:

```bash
python -m unittest discover -s tests -v
```

Run the model smoke test:

```bash
python model/RSVideo.py
```

Inspect the dataset-release CLI:

```bash
python dataset/RSVideo10K.py --help
```

For an editable local install:

```bash
python -m pip install -e .
```

## Package layout

```text
model/
├── config.py       # dataclasses and validated model configuration
├── core.py         # RSVideo neural module
├── evidence.py     # response parsing and annotation mapping
├── rewards.py      # reward and advantage functions
├── smoke_test.py   # tiny deterministic end-to-end check
└── RSVideo.py      # backward-compatible executable entrypoint

dataset/
├── schema.py       # records, constants, and path/record validation
├── loader.py       # JSONL loading and deterministic hashes
├── selection.py    # candidate preparation and deterministic selection
├── audit.py        # aggregate audits and summaries
├── materialize.py  # media/package writing
└── RSVideo10K.py   # backward-compatible CLI entrypoint
```

The split modules are the preferred import locations. The original filenames remain available so existing scripts can transition gradually:

```python
from model import RSVideo, RSVideoConfig, parse_evidence_tag
from dataset import BuildConfig, load_release, select_records
```

## Data directory contract

The dataset builder expects release roots containing split files under `en/`, for example:

```text
release-root/
├── en/
│   ├── train.jsonl
│   ├── val.jsonl
│   └── test.jsonl
└── media/
    └── ...
```

Each public record must use relative `media/...` references. The validation layer rejects absolute paths, unsafe path components, non-English public text, malformed options, and duplicate identities. Refer to the function docstrings in `dataset/schema.py` and `dataset/RSVideo10K.py` for the complete release contract.

## Reproducibility notes

- Model evaluation defaults to deterministic budget allocation when the module is in evaluation mode.
- Dataset selection and public-record hashing use canonical JSON and stable sorting.
- The repository does not claim benchmark numbers; results must be generated from a separately prepared dataset and recorded with the relevant experiment configuration.

## License

Released under the MIT License. See [LICENSE](LICENSE).
