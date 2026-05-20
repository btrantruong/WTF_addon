# Quarto and reveal.js patterns

## Purpose

Use this guide when authoring or revising `slides.qmd`. The deck should remain easy to edit while taking advantage of Quarto and reveal.js features.

## Basic structure

A minimal deck usually looks like this:

```qmd
---
title: "Talk title"
format:
  revealjs:
    theme: [default, theme.scss]
    slide-number: true
    chalkboard: false
    preview-links: auto
    controls: true
    transition: fade
    incremental: false
    smaller: false
---

## Framing title

Opening hook or subtitle.

## Main result

Short framing sentence.

![](figures/result-1.svg)
```

Keep the YAML simple. Add options only when they solve a real problem.

## Slide boundaries

- `##` starts a new slide.
- Use short slide titles.
- Prefer assertion titles for content slides.
- Use divider slides sparingly for major sections only.

## Speaker notes

Use notes for delivery detail, caveats, or reminders that do not belong on-screen.

```qmd
## Identification comes from staggered exposure

Main visual or bullets.

::: notes
Explain why pre-period differences do not identify the effect.
Mention robustness result if asked.
:::
```

## Columns

Use columns for comparisons, method/result pairings, or figure-plus-interpretation layouts.

```qmd
## Why the design is credible

:::: {.columns}
::: {.column width="55%"}
![](figures/design-diagram.svg)
:::
::: {.column width="45%"}
- Variation comes from phased rollout
- Exposure timing is predetermined
- Pre-trends are visually flat
:::
::::
```

Do not use columns when one figure already fills the slide well.

## Incremental revelation

Use incremental lists or fragments only when sequencing helps understanding.

```qmd
## Three things matter

::: incremental
- exposure timing
- baseline heterogeneity
- outcome persistence
:::
```

Avoid making every list incremental.

## Figure-first slide

Good default pattern for result slides:

```qmd
## Treatment effects are largest in high-risk regions

![](figures/main-result.svg){fig-alt="Coefficient plot showing larger effects in high-risk regions."}

Small interpretation line or callout.
```

Keep the figure dominant.

## Figure plus takeaway pattern

```qmd
## The placebo test is visually flat

:::: {.columns}
::: {.column width="68%"}
![](figures/placebo.svg)
:::
::: {.column width="32%"}
**Takeaway**

No systematic movement appears before treatment.
:::
::::
```

## Backgrounds

Use backgrounds sparingly and mostly for title or divider slides.

```qmd
## What changed after rollout

{background-image="figures/hero.jpg" background-size="cover"}
```

Ensure text remains readable over backgrounds.

## Classes and reusable patterns

Use classes to distinguish slide roles.

```qmd
## Main result {.result-slide}

## Why this matters {.implication-slide}

## Backup: additional robustness {.appendix-slide}
```

Then style these in `theme.scss` or `custom.css`.

## Appendix structure

Keep appendix slides in the same qmd file unless the deck becomes unwieldy.

Use a clear divider:

```qmd
## Appendix
```

## Handling dense material

When a slide gets too dense, prefer this order of fixes:

1. cut text
2. split into two slides
3. move detail to notes
4. move detail to appendix
5. redesign the visual

Do not default to `.smaller` or scrollable slides unless the user explicitly wants that trade-off.

## Theme files

Use `theme.scss` for the main theme and `custom.css` only for small overrides or generated classes.

Good uses for `theme.scss`:
- fonts
- colors
- title hierarchy
- shared layout classes
- figure and caption styling
- appendix / result / implication slide variants

Good uses for `custom.css`:
- one-off repair rules
- generated helper classes
- experimental overrides

## Figure file guidance

Prefer:
- `svg` for diagrams, plots, and annotation-heavy figures
- high-resolution `png` only when vector is unavailable
- stable filenames so swapping assets is easy

Keep paths simple:
- `figures/main-result.svg`
- `figures/design-overview.png`

## Render guidance

Typical render command:

```bash
quarto render slides.qmd
```

If the deck is part of a larger project, ensure paths resolve relative to the qmd location.

## Final authoring test

A well-authored qmd deck should make these edits easy:

- swap a figure path
- rewrite a slide title
- split one slide into two
- change theme colors or fonts
- add a backup slide
- adjust speaker notes without disturbing the visible slide
