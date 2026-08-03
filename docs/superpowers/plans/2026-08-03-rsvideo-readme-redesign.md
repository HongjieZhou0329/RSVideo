# RSVideo README Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rewrite `README.md` into an English-first research-code landing page modeled on the section rhythm of Any2Any, without adding unsupported claims.

**Architecture:** This is a documentation-only change. The README will describe the existing `model/`, `dataset/`, and `tests/` interfaces, then provide verified installation and smoke-test commands. Existing source files and the GitHub Pages homepage remain untouched.

**Tech Stack:** Markdown, Python 3.10+, PyTorch, Git.

## Global Constraints

- Keep the release source-only: do not document or add private videos, benchmark JSONL files, checkpoints, or experiment outputs.
- Use English as the primary README language.
- Do not claim benchmark numbers, released model weights, dataset download links, or training scripts that are not present.
- Keep all commands aligned with the checked-in files and current test commands.

---

### Task 1: Rewrite the public README

**Files:**
- Modify: `README.md`
- Reference: `docs/superpowers/specs/2026-08-03-rsvideo-readme-redesign-design.md`

**Interfaces:**
- Consumes: existing `model/`, `dataset/`, `tests/`, `requirements.txt`, and `pyproject.toml`.
- Produces: a scannable README containing project identity, status, abstract, structure, setup, usage, dataset contract, reproducibility note, citation guidance, and statement/contact.

- [ ] **Step 1: Replace the current README with the approved section structure**

  Use these concrete sections and commands:

  ```markdown
  # RSVideo: Evidence-Aware Visual Token Selection for Video Reasoning

  ## 🔥 News
  ## 🌞 Overview
  ## 🧱 Repository Structure
  ## 🔨 Usage
  ### Installation
  ### Package Tests
  ### Model Smoke Test
  ### Dataset CLI
  ## 📦 Dataset Contract
  ## 🔁 Reproducibility
  ## ⭐ Citation
  ## 🎺 Statement
  ```

  The overview must describe the actual release as a modular source package for visual token selection, evidence parsing, reward calculation, and RSVideo10K release preparation. It must explicitly say that this repository is not a benchmark-results release.

- [ ] **Step 2: Verify documentation references**

  Run:

  ```powershell
  $readme = Get-Content -Raw README.md
  @('model/core.py','model/evidence.py','model/rewards.py','dataset/RSVideo10K.py','tests/','requirements.txt','pyproject.toml') | ForEach-Object {
      if ($readme -notmatch [regex]::Escape($_)) { throw "README is missing $_" }
  }
  ```

  Expected: no exception and exit code 0.

- [ ] **Step 3: Run the repository verification**

  Run:

  ```powershell
  python -B -m unittest discover -s tests -v
  python -B dataset/RSVideo10K.py --help > $null
  git diff --check
  ```

  Expected: six unit tests pass, the dataset CLI exits successfully, and `git diff --check` reports no whitespace errors.

- [ ] **Step 4: Commit the README update**

  ```powershell
  git add README.md docs/superpowers/specs/2026-08-03-rsvideo-readme-redesign-design.md docs/superpowers/plans/2026-08-03-rsvideo-readme-redesign.md
  git commit -m "docs: refresh RSVideo research README"
  ```

- [ ] **Step 5: Push and verify the public repository**

  ```powershell
  git push origin main
  git fetch origin main
  git status --short --branch
  git rev-parse HEAD
  git rev-parse origin/main
  ```

  Expected: push succeeds, the working tree is clean, and the two commit IDs match.
