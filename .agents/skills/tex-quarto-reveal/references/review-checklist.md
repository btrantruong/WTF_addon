# Review checklist

Use this checklist after deck generation. Rendering success is not sufficient. A deck passes only when builder, rhetoric, and graphics checks all look sound.

## Pass 1 — Builder review

### Structure
- Does the deck render successfully?
- Are all figures, tables, and backgrounds present?
- Do links and references resolve?
- Is slide order coherent?
- Are section dividers used consistently?
- Are appendix or backup slides clearly separated from the main flow?

### Density and fit
- Does each slide fit comfortably in presentation view?
- Has the deck avoided crowding instead of shrinking text excessively?
- Would any slide be clearer if split into two?
- Are there too many bullets, visual panels, or equations on any one slide?

### Theme consistency
- Are title sizes, body sizes, and caption sizes consistent?
- Are colors used for meaning rather than decoration?
- Are emphasis styles consistent across slides?
- Does the same visual concept look the same everywhere?

### Asset integrity
- Are all figure paths valid?
- Are raster assets sharp enough?
- Are SVGs rendering correctly?
- Are aspect ratios preserved?

## Pass 2 — Rhetoric review

### Argument flow
- Does the deck present a visible question → method → result → implication chain?
- Do slide titles carry the argument?
- Is the talk optimized for audience comprehension rather than manuscript order?
- Does each slide answer a clear “why am I seeing this?” question?

### Cognitive load
- Is cognitive demand reasonably balanced across the deck?
- Are dense slides rare and intentional?
- Are there any sudden jumps that require unexplained background?
- Could a novice in the target audience recover if they momentarily lost the thread?

### Slide quality
- Does each slide have one main idea?
- Do bullets help, or should they become a visual?
- Are key takeaways stated explicitly rather than left implicit?
- Are conclusion and transition slides doing real rhetorical work?

### Pedagogy / scientific fidelity
- Does the deck preserve the user’s intended scientific emphasis?
- Has simplification distorted the claim or evidence?
- Are caveats included where they materially affect interpretation?
- Has important uncertainty been removed incorrectly?

## Pass 3 — Graphics review

### Silent visual errors
- Are arrows pointing to the intended objects?
- Are labels attached to the correct curves, bars, nodes, or regions?
- Are annotations offset correctly, not drifting due to resizing?
- Are legends obscuring important data?
- Are axis titles, tick labels, or captions cropped?
- Are multi-panel figure labels aligned and readable?

### Readability
- Can all important text inside figures be read from presentation distance?
- Are callouts large enough and positioned well?
- Are color differences visible and meaningful?
- Would grayscale printing destroy interpretation?

### Quantitative fidelity
- Do verbal descriptions match the plotted values?
- Are highlighted comparisons actually the ones described in the title?
- Are units, scales, and baselines correct?
- If a figure was simplified or redrawn, was any quantitative meaning changed?

### Consistency
- Are figure styles consistent enough across the deck?
- Are the same variables or groups shown with the same colors / symbols?
- Are confidence intervals, uncertainty bands, or significance markers handled consistently?

## Repair rules

When an issue is found:

- prefer fixing the source asset or slide source, not patching visually without understanding the cause
- if density is the problem, split the slide before shrinking text
- if a figure is too dense, crop, simplify, or sequence it across slides
- if the title undersells or misstates the point, rewrite the title first
- if an annotation is wrong, inspect coordinates or the original figure source when possible

## Final release check

The deck is ready only when:

- the main narrative can be reconstructed from slide titles alone
- no slide feels crowded by accident
- figures are readable and semantically correct
- arrows, labels, and legends say exactly what the presenter intends
- the deck is editable without major rework
