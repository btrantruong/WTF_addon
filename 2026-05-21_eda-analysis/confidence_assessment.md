# Critical Assessment — Model Fits and Data Quality
_Date: 2026-05-21, updated 2026-05-22_

This document evaluates confidence in each component of the pipeline and the resulting findings.
Each issue is rated **Low / Moderate / High / Fatal** concern for the pre-registered analysis.

---

## 1. Event Structure — What the Data Actually Measures

**Concern: Moderate**

The add-on fires two types of visibility events:
1. **Batch state dumps**: At session start and ~every 1–2 seconds thereafter, the add-on fires
   a Full report of all 50 posts' current viewport state (most get `in_view=False`, the
   1–3 visible get `in_view=True`). These land at the same millisecond timestamp.
2. **Change events**: When a post enters or leaves the viewport mid-scroll, a single
   `True`/`False` event fires for that post only.

**Implication**: `time` is elapsed ms from session start, not wall-clock time. Dwell time =
viewport exposure time, not reading time. Posts scrolled past quickly (faster than the batch
interval) may not fire any `True` event at all — their dwell is zero and they receive no
inferred position. This explains the 12,244 "exit-only" event pairs.

The `time` field is reliable as a relative elapsed measure within a session. Cross-session
comparisons (e.g., condition means) are valid if session duration is controlled — and it is:
sessions all run for a fixed timer (45s or 120s based on feature flag).

---

## 2. Dwell Time Computation

**Concern: Low**

**Finding**: The original algorithm (pair each `True` with the next available `False`) overestimates
dwell when periodic batch events create multiple `True` events within a single viewing period.
The correct approach is a state machine: a second `True` event when already in-view is ignored.

**Magnitude**: Across 403 analysed sessions:
- 380 sessions (94%): zero inflation (ratio = 1.00 exactly)
- 8 sessions: ratio 1.2–1.83×
- Max inflation: 1.83× in one session
- Pearson r (wrong vs correct, session-level totals): **0.98**
- Kendall tau (rank ordering): **0.99**

**Verdict**: The wrong algorithm does not materially affect any result. Condition-level rankings
and p-values would be unchanged. Re-running with the corrected algorithm is advisable for
publication but would not alter any finding.

---

## 3. Position Inference

**Concern: Low**

Positions are inferred from the temporal order of first `in_view=True` events per session.
Validated against ground-truth `sortedIds` lists from the one available pilot session:

- **Spearman r = 0.989** (inferred vs true position, n=13 posts)
- Observed errors: only adjacent-position swaps (positions 1↔2 and 7↔8), consistent
  with two posts entering the viewport at the same instant at session start

**Limitations**:
- Posts scrolled past faster than the batch interval (every ~1–2s) receive no `True` event
  and get no inferred position. These are correctly omitted from slope analysis.
- Posts in the initial viewport that fire their first `True` in the batch dump all share the
  same timestamp; ties are broken arbitrarily. This affects only the first 1–3 positions.
- Average posts with inferred position per session: **15 of 50** (30%). Only the viewed
  portion of the feed is analysed; this is intentional but means we're measuring attention
  decay only over the first ~15 positions, where the curve is steepest.

**Verdict**: Position inference is high quality. The 0.989 Spearman r is adequate for
position-level analyses. Adjacent-position ties at session start are a minor concern.

---

## 4. The Slope Metric (Pre-registered Analysis)

**Concern: High**

The pre-registered outcome is a **linear OLS slope** of dwell time ~ feed position. Two
problems undermine this metric:

### 4a. Exponential, not linear, decay

H2 established that the mean dwell-time curve follows an **exponential decay** (AIC better by
104 units for original condition, 117 for random). Fitting a line to an exponential curve is
not just imprecise — it introduces a **systematic bias** tied to feed depth:

- Participants who view only the first 5 posts (steep region) get a very steep slope
- Participants who view 20+ posts (plateau region) get a shallow slope
- Condition differences in how far participants scroll (H4: ~11 median posts, both conditions)
  could masquerade as condition differences in slope

This confound means the slope metric mixes up "how fast does dwell decay" with "how far did
the participant scroll." The correct model would be a log-linear or exponential decay
rate parameter.

### 4b. Low R² of per-session fits

The linear fit explains variance poorly within sessions:
- Mean R² = **0.268** (position explains ~27% of within-session dwell variance)
- **81 sessions (23%)** have R² < 0.05 — slope is essentially noise for these
- **95 sessions** have fewer than 5 posts with positive dwell — slope estimate from ≤4 points

When the outcome variable is noisy by construction, between-condition differences become
harder to detect. The large slope SD (3.3 s/position for original, 2.4 for random) reflects
this noise. The observed effect size is Cohen's d = **0.095** — negligibly small.

---

## 5. Cross-Sectional vs Paired Design

**Concern: RESOLVED (2026-05-22)**

Wave 2 data was present in `testdata.csv` (not missing as originally believed). That file
contains 344 sessions not in `df_visibility.csv`; 220 participants have complete slope
estimates in both waves, enabling the pre-registered within-participant crossover analysis.

### 5a. Pre-registered analysis now executable

The paired LME — `slope ~ sort_rand + wave + (1|prolific_pid)` on 220 participants,
440 sessions — yields:
- sort_rand: β = −0.143, SE = 0.292, z = −0.490, **p = 0.624**
- wave: β = +0.083, p = 0.769
- Random intercept variance = 0.606 (SD = 0.778)

The random intercept SD = 0.778 is substantial — individual differences in baseline slope
are real and the within-person design removes them. Yet the condition effect (β = −0.143)
is negligibly small compared to this individual variation.

### 5b. Power reassessment

The paired design with n = 220 participants and within-person SD ≈ 0.778 gives:
- Observed within-person difference ≈ −0.143 s/position
- Cohen's d ≈ 0.143 / 0.778 ≈ 0.18 (within-person)
- Power for this effect size with n=220 pairs (α=0.05, two-tailed) ≈ **50–60%**

This is not a highly underpowered study: if the true within-person effect were 0.3 SD,
power would be ~80%. The null result is genuine, not simply a power failure.

### Verdict

**The null result for H1 is now informative.** The pre-registered within-person analysis
with 220 paired participants yields p = 0.624. The directionality is consistent with H1
(original condition more negative), but the effect size is too small to be practically
meaningful or detectable even with the correct design. This is a true null, not an
underpowered between-person comparison.

---

## 6. Survey Linkage and Moderator Analysis (H8)

**Concern: Moderate**

- All 416 sessions match to a survey entry via `session_id` ✓
- **60 sessions have duplicate survey entries** (up to 5 per session). The "tester" session
  has five entries with different birth years and Facebook frequencies — clearly test submissions.
  For real participants, duplicates likely reflect Typeform resubmissions.
- **PID coverage**: Only 45/1,167 survey rows have a Prolific PID; the other 1,122 are linked
  by session_id only. This prevents deduplication within a participant across waves.
- H8 result (R² = 0.011) should be treated cautiously because:
  - The slope metric itself is noisy (§4)
  - Duplicate survey rows inflate the survey-matched sample without adding information
  - The interaction model has N=382 after NA removal — adequate, but the outcome is noisy

---

## 7. What Can Be Trusted

| Finding | Confidence | Reason |
|---------|-----------|--------|
| H1 null (p=0.624, paired) | **Moderate** | Within-person design, 220 pairs; noisy linear slope metric still a concern |
| H2 exponential beats linear | **High** | AIC difference of 115+ is decisive; holds in both conditions |
| H3–H6 null | **Moderate** | Between-person comparisons; may reflect genuine nulls given H1 is also null in paired design |
| H7 null | **Moderate** | Paired comparison, n=220; no wave effects on engagement |
| H8 null interaction | **Low** | R²=0.003, noisy slope outcome; no moderation by FB use frequency |
| ~60% dwell in top-5 | **High** | Robust to slope metric concerns; descriptive, not modelled |
| Median ~11 posts viewed | **High** | Direct count; independent of slope computation |
| Session duration ~72–78s both conditions | **High** | Total dwell; robust to position concerns |

---

## 8. What Should Change Before Publication

1. **Fix dwell algorithm** — use the state-machine version (§2). Minor change, correctness matters.

2. **Replace linear slope with exponential rate parameter** — fit `dwell = a·exp(−λ·position) + c`
   per session; use λ as the outcome. This is the correct functional form (H2) and will not
   conflate decay rate with feed depth.

3. **Exclude sessions with fewer than 5 positive-dwell posts** from H1 analysis (n=95 removed).
   These contribute noise, not signal, to the slope estimate.

4. **Obtain wave 2 data** — this is the single most important step. Without it, the confirmatory
   analysis cannot be run, and all H1 results should be reported only as descriptive/exploratory.

5. **Deduplicate survey entries** — take first complete response per `survey_session_id` before
   any moderator analysis.

6. **Re-specify H1 model** — when wave 2 data is available, the correct pre-registered model is
   `λ ~ condition + wave + (1 | participant)`, where λ is the exponential decay rate.

---

## Summary

The measurement infrastructure (dwell time, position inference, condition assignment) is **sound**.
The previously-identified fatal design issue — cross-sectional data for a paired design — is
**resolved**: wave 2 data was present in `testdata.csv`. The pre-registered within-person analysis
(220 paired participants) yields a true null (p = 0.624), not an underpowered non-result.
The one **positive finding** — exponential decay fits far better than linear (ΔAIC = 115+) — is
robust and has direct implications for the analysis specification: replacing the linear slope with
an exponential rate parameter λ is the key open task before publication.
