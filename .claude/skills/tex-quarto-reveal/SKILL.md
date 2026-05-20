---
name: tex-quarto-reveal
description: "create, revise, and render polished scientific presentation slides from a .tex manuscript, notes, or an existing quarto deck using a 3-layer pipeline: (1) extract and restructure scientific content, (2) author editable slides in quarto, and (3) render and review with reveal.js. use when the user wants academic or research slides, conference talks, lecture decks, seminar decks, figure-driven presentations, or help converting paper content into modifiable reveal.js/quarto slides with strong visual design, balanced cognitive density, and explicit review of figures, labels, arrows, and narrative flow."
---

# Overview

Build scientific slide decks with a 3-layer pipeline:

1. **Content extraction and restructuring** from `.tex`, notes, and figures
2. **Deck authoring in Quarto** as the editable source of truth
3. **Rendering and review in reveal.js** for visual quality and delivery

The canonical editable output is `slides.qmd` plus theme files and referenced assets. Prefer Quarto/reveal.js over raw HTML when the user needs a deck that remains easy to modify later.

Keep the workflow reproducible. Do not treat the input paper as slide text to be copied section-by-section. Convert it into a talk with a clear rhetorical arc, controlled density, and deliberate visual emphasis.

## Core principles

- **Restructure, do not transcribe.** A paper is not a slide deck.
- **One idea per slide.** Split dense material aggressively.
- **Balanced cognitive load.** Aim for smoothness across the deck rather than maximizing density on individual slides.
- **Code-first figures when available.** Reuse or regenerate scientific figures and tables from source code when possible.
- **Editable outputs.** The user should be able to swap figures, revise wording, and tune arrows or annotations without rewriting the deck.
- **Distinctive but professional design.** Avoid generic slide aesthetics.
- **Review loops are required.** Rendering success is not enough; check rhetoric and graphics placement explicitly.

## Default directory structure

When creating a new deck, prefer this layout:

```text
project/
├── source/
│   ├── paper.tex
│   ├── notes.md
│   └── refs.bib
├── figures/
│   ├── fig1.svg
│   ├── fig2.png
│   └── ...
├── build/
│   ├── outline.md
│   ├── story_map.json
│   └── asset_manifest.json
├── slides.qmd
├── theme.scss
├── custom.css
└── rendered/
    ├── slides.html
    └── slides.pdf
```

The exact structure may vary, but preserve the separation between source material, generated deck sources, and rendered outputs.

# Modes

## Mode A — New deck from `.tex` or notes

Use this when the user has a manuscript, lecture notes, rough notes, or findings and wants a new Quarto/reveal.js deck.

## Mode B — Revise an existing Quarto deck

Use this when the user already has `slides.qmd`, theme files, or a reveal.js deck and wants to improve narrative, visuals, density, or figure handling.

## Mode C — Replace or improve figures and visual annotations

Use this when the main need is to swap figures, revise arrows, fix labels, improve captions, or adjust how visual evidence is shown in an existing deck.

## Mode D — Render and review only

Use this when the deck source already exists and the task is to compile, inspect, and improve it through review loops.

# Workflow

## Phase 1 — Intake

Clarify only the minimum needed to proceed:

- what the main source is (`.tex`, notes, or existing deck)
- audience and setting (conference, seminar, lecture, internal talk)
- target length or approximate slide count
- whether figures already exist and in what formats
- whether the user wants a close-to-paper deck or a talk-optimized restructuring

If the request is already concrete, proceed without unnecessary questions.

## Phase 2 — Extract and restructure content

Read the source material and produce a talk structure, not a paper summary.

Create these working artifacts when helpful:

- `build/outline.md` — candidate slide outline
- `build/story_map.json` — claims, evidence, visuals, dependencies, risky dense areas
- `build/asset_manifest.json` — figure/table inventory and usage plan

From the source, identify:

- the central claim and contribution
- the audience’s likely prior knowledge
- the minimum background needed for comprehension
- the key findings worth visual emphasis
- equations that belong on slides versus in notes
- figures and tables that should be reused, simplified, redrawn, or omitted
- sections that are too dense to survive intact

Apply these rhetorical rules:

- titles should usually make assertions, not merely name topics
- sequence slides by argument and delivery logic, not by paper section order
- keep the audience’s cognitive load roughly balanced across the deck
- allow occasional deliberate density spikes only when they create rhetorical impact

For detailed rhetoric guidance, consult `references/rhetoric.md`.

## Phase 3 — Style discovery

Use these options in order:
1. If `tex-quarto-reveal/templates/theme.scss` exists. Use it directly. 

2. If `theme.scss` doesn't exists,
Default to a restrained editorial research theme inspired by long-form print journalism unless the user asks for a different direction.

Design theme rules:

- **Typography:** use a high-contrast serif display face for headings and a highly legible body face for all explanatory text, bullets, tables, and figure labels. Keep body text in the same legible sans-serif system used in `theme.scss`; do not switch body copy to a decorative serif.
- **Palette:** use warm paper backgrounds, charcoal text, faint rules, and a single crimson accent for emphasis. Avoid saturated multi-color palettes.
- **Layout behavior:** prefer clean grid layouts, generous margins, thin dividers, and asymmetric editorial compositions over boxed dashboard layouts.
- **Figure treatment:** keep figures on a paper-like surface with subtle borders. Use accent color only to guide attention, not to decorate every element.
- **Motion:** keep animation minimal and presentation-safe. Use restrained reveal effects only when they clarify narrative sequence.
- **Mood:** aim for scholarly, elegant, and calm rather than glossy, futuristic, or overly branded.

When authoring or revising `theme.scss`, preserve legibility first: strong text-background contrast, comfortable line spacing, and readable sizes for dense scientific material.


3. When the user has not specified a visual direction, propose 2–3 concrete reveal.js style directions instead of asking abstract aesthetic questions.

Each proposed direction should be described in terms of:

- typography
- color palette
- layout behavior
- figure treatment
- motion restraint or emphasis
- fit for the audience and subject matter

Prefer professional, distinctive styles that suit scientific material. Avoid generic “AI deck” aesthetics.

If the user asks for alternatives, propose variants that stay within this editorial family rather than jumping to generic tech-conference aesthetics. Consult `references/style-system.md` when deciding among theme refinements. 

## Phase 4 — Author the editable deck in Quarto

Generate individual slide files as the **editable source of truth** under `slides/`, plus a `_header.yml` for the Quarto YAML block. `slides.qmd` is a build artifact assembled from these files — do not ask the user to edit it directly.

### Title-slide suppression

When the deck opens with a custom title slide (e.g., `.section-intro`), suppress the Quarto auto-generated preamble slide by **omitting `title`, `author`, and `date` from the YAML**. Use `pagetitle:` for the browser tab title instead.

```yaml
---
format:
  revealjs:
    theme: [default, theme.scss]
    ...
pagetitle: "My Talk Title"
---
```

Do **not** use `include-in-header` CSS (`display: none`) as a workaround — RevealJS still registers the hidden section as a navigation slot, leaving a blank first slide.

**Rule:** place no content between the YAML block and the first `##` heading. Quarto revealjs renders any pre-`##` document-level content as a standalone empty section. If a file-header comment is needed, place it inside the first `##` slide.

### slides/ directory structure

Each file in `slides/` is one slide (or a sequence of slides if it contains multiple `##` headings). Files are sorted alphabetically to determine slide order; name them with a numeric prefix:

```
slides/
  01-title.md
  02-motivation.md
  03-research-questions.md
  ...
  A01-appendix-models.md
```

Each file has optional YAML front matter (stripped at assembly time) and Quarto-ready slide content:

```markdown
---
slide: 3
title: "Research questions"
section: "Main"
---

## Research questions

Content here…
```

### _header.yml

Contains the Quarto YAML block **without** the `---` delimiters:

```yaml
title: "My Talk"
format:
  revealjs:
    theme: [default, theme.scss]
    slide-number: true
    smaller: true
    margin: 0.10
```

### Keeping slides/*.md in sync with slides.qmd

`slides.qmd` is assembled from `slides/*.md` — it is a build artifact. If the user edits `slides.qmd` directly during a revision session (bypassing the individual files), push those changes back into the corresponding `slides/NN-*.md` files before the session ends. Changes made only to `slides.qmd` will be overwritten on the next full pipeline run.

If the deck was created without `slides/*.md` (e.g., imported from an existing `.qmd`), create the individual files by splitting `slides.qmd` on `---` separators during the first revision session.

### Conventions for slide files

- **Image paths** must be relative to the deck root (e.g., `figures/foo.png`), not relative to the `slides/` subdirectory
- Each file should begin with a `##` heading; multiple `##` headings in one file produce multiple slides
- Blank files (after stripping front matter) are skipped automatically
- Do not hard-code absolute paths

Also generate supporting files as needed:

- `theme.scss`
- `custom.css`
- copied or cleaned figure assets under `figures/`
- speaker note scaffolding where helpful

Consult `references/quarto-patterns.md` for concrete authoring patterns.

## Phase 4b — Citations (optional)

If slides reference prior work, use the citation syntax directly in the `.md` source files.

### Syntax

Place the inline reference as plain text, followed immediately by a `![cite](...)` marker:

```markdown
…emotional content is amplified by recommendation algorithms (Kachwala et al., 2026)![cite](Kachwala, Z., Truong, B. T., Muralidharan, R., Kwak, H., An, J., & Menczer, F. (2026). PLURULE: A challenging benchmark for detecting rule violations of pluralistic communities on social media. In Proceedings of the 64th Annual Meeting of the Association for Computational Linguistics)

…following best practices (Wilson, 2017)![cite](Wilson good enough practices scientific computing PLOS Computational Biology 2017 https://doi.org/...)
```

The `![cite](raw text)` marker accepts two citation forms:
- **Structured**: `Last, F., Last, F., & Last, F. (year). Title. Venue.`
- **Loose**: `Last keywords year <optional URL>`

Both are formatted into `"Last et al. Title (year)"` and placed in a `.cite-footer` div at the slide bottom (muted, 0.5em, thin top border). Multiple citations on one slide are arranged in two columns.

The `![cite](...)` marker is consumed by `assemble_slides.py` and never reaches Quarto.

## Phase 5 — Render

### Assemble then render (standard workflow)

When slides live in `slides/*.md`, always assemble first:

```bash
# From the skill directory:
bash scripts/rebuild.sh path/to/deck

# Or step by step from the deck directory:
python3 /path/to/skill/scripts/assemble_slides.py .
quarto render slides.qmd --output-dir rendered
```

`rebuild.sh` calls `assemble_slides.py` then `render_deck.sh` in sequence.

### Render only (when slides.qmd is already correct)

```bash
bash scripts/render_deck.sh path/to/deck/slides.qmd path/to/deck/rendered
# or directly:
quarto render slides.qmd --output-dir rendered
```

When the project structure uses an output directory, keep rendered outputs under `rendered/`.

If PDF output is requested or useful, also render or print to PDF after the HTML version works.

Use scripts from `scripts/` when provided instead of rewriting ad hoc shell commands.

### After a successful render — emit slides_editable.md

After every successful render, write `slides_editable.md` in the deck root. This is the post-processed, self-contained editable source — no assembly step required to re-render it.

Generate it by concatenating:
1. A minimal YAML block (format settings only — **no `title`, `author`, or `date`**; use `pagetitle:` for the browser tab title)
2. All `slides/*.md` content with per-file frontmatter stripped

Place a single-line comment as the first line of the first `##` slide (never between YAML and the first `##` heading):

```markdown
---
format:
  revealjs:
    theme: [default, theme.scss]
    slide-number: true
    ...
pagetitle: "My Talk Title"
---

## {.section-intro}
<!-- Edit here → quarto render slides_editable.md --output-dir rendered -->
```

The user can then edit `slides_editable.md` and re-render without touching the full pipeline:

```bash
quarto render slides_editable.md --output-dir rendered
# → rendered/slides_editable.html
```

## Phase 6 — Required review loop

Do not stop after a successful render.

Run at least these review passes:

### Pass 1 — Builder review

Check:

- deck renders successfully
- no missing assets
- slide order is coherent
- titles are informative
- no obviously overloaded slides
- theme and layout are consistent

### Pass 2 — Rhetoric review

Check:

- narrative flow
- claim-evidence progression
- density balance across slides
- whether background material is too long or too thin
- whether slide titles carry the argument
- whether the talk still reflects the user’s pedagogy or scientific emphasis

### Pass 3 — Graphics review

Check explicitly for silent visual errors that rendering may not report:

- arrows pointing at the wrong thing
- labels misplaced relative to data or shapes
- legends obscuring important content
- cropped axis labels or captions
- annotations too small to read in presentation mode
- inconsistent visual emphasis between figures
- numerical or labeling inconsistencies introduced during editing

If figures include arrows or annotations embedded in SVG or external assets, inspect those assets directly when possible rather than assuming they are correct.

For full checklists, consult `references/review-checklist.md`.

Revise and render again until the deck passes the review loop to a reasonable standard.

# Slide-level rules

Apply these defaults unless the user explicitly wants a different style:

- one main idea per slide
- one visual focal point per slide whenever possible
- prefer 3–5 bullets over long lists
- split dense derivations across slides
- move secondary detail to speaker notes, appendix, or backup slides
- avoid shrinking text just to preserve a slide boundary
- prefer splitting a slide over crowding it

Use equations sparingly and only when they materially improve understanding. If an equation is central, isolate it and explain the role of each term rather than pasting a dense block.

# Figure handling rules

Prefer editable figure assets when possible:

- `svg` for diagrams and annotation-heavy figures
- high-resolution `png` only when vector is unavailable
- generated figures from source code when reproducibility matters

When selecting figures:

- keep only figures that advance the argument
- simplify multi-panel figures if only one panel matters
- rewrite captions for talk context rather than paper context
- ensure figure text remains legible at slide scale

When a figure is too dense:

- crop or isolate the relevant region
- split the figure across slides
- rebuild a simplified version
- add a progressive explanation across consecutive slides

# Output expectations

The preferred output bundle for a new deck is:

```text
slides.qmd              # build artifact (assembled from slides/*.md)
slides_editable.md      # self-contained editable source; render directly
theme.scss
custom.css              # optional
figures/                # referenced assets
rendered/slides.html
rendered/slides.pdf     # optional or when requested
build/outline.md        # optional but recommended
build/story_map.json    # optional internal artifact
build/asset_manifest.json
```

When revising an existing project, preserve the user’s structure when practical and modify only what is needed.

## Quick-edit workflow (always communicate to user after render)

After every successful render, tell the user which file to edit and which command re-renders without the full pipeline:

**Single-file edit** (simpler — edit one file, no assembly):
```bash
# Edit slides_editable.md, then:
quarto render slides_editable.md --output-dir rendered
```

**Multi-file edit** (finer-grained — one file per slide):
```bash
# Edit slides/NN-name.md, then:
bash scripts/rebuild.sh .
```

# Resource map

Consult these files when needed:

- `references/rhetoric.md` — rhetoric, density, and narrative design for scientific talks
- `references/style-system.md` — visual direction, typography, color, and anti-generic design rules
- `references/quarto-patterns.md` — reveal.js and Quarto authoring conventions and examples
- `references/review-checklist.md` — builder, rhetoric, and graphics review checklists
- `templates/base.qmd` — starter deck structure
- `templates/theme.scss` — starter visual theme
- `scripts/extract_tex.py` — deterministic extraction of structure, figures, labels, and equations from `.tex`
- `scripts/assemble_slides.py` — assembles `slides.qmd` from `slides/*.md`; extracts citations and injects footer divs
- `scripts/rebuild.sh` — wraps assemble + render in one command
- `scripts/render_deck.sh` — rendering wrapper
- `scripts/check_assets.py` — asset validation

# Implementation notes

- Keep `SKILL.md` compact and move long guidance into references.
- Prefer deterministic scripts for brittle tasks like `.tex` extraction, asset checking, and rendering wrappers.
- Test any included scripts before packaging the skill.
- Remove unused example files before packaging.
- Preserve lowercase `name` and `description` in frontmatter.

# Success criteria

A successful run of this skill produces a deck that is:

- rhetorically stronger than the source paper
- editable without reauthoring from scratch
- visually distinctive but professionally appropriate
- balanced in density across slides
- careful with figures, labels, arrows, and annotations
- rendered successfully in Quarto/reveal.js
- ready for further manual refinement by the user
