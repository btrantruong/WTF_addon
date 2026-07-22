# Manuscript Critique

**Date**: 2026-05-24
**Paper**: `main.tex` — "Does Feed Sorting Algorithm Affect Attention Decay? A Two-Wave Within-Participant Crossover Experiment on Facebook"

---

## Summary

The paper reports a pre-registered, two-wave crossover experiment testing whether
Facebook's algorithmic feed sorting causally affects attention decay. Using a
browser add-on, 220 participants each experienced their own captured feed content
under both original and randomised sorting. The pre-registered outcome (linear
slope) and an exponential re-specification (λ) both yield consistent null results
within persons. All secondary attention outcomes are null. The paper's main
contribution is a clean causal null using a within-person design, combined with
a curve-shape finding (exponential beats linear) that has methodological implications
for future work.

---

## Top Findings

### Top Risks

1. **No introduction or literature context** — The draft begins at Research Design.
   A reviewer will immediately flag the absence of a framing section: why does
   Facebook's sorting order *a priori* warrant attention decay effects? Without
   citing Lorenz & Spreen or the broader engagement-and-algorithm literature,
   the paper lacks the context to evaluate whether the null is surprising,
   expected, or underspecified.

2. **Generalisability of the null is unaddressed** — The study measures attention
   to a *re-displayed* feed (Phase 2), not natural browsing. Participants knew the
   add-on was running. The null may reflect the artificial stimulus design rather
   than the absence of a real-world sorting effect. This limitation must be stated
   explicitly in a Limitations section; its absence will be a primary reviewer concern.

3. **Power for the exponential re-specification is not reported** — H1b is performed
   on only 144 paired participants (vs. 220 for H1). The paper states Cohen's d ≈ 0.046
   but does not report the achieved power for this subset. If power for H1b is low,
   the null is less informative than it appears. Reviewers will ask whether the
   smaller paired subset introduces selection bias (participants whose sessions were
   fittable in both waves).

### What to Preserve

- **Explicit between-person vs. within-person contrast** for λ (Sections 5.2/5.3)
  is a model example of communicating why a crossover design was needed. This is
  rare in social media experiments and should be highlighted, not buried.
- **Table 2 (summary of hypotheses)** is complete, well-structured, and provides
  the correct pre-registration marker (*). Keep it.
- **Equation–result linkage** throughout Section 5 (each result references the
  model equation) makes the paper auditable.

### Anticipated Reviewer Questions

1. *Why was the study limited to 50 posts? Could the sorting effect manifest
   only later in the feed (beyond position 15 viewed on average)?*
2. *Were participants aware they were viewing a re-displayed (not live) feed?
   How might demand effects have suppressed differential attention?*
3. *What do λ values of 0.165 (median) mean substantively? How many seconds of
   dwell difference corresponds to the observed non-significant β = 0.125?*
4. *The wave habituation effect (λ decreases in Wave 2, p = .034) is intriguing —
   what is the theorised mechanism? Is this related to familiarity with content
   previously seen, or fatigue with the add-on interface?*
5. *Why is H8 analysed between-person (OLS) rather than as a cross-level
   moderation in the LME used for H1? Between-person OLS conflates within- and
   between-person variance for the moderator.*

---

## Detailed Comments

### 1. Literature and Novelty

**Gap — no introduction exists.** The paper opens with the abstract and
jumps to Research Design (Section 1). A reviewer cannot assess novelty without
at least one paragraph situating the work relative to:
- Algorithmic curation effects on content exposure (e.g., Bakshy et al., 2015;
  Lorenz-Spreen et al., the article already in `report/articles/`).
- Position and attention decay in feed contexts (the pre-registration cites
  https://arxiv.org/abs/2207.07478 as the closest precedent — cite it).
- Within-person crossover designs in social media experiments (rare; worth stating).

**Suggested fix**: Add a 3–4 paragraph Introduction before Section 1. At minimum,
establish: (a) why sorting order might affect attention, (b) what prior work found
or did not find, (c) why a within-person design is methodologically superior to
prior between-person comparisons.

### 2. Methodological Rigor

**H8 is specified between-person (OLS) while H1 is within-person (LME).**
The Moderator analysis (Eq. 3) regresses session-level outcomes on condition and
Facebook use frequency without accounting for the repeated-measures structure.
This means the H8 standard errors are anti-conservative for participants contributing
two sessions. The correct specification would add a `(1|prolific_pid)` random intercept.

**Suggested fix**: Replace the H8 OLS with a mixed-effects model including a random
intercept, consistent with H1. Report whether results change (they likely will not,
given R² = 0.003, but the specification should be correct).

**Session subset for H1b is smaller than H1 (144 vs. 220 pairs).** The paper
states the exponential fit requires ≥5 posts, but does not discuss whether the
76 participants lost between H1 and H1b differ systematically by condition or
engagement level. If participants with shallow sessions (short dwell) drop out
of H1b, the λ estimate is biased toward participants with detectable decay.

**Suggested fix**: Add a one-sentence comparison of the H1b subset vs. full H1
subset on key session characteristics (mean posts viewed, total dwell). If the
dropped 76 participants differ, note the direction of potential bias.

**Wave coverage asymmetry**: 421 Wave 1 sessions vs. 252 Wave 2 sessions.
The paper notes this in Section 2.2 but does not explain the shortfall or whether
attrition was differential by condition. A reviewer will ask whether the ~40%
attrition from Wave 1 to Wave 2 is informative.

**Suggested fix**: Add one sentence in Section 2.2 reporting whether attrition
between waves differs by condition assignment (e.g., a χ² test), or if the shortfall
reflects natural dropout from Prolific studies.

### 3. Causal Claims and Confounders

**The abstract uses appropriately cautious language.** The phrase "sorting order
does not causally affect attention allocation" is justified given the within-person
crossover design, and the between-person λ artefact is correctly explained.

**One potential overclaim in Section 1.3**: "This within-participant stimulus re-use
ensures that any condition difference in attention reflects sorting order rather than
content differences." This is true for content *identity*, but not for *familiarity*:
participants may attend differently to content they previously saw on their real feed
vs. content that is new to them. This is the key external-validity concern (risk #2
above). The current claim is too strong.

**Suggested fix**: Qualify: "...ensures content identity is held constant across
conditions; differences in familiarity-mediated processing cannot be excluded."

### 4. Data Quality and Limitations

**No Limitations section exists.** The following limitations must be stated
before submission:
- Re-displayed feed (Phase 2) may not elicit the same behaviour as natural
  Facebook browsing, especially if participants were aware the content was
  captured from their previous session.
- The add-on only captures viewport-entry and exit events, not eye-tracking or
  reading comprehension — "dwell time" proxies attention exposure, not processing depth.
- Median of only 11 posts viewed per session: the experiment effectively measures
  attention to the first ~15 positions, where exponential decay is steepest. Effects
  in the plateau region (positions 15–50) cannot be assessed.
- Prolific sample: US/UK adults who use Facebook and agreed to install a browser
  add-on. This is more technically sophisticated and willing to be studied than the
  general Facebook population.

**Suggested fix**: Add a Limitations subsection (6 lines) after the Summary of Results.

**Dwell algorithm correction note** (Section 3.2) correctly discloses the state-machine
fix. The phrasing "A session-level state machine was used" implies the corrected version
was used in the analysis — this is accurate and should be kept. Confirm in code that
`wrangle.py` uses the state-machine version before final submission.

### 5. Generalizability

**No discussion of generalizability.** The null result — that sorting does not affect
attention — applies specifically to: (a) the first ~15 re-displayed posts; (b) a
Prolific convenience sample; (c) a within-participant design where each participant
serves as their own control. Whether the result generalises to natural browsing or to
other platforms is unknown and must be stated.

**Suggested fix**: One paragraph in a Discussion section or within a Limitations section
addressing scope.

### 6. Mechanism

**No mechanistic discussion.** The paper reports what happened but not why. The null
result and the wave habituation effect (λ decreases in Wave 2) both have plausible
mechanistic explanations: familiarity with content, reduced novelty in Wave 2,
or the artificial re-display context suppressing condition differences. The wave
effect alone is interesting enough to deserve a sentence of interpretation.

**Suggested fix**: A brief Discussion section (3–5 paragraphs) is expected for any
journal submission. At minimum: (a) interpret the null in the context of the
artificial re-display design, (b) note the wave habituation and possible mechanisms,
(c) state practical implications for platform design and future research.

### 7. Clarity and Presentation

**The abstract is accurate and specific.** Statistical values (β = −0.143, p = .624,
ΔAIC = 115) are reported correctly. Condition language is precise. No issues.

**Section labelling**: Section 0 is titled "Research Design" — use Section 1 (not 0)
for standard journal conventions.

**Equation numbering**: Equations 1–3 are well-numbered and referenced in the text.
Equation 3 references the wrong section number in the Results — H8 OLS is defined
in Section 4.6 but called Equation~3 in Section 5.8 correctly. No issue.

**Table 2 footnote**: The between-person λ confound note (`\textsuperscript{a}`) is
correct and necessary. Keep it.

**Figures**: All figures are referenced in the text and have captions describing both
axes and how quantities were computed. Figure 8 (H8 moderators) uses subfigures — the
caption correctly distinguishes (a) slope and (b) λ outcomes. No issues.

**Missing sections for journal submission**: Introduction, Discussion, Limitations,
and References are absent. These are essential before any journal submission.

---

## Recommended Priority Order for Revision

1. Add Introduction (3–4 paragraphs; cite Lorenz-Spreen, arxiv:2207.07478, Bakshy 2015)
2. Add Limitations subsection (re-display design, Prolific sample, viewport proxy)
3. Add Discussion section (wave habituation mechanism, null interpretation, implications)
4. Fix H8 to use LME instead of OLS
5. Report attrition by condition (Wave 1 → Wave 2 dropout)
6. Qualify the "ensures any difference reflects sorting" claim in Section 1.3
7. Confirm `wrangle.py` uses state-machine dwell correction before final submission
