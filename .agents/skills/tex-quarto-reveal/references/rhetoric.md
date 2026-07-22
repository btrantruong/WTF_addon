# Scientific deck rhetoric

## Purpose

Use this guide when converting a paper, manuscript, lecture notes, or findings into slides. The goal is not faithful transcription. The goal is a talk that is easier to follow, easier to deliver, and easier to remember than the source text.

## Core doctrine

### 1. Make the argument legible

A scientific talk should make the audience feel that each slide was inevitable.

Build a visible chain:

- what question matters
- why the audience should care
- what the key claim is
- what evidence supports it
- what the audience should conclude

Prefer argument order over manuscript order.

### 2. Titles should usually carry the point

Weak title:
- Results
- Identification strategy
- Robustness checks

Better title:
- Treatment effects are largest in high-baseline-risk regions
- Identification comes from staggered exposure, not pre-trends
- The main result survives alternative bandwidths and controls

Section labels are acceptable for divider slides, appendix slides, and occasional orientation slides. Most content slides should advance an assertion.

### 3. One idea per slide

A slide can contain supporting detail, but the audience should be able to answer this question immediately:

> What is the one thing I should take away from this slide?

If the answer is “three things” or “it depends,” split the slide.

### 4. Balance cognitive load across the deck

Do not let slide 7 carry the weight of three slides while slide 12 says almost nothing.

Aim for roughly even marginal benefit to marginal cost across slides:

- each slide should earn its place
- no slide should ask the audience to decode too many new ideas at once
- smoothness matters more than local density maximization

Use deliberate spikes only when rhetorically justified:

- a surprising result
- a key design insight
- a vivid number or visual reveal

These should feel intentional, not accidental.

### 5. Separate paper logic from talk logic

A paper often optimizes for completeness and reference value.
A talk optimizes for comprehension in sequence.

This means:

- compress literature review heavily
- delay technical detail until motivation exists
- restate the claim before showing dense evidence
- revisit the main question after detours
- move edge cases and derivations to backup slides when possible

## Recommended narrative shapes

## Shape A — Problem → Design → Result → Meaning

Best for empirical conference talks.

1. Why the question matters
2. What makes the problem hard
3. What variation / design identifies the answer
4. Main result
5. Interpretation
6. Robustness / scope / limits

## Shape B — Tension → Resolution

Best when the deck hinges on a puzzle or contradiction.

1. Present a tension, puzzle, or surprising fact
2. Show why naive explanations fail
3. Introduce the model / design / mechanism
4. Resolve the tension with evidence
5. State the broader implication

## Shape C — Build-up by layers

Best for technical or methodological talks.

1. Minimal intuition
2. Core setup
3. One assumption at a time
4. Main proposition or design step
5. One worked example or visual verification
6. Limits and generalization

## Slide archetypes

## Opening slide

Should answer, implicitly or explicitly:

- what is this about
- why should I care
- what domain am I in

Avoid decorative but empty openings.

## Motivation slide

Use one clear hook:

- a fact
- a visual contrast
- a question
- a failure of current understanding

Do not stack all motivations at once.

## Design / method slide

Prefer simple diagrams, staged builds, or one compact equation with verbal interpretation.

Do not show the full machinery unless the audience truly needs it.

## Results slide

Lead with the answer, then show the evidence.
Do not make the audience infer the conclusion from a busy chart without guidance.

Useful pattern:

- title states result
- figure highlights the relevant comparison
- one short annotation explains what matters
- one sentence notes magnitude or meaning

## Robustness slide

Do not dump a wall of checks.
Cluster them.

Examples:

- “The result is not driven by bandwidth choice”
- “The result survives alternative outcome definitions”
- “The result is strongest where the mechanism predicts”

## Conclusion slide

Do more than repeat bullets.
Give:

- the answer
- why it matters
- what the audience should now believe

## Detail management

Move material out of the main deck when it does not serve first-pass comprehension:

- long derivations
- exhaustive robustness tables
- extended literature comparisons
- implementation minutiae
- extra subgroup cuts

Send these to:

- speaker notes
- appendix slides
- backup deck sections

## Handling equations

Use equations only when they improve understanding.

When including one:

- isolate it
- enlarge it
- explain roles of symbols in words
- visually emphasize the one or two terms that matter
- split derivations across slides rather than shrinking them

## Handling bullets

Bullets are not neutral. They increase parsing cost.

Prefer:

- 3–5 bullets maximum
- noun-verb structure
- parallel grammar
- one line each when possible

Replace bullets with visuals when the comparison is spatial, temporal, or quantitative.

## What to cut first when a slide is too dense

1. background the audience already knows
2. second-order caveats
3. duplicate labels or prose that restates the figure
4. less important sub-panels
5. notation that can move to notes or appendix

## Final rhetoric test

Before rendering final output, ask:

- can each slide’s point be said in one sentence?
- do titles carry the talk’s logic without the body text?
- does the deck feel smoother than the source document?
- are dense moments intentional rather than accidental?
- if the audience misses one slide, can they recover on the next one?
