# tex-quarto-reveal — User Manual

## Deck layout

Every deck lives in its own directory:

```
my-talk/
├── _header.yml        ← Quarto YAML (edit this to change theme, options)
├── theme.scss         ← copied from skill templates; edit for visual changes
├── figures/           ← all images used by slides (paths are deck-root-relative)
├── slides/            ← one .md file per slide — this is what you edit
│   ├── 01-title.md
│   ├── 02-motivation.md
│   └── ...
├── slides.qmd         ← BUILD ARTIFACT — do not edit directly
└── rendered/
    └── slides.html    ← final output
```

**Rule:** edit files in `slides/`. Do not edit `slides.qmd` — it is overwritten every time you rebuild.

---

## Rebuilding after edits

From anywhere:

```bash
bash /path/to/.claude/skills/tex-quarto-reveal/scripts/rebuild.sh path/to/my-talk
```

Or if you are already in the deck directory:

```bash
SKILL=~/.claude/skills/tex-quarto-reveal
bash $SKILL/scripts/rebuild.sh .
```

This does two things in sequence:
1. Assembles `slides.qmd` from all `slides/*.md` files (sorted by filename)
2. Renders `slides.qmd` → `rendered/slides.html`

---

## Slide file conventions

Each `.md` file in `slides/` becomes one or more slides.

```markdown
---
slide: 3
title: "My slide title"
section: "Main"
---

## Slide heading

Content here. Use standard Quarto/Markdown.

![](figures/my-plot.png){width="80%" fig-align="center"}
```

- The YAML front matter (`---…---`) is stripped at assembly time and ignored.
- The `slide:` field is optional metadata — slide order comes from **filename sort**, not the `slide:` number.
- Multiple `##` headings in one file → multiple slides in the output.
- Blank files are skipped automatically.
- **Image paths must be relative to the deck root** (e.g., `figures/foo.png`), not to the `slides/` subdirectory.

### Naming files to control order

Prefix with a zero-padded number:

```
01-title.md
02-motivation.md
10-algorithm.md
11-results.md
A01-appendix-models.md
```

To insert a slide between 10 and 11, name it `10b-new-slide.md` or renumber.

---

## Adding citations

Place the inline reference as plain text in the sentence, then attach a `![cite](...)` marker directly after it:

```markdown
Attention algorithms amplify emotional content (Kachwala et al., 2026)![cite](Kachwala, Z., Truong, B. T., Muralidharan, R., Kwak, H., An, J., & Menczer, F. (2026). PLURULE: A challenging benchmark for detecting rule violations of pluralistic communities on social media. In Proceedings of the 64th Annual Meeting of the Association for Computational Linguistics)

Following best practices for scientific software (Wilson, 2017)![cite](Wilson good enough practices scientific computing PLOS Computational Biology 2017 https://doi.org/10.1371/journal.pcbi.1005510)
```

The `![cite](...)` marker is:
- **Removed** from the body text
- **Formatted** into `"Last et al. Title (year)"`
- **Placed** in a small muted footer at the bottom of that slide

The formatted output appears as:

> Kachwala et al. PLURULE: A challenging benchmark for detecting rule violations… (2026)
> Wilson Good Enough Practices In Scientific Computing (2017)

**Two citations** on one slide → side-by-side columns.

### Accepted citation formats

| Format | Example |
|--------|---------|
| Structured | `Last, F., Last, F., & Last, F. (year). Title. Venue.` |
| Loose | `Last keywords year https://...` |

Missing fields are handled gracefully; the raw string is used as fallback.

---

## Changing the theme

Edit `theme.scss` in the deck directory (not the template). Variables at the top control all colors and fonts:

```scss
:root {
  --deck-bg:     #faf9f7;   /* slide background */
  --deck-accent: #c41e3a;   /* headings, bold, table headers */
  --deck-muted:  #595959;   /* secondary text, captions, footnotes */
  --deck-faint:  #cfc8bc;   /* dividers, borders */
}
```

---

## Render only (no assembly)

If you edited `slides.qmd` directly and just need to re-render:

```bash
cd path/to/my-talk
quarto render slides.qmd --output-dir rendered
```

Or with the render script:

```bash
bash ~/.claude/skills/tex-quarto-reveal/scripts/render_deck.sh slides.qmd rendered
```
`assemble_slides.py` and `render_deck.sh` are completely independent steps. Run either one alone whenever you need it.
---

## Troubleshooting

| Problem | Likely cause | Fix |
|---------|-------------|-----|
| Image not found | Path is relative to `slides/` instead of deck root | Change `../figures/foo.png` → `figures/foo.png` |
| Slide order wrong | Filename sort differs from intended order | Rename files with numeric prefix |
| `slides.qmd` changes disappear | It was overwritten by `rebuild.sh` | Edit in `slides/*.md` instead |
| Citation not appearing in footer | `![cite](...)` has a typo | Check the `!(` is `![` and parens are balanced |
| SCSS layer boundary error | `theme.scss` missing `/*-- scss:defaults --*/` | Add the two layer comments at the top of the file |
