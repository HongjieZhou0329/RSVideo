# RSVideo Minimal GitHub Release Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn the two-file RSVideo research code into a small GitHub-ready package without changing its algorithmic behavior.

**Architecture:** Split the model implementation into focused modules and expose dataset concerns through focused facade modules, while keeping the original filenames as compatibility entrypoints. Add only lightweight project metadata and tests that do not require private benchmark files.

**Tech Stack:** Python 3.10+, PyTorch, standard-library `unittest`, setuptools-compatible `pyproject.toml`.

## Global Constraints

- Do not add videos, JSONL benchmark data, checkpoints, or private paths.
- Preserve the existing public functions and command-line entrypoints.
- Keep the release minimal; do not introduce a training framework or experiment runner.
- Verify syntax and behavior before claiming completion.

---

### Task 1: Add release smoke tests

**Files:**
- Create: `tests/test_model.py`
- Create: `tests/test_dataset.py`

**Interfaces:**
- Tests consume the public package imports and pure functions exposed by the refactored modules.
- Tests produce a small, data-free regression suite for evidence parsing, reward calculation, safe paths, and module exports.

- [ ] **Step 1: Write the tests first**
- [ ] **Step 2: Run `python -m unittest discover -s tests -v` and confirm the expected import failures before the split modules exist.**

### Task 2: Split model modules

**Files:**
- Create: `model/config.py`
- Create: `model/core.py`
- Create: `model/evidence.py`
- Create: `model/rewards.py`
- Modify: `model/RSVideo.py`
- Create: `model/__init__.py`

**Interfaces:**
- `model.config` owns `RSVideoConfig`, `RSVideoOutput`, and `ParsedEvidence`.
- `model.core` owns `RSVideo` and imports configuration dataclasses from `model.config`.
- `model.evidence` owns evidence parsing and token annotation mapping.
- `model.rewards` owns evidence/background/cost/total reward helpers and `grpo_advantages`.
- `model.RSVideo` remains executable and re-exports the public names.

- [ ] **Step 1: Move definitions without semantic edits.**
- [ ] **Step 2: Update the compatibility entrypoint and package exports.**
- [ ] **Step 3: Run model tests and the smoke test.**

### Task 3: Split dataset modules

**Files:**
- Create: `dataset/schema.py`
- Create: `dataset/loader.py`
- Create: `dataset/selection.py`
- Create: `dataset/audit.py`
- Create: `dataset/materialize.py`
- Modify: `dataset/RSVideo10K.py`
- Create: `dataset/__init__.py`

**Interfaces:**
- `dataset.schema` groups constants, `ReleaseError`, `BuildConfig`, `RecordSource`, and record normalization exports.
- `dataset.loader` groups JSONL loading, deterministic serialization, and record digest exports.
- `dataset.selection` groups base validation, candidate preparation, and deterministic selection exports.
- `dataset.audit` groups selection summaries and audit report exports.
- `dataset.materialize` groups media references, copying, package writing, and release-building exports.
- `dataset.RSVideo10K` remains the compatibility implementation and CLI module.

- [ ] **Step 1: Add thin responsibility-grouped dataset facades and preserve imports.**
- [ ] **Step 2: Update package exports without changing the existing CLI implementation.**
- [ ] **Step 3: Run dataset tests and `python dataset/RSVideo10K.py --help`.**

### Task 4: Add GitHub release files

**Files:**
- Create: `README.md`
- Create: `LICENSE`
- Create: `.gitignore`
- Create: `requirements.txt`
- Create: `pyproject.toml`

- [ ] **Step 1: Document installation, entrypoints, layout, and data exclusion.**
- [ ] **Step 2: Add minimal metadata and ignore rules.**
- [ ] **Step 3: Compile all package and test modules.**

### Task 5: Final verification

- [ ] Run `python -m unittest discover -s tests -v`.
- [ ] Run `python -m compileall -q dataset model tests`.
- [ ] Run `python dataset/RSVideo10K.py --help`.
- [ ] Run `python model/RSVideo.py` if PyTorch is installed.
- [ ] Inspect the final file list and confirm no data, checkpoints, caches, or absolute paths were added.
