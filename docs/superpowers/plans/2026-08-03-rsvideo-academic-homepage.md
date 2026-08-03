# RSVideo Academic Homepage Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a polished, responsive academic project homepage for RSVideo with a non-overlapping Hero composition and an intentionally empty BibTeX section.

**Architecture:** Keep the site dependency-free and GitHub Pages compatible. Use one semantic `index.html` containing page markup and scoped CSS variables/components; use CSS-only decorative layers inside a bounded visual board so decoration cannot overlap the title content. Reuse paper-derived facts from `main.tex`, with no fake download or repository links.

**Tech Stack:** HTML5, CSS3, vanilla browser APIs, GitHub Pages.

## Global Constraints

- The Hero title must occupy at most two lines at the desktop layout width.
- Grid, orbit, and tilted card decoration may remain only inside the visual board and must not overlap the text column.
- The mobile layout must stack content and visual board without negative-margin collisions.
- The final BibTeX section must remain empty; do not add a citation entry.
- No external JavaScript dependency or build step.

---

### Task 1: Replace placeholder page with semantic academic layout

**Files:**
- Modify: `index.html`

**Interfaces:**
- Produces stable same-page anchors: `#overview`, `#benchmark`, `#method`, `#results`, `#bibtex`.
- Produces a `.hero-copy` text column and a `.visual-board` decoration boundary for later visual CSS.

- [ ] **Step 1: Add semantic page regions and source-grounded content**

Replace the placeholder document with a complete HTML5 page. Use the exact paper title and author list from `main.tex`. Include verified facts `10,773` instances, `1.47M` frames, `17.02h` footage, `2,731` fixed test instances, and `26` evaluated backbones. The BibTeX code element must contain no citation text, only a visible `Coming soon` placeholder outside the empty code block.

- [ ] **Step 2: Add navigation and accessible controls**

Add a light header with the RSVideo mark, five anchor links, and paper/code/dataset buttons. Use ordinary links and `aria-label` for decorative controls; no JavaScript menu is needed.

- [ ] **Step 3: Add content modules below the Hero**

Add Overview, Benchmark, Method, Results, and BibTeX sections. Keep claims source-grounded: current VLMs struggle with small local evidence, short-lived states, and scene-constrained spatial relations; RSVideo focuses on evidence-aware spatiotemporal selection and background compression.

### Task 2: Implement non-overlapping visual system and responsive styling

**Files:**
- Modify: `index.html`

**Interfaces:**
- `.visual-board` is the only positioned decoration context.
- `.hero-copy` stays in normal document flow and never receives decorative absolute children.

- [ ] **Step 1: Define tokens and base layout**

Add CSS variables for canvas, ink, muted text, cyan, coral, lime, borders, shadow, and radius. Set `box-sizing`, visible focus styles, balanced heading wrapping, and a two-column Hero grid with a minimum gap of `clamp(28px, 5vw, 84px)`.

- [ ] **Step 2: Build the visual board from bounded layers**

Inside `.visual-board`, create `.board-grid`, three `.orbit` layers, `.board-core`, and three `.evidence-card` elements. Use `overflow: hidden`, `isolation: isolate`, and explicit `inset`/`z-index` values. The board core and cards must have stable dimensions so no card can move into `.hero-copy`.

- [ ] **Step 3: Add motion-safe decoration**

Use short animations only for orbit rotation and card float. Add `@media (prefers-reduced-motion: reduce)` to disable animation and transforms. Decorative elements must be `aria-hidden="true"` unless they convey the adjacent accessible label.

- [ ] **Step 4: Add responsive rules**

At `max-width: 960px`, reduce board height and card sizes. At `max-width: 720px`, change Hero to one column, remove card rotation, place the board after the copy, and avoid negative margins so elements cannot collide.

### Task 3: Add lightweight visual assets and metadata

**Files:**
- Modify: `index.html`

**Interfaces:**
- Uses CSS visual cards and text labels so the page works when deployed with only `index.html`.

- [ ] **Step 1: Add paper metadata**

Set the page title, description, theme color, and canonical GitHub Pages URL. Do not add an `og:image` that does not exist in the repository.

- [ ] **Step 2: Add visual evidence snippets**

Represent the three board cards with abstract CSS frame strips and labels `PERCEPTION`, `REASONING`, and `EVIDENCE FOCUS`, avoiding invented photographs or unavailable paths.

### Task 4: Validate and commit the repository change

**Files:**
- Test: `index.html` via parser and local browser

- [ ] **Step 1: Run static content checks**

Run:

```powershell
rg -n 'RSVideo: Are Your Vision-Language Models Ready|10,773|1.47M|17.02h|Coming soon|id="bibtex"' index.html
```

Expected: all required markers appear; the BibTeX block is empty and contains no citation entry.

- [ ] **Step 2: Start a local server**

Run `python -m http.server 4173` from the repository root and verify `http://127.0.0.1:4173/` loads.

- [ ] **Step 3: Browser-check desktop and mobile layout**

Inspect the local page in the in-app browser at desktop and mobile widths. Confirm the title is at most two lines at desktop, the visual board is separate from the copy column, and the BibTeX code element has empty text content.

- [ ] **Step 4: Review diff and commit**

Run:

```powershell
git diff --check
git status --short
git add index.html docs/superpowers/specs/2026-08-03-rsvideo-academic-homepage-design.md docs/superpowers/plans/2026-08-03-rsvideo-academic-homepage.md
git commit -m "feat: redesign RSVideo academic homepage"
```

Expected: no whitespace errors and one commit containing only the intended homepage and planning documents.
