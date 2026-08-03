# RSVideo README Redesign Design

## Goal

Rewrite the repository README in an English research-code style inspired by the public structure of [MiliLab/Any2Any](https://github.com/MiliLab/Any2Any), while documenting only capabilities that are present in this release.

## Scope

- Modify `README.md` for the public-facing rewrite and add a self-contained `figures/README.md` catalog.
- Add cropped PNG previews under `figures/preview/` while keeping the original PDFs unchanged.
- Keep the existing `index.html`, source layout, tests, and license unchanged.
- Use the following sections: title/project identity, news, abstract, repository structure, installation, usage, dataset contract, reproducibility, citation, and statement/contact.
- Preserve the current source-only disclosure: no private videos, benchmark JSONL files, checkpoints, or experiment outputs are included.
- Do not invent benchmark numbers, released weights, paper metadata, dataset download links, or unsupported training/inference commands.

## Content decisions

- The README will be English-first to match the reference repository's research-code presentation.
- A short status note will identify this as a minimal source release and distinguish runnable smoke tests from full experiments.
- Usage examples will be copied from the verified commands already supported by the repository:
  `python -m unittest discover -s tests -v`, `python model/RSVideo.py`, `python dataset/RSVideo10K.py --help`, and editable installation.
- The dataset section will describe the `release-root/en/*.jsonl` and `media/` contract without exposing local paths or private data.
- The visual section will map the method, dataset pipeline, dataset overview, evidence visualization, benchmark plots, and 26 task examples to the corresponding checked-in figures.
- README embeds will use cropped PNG previews; original PDFs remain linked as downloadable artifacts.
- Citation will use a clearly marked section that asks maintainers to insert the final paper BibTeX, rather than presenting fabricated bibliographic data.

## Acceptance criteria

1. The README follows the reference's scannable research-repository rhythm without copying its project-specific claims.
2. Every command and module path in the README exists in the repository.
3. The README states the PyTorch requirement and the limitation that the release does not include benchmark data or checkpoints.
4. The existing six unit tests remain passing.
5. All README image and PDF links resolve to checked-in files.
6. The rewritten README and figure catalog are committed and pushed to `HongjieZhou0329/RSVideo` on `main`.
