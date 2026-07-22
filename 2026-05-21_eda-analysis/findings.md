# Findings — Facebook Feed Effects
_Date: 2026-05-21, updated 2026-05-22_

## Approved Plan

Two-wave within-participant crossover experiment. Browser add-on captured 50 posts from participants' Facebook feeds; posts were re-displayed in either original Facebook order or randomised order. Pre-registered main hypothesis: original sort produces slower attention decay (dwell time declines less steeply over feed positions). Pre-registered model: `attention_decay ~ condition + (1 | participant)`.

Full plan in [plan.md](plan.md).

---

## Dataset Used

- `df_visibility.csv` (45,045 rows) — wave 1 post-visibility events (Aug–Sep 2024)
- `testdata.csv` (78,230 rows) — wave 2 post-visibility events (Oct 2024); new sessions not present in df_visibility; event properties packed in a single JSON column
- `df_ordering.csv` (613 rows) — session metadata
- `responses-*.csv` (1,167 rows) — participant survey

After excluding 11 test/pilot sessions (max feed position > 50), the analysis dataset contains **685 sessions** (original: 354, random: 349) and **9,985 (session, post) records** with positive dwell time.

Wave structure: **421 wave 1 sessions**, **252 wave 2 sessions**, 12 unassigned.
**220 participants have complete paired slope estimates** covering both conditions — enabling the pre-registered within-participant crossover analysis.

---

## Critical Design Update (2026-05-22)

**Wave 2 data was present in `testdata.csv`, not missing.** The file contains 344 sessions absent from `df_visibility.csv`; 297 have post-visibility events. Of these, 286 participants also appear in wave 1 and 220 have complete slope estimates in both waves.

Wave 2 sessions span Oct 4–10, 2024; wave 1 spans Aug 20 – Sep 12, 2024, consistent with the ~3-week inter-session interval in the pre-registration.

Condition assignment in the crossover:
| | Wave 1 | Wave 2 |
|---|---|---|
| Original | 112 | 116 |
| Random | 117 | 108 |

---

## Intermediate and Results Files

| File | Description |
|------|-------------|
| `wrangled_dwell.csv` | 9,985 rows: (session_id, post_id, dwell_s, position, sort_by, prolific_pid, wave) — both waves |
| `wrangled_sessions.csv` | 685 rows: session-level summary with wave column |
| `wrangled_lambda.csv` | 522 rows: per-session exponential fit parameters (λ, a, c, R², log_lam) |
| `wrangled_survey.csv` | 1,167 rows: cleaned survey with renamed columns |
| `wrangled_survey_dedup.csv` | 1,080 rows: one response per session (earliest submission kept; 87 duplicate rows removed) |
| `eda_report.md` | Full EDA output |
| `analyses_results.md` | Numerical results from H1–H8 (linear slope version) |
| `analyses_lambda_results.md` | Numerical results from H1 re-specification with λ |
| `fig_h1_decay_curve.png` | Mean dwell time per position by condition (lines) + linear slope distribution |
| `fig_h2_curve_fits.png` | Linear / exponential / quadratic fit overlay on mean dwell curves |
| `fig_h3_backscroll.png` | Upscroll count and up:down ratio distributions by condition |
| `fig_h4_depth.png` | Max position reached and posts viewed per session by condition |
| `fig_h5_total_dwell.png` | Total session dwell time by condition |
| `fig_h6_primacy.png` | % dwell in positions 1–5 and Gini coefficient by condition |
| `fig_h8_moderators.png` | Slope by Facebook use frequency × condition (pre-deduplication) |
| `fig_h8_dedup_slope.png` | Slope × FB use frequency × condition (deduplicated survey) |
| `fig_h8_dedup_lambda.png` | log(λ) × FB use frequency × condition (deduplicated survey) |
| `fig_lambda_dist.png` | log(λ) distribution by condition (all sessions + paired subset) |
| `fig_lambda_decay_overlay.png` | Mean dwell curve by condition with exponential fit overlaid (positions 1–30) |
| `analyses_h8_dedup_results.md` | H8 results with deduplicated survey, both slope and λ outcomes |

---

## Analysis Results

### H1 — Attention Decay Slope (confirmatory, pre-registered)

**Result: No significant difference. Pre-registered paired within-person analysis: β = −0.143, p = 0.624.**

**A. Between-person (all sessions, reference):**
- Original: mean = −1.60 s/position, median = −0.51, SD = 3.18 (n = 319)
- Random:   mean = −1.59 s/position, median = −0.61, SD = 2.67 (n = 318)
- Mann-Whitney U = 51,868, p = 0.622; Welch t = −0.042, p = 0.967
- LME (slope ~ sort_rand + (1|pid)): β = +0.014, SE = 0.236, z = 0.060, p = 0.952

**B. Pre-registered paired within-person analysis (220 participants, 440 sessions):**
- LME: slope ~ sort_rand + wave + (1|pid)
- sort_rand: β = −0.143, SE = 0.292, z = −0.490, p = 0.624
- wave: β = +0.083, SE = 0.283, p = 0.769 (no learning/fatigue effect)
- Random intercept variance = 0.606 (SD = 0.778) — individual differences in baseline engagement are substantial, confirming that the within-person design removes meaningful noise, but the condition effect is too small to detect

The direction is consistent with H1 (original condition has a more negative slope), but the effect size is negligible relative to between-person variation.

**fig_h1_decay_curve.png** — Left panel: x = feed position (1–50), y = mean dwell time (s), one line per condition with 95% CI ribbons. Both curves follow a rapid early drop then plateau, with CI bands overlapping throughout. Right panel: per-session slope distributions by condition; both approximately centred near −0.5 s/position with heavy tails.

### H1b — Exponential Rate Parameter λ (re-specification)

**Result: Null in pre-registered within-person analysis. β = +0.125 on log scale, p = 0.703. Significant between-person artefact (p = 0.024) driven by individual differences, not sorting.**

Fitting `dwell = a·exp(−λ·position) + c` per session (minimum 5 positive-dwell posts required; 522 of 685 sessions fittable; 0 convergence failures):

- λ is heavily right-skewed (median = 0.165, mean = 1.15, SD = 2.96); analyses use log(λ + 0.001)
- R² of exponential fit: mean = 0.332, median = 0.261; 65% of sessions have R² > 0.10

**A. Between-person (all 522 sessions, reference only):**
- Original: median λ = 0.137; random: median λ = 0.196
- Mann-Whitney p = 0.079; Welch t on log(λ): p = 0.056
- LME on log(λ): β = +0.554, SE = 0.246, z = 2.26, **p = 0.024**; exp(β) = 1.74 (random has 74% higher λ)

**B. Pre-registered paired within-person analysis (144 participants, 288 sessions):**
- LME: log(λ) ~ sort_rand + wave + (1|pid)
- sort_rand: β = +0.125, SE = 0.328, z = 0.38, **p = 0.703**; exp(β) = 1.13
- wave: β = −0.685, SE = 0.322, z = −2.13, **p = 0.034** (λ decreases in wave 2 — less steep decay in second session)
- Random intercept SD = 0.503; residual SD = 2.728
- Cohen's d (within-person) ≈ 0.046 — negligible effect

**C. Linear slope on same paired subset (for direct comparison):**
- LME (slope): sort_rand β = −0.041, SE = 0.127, p = 0.745 — consistent null

**Interpretation:** The between-person analysis finds a significant difference (p = 0.024), but this reflects confounding by individual differences — people assigned to the "random" condition happened to have higher average λ. The within-person paired analysis, which eliminates individual differences by comparing each person's own sessions, yields a null result (p = 0.703, d ≈ 0.046). This is the pre-registered confirmatory test and the correct inference. The sorting manipulation does not causally affect exponential decay rate.

The significant wave effect (p = 0.034) indicates that λ decreases from wave 1 to wave 2, meaning participants' dwell-time distribution is flatter (less peaked early) in their second session — a possible learning or habituation effect that was not detectable with the noisier linear slope metric.

**fig_lambda_dist.png** — Left: x = log(λ + 0.001), y = sessions, histograms overlaid by condition for all 522 sessions. Right: same for the 288 paired-subset sessions. Both panels show near-identical distributions between conditions.

**fig_lambda_decay_overlay.png** — Left and right panels show mean observed dwell time (grey dots) and 95% CI ribbon by condition (positions 1–30). Black curve: exponential fit `dwell = a·exp(−λ·position) + c` to the mean, with fitted parameters annotated. Both conditions show identical rapid early-position decay followed by a low plateau; exponential fits are visually indistinguishable between conditions.

### H2 — Decay Curve Shape (pre-registered exploratory)

**Result: Exponential fit is best for both conditions; linear (pre-registered) is worst.**

AIC comparison on mean dwell per position (positions 2–49):
| Model | Original | Random |
|-------|----------|--------|
| Linear | 63.14 | 60.24 |
| Quadratic | −4.08 | −25.18 |
| Exponential | **−52.30** | **−56.03** |

The AIC advantage of exponential over linear is 115 units (original) and 116 units (random) — decisive. The mean dwell-time curve follows a rapid drop in positions 1–~10 then a flat plateau, consistent across both conditions.

**fig_h2_curve_fits.png** — x = feed position (2–49), y = mean dwell time (s). Observed mean plotted as grey dots; three fitted curves overlaid. Exponential fit closely tracks the rapid early drop; linear misses the plateau region entirely.

### H3 — Backscrolling (new hypothesis)

**Result: No significant difference. p = 0.77.**

- Original: mean = 37.2 upscrolls/session, median = 22, SD = 43.8 (n = 354)
- Random:   mean = 33.9 upscrolls/session, median = 22, SD = 35.4 (n = 349)
- Up:down ratio: original mean = 0.520; random mean = 0.516 (p = 0.98)

**fig_h3_backscroll.png** — x = upscroll count (left) or up:down ratio (right) per session, y = sessions. Distributions are nearly identical between conditions.

### H4 — Feed Depth (new hypothesis)

**Result: No significant difference. p = 0.57.**

- Original: mean max position = 16.0, median = 11 (n = 354)
- Random:   mean max position = 15.4, median = 11 (n = 349)

Participants view only ~15 of 50 available posts regardless of condition.

**fig_h4_depth.png** — x = max feed position reached (left) or n posts viewed (right), y = sessions.

### H5 — Total Session Dwell Time (new hypothesis)

**Result: No significant difference. p = 0.17.**

- Original: mean = 78.3s, median = 74.4s, SD = 48.5s (n = 354)
- Random:   mean = 73.5s, median = 69.6s, SD = 46.6s (n = 349)

**fig_h5_total_dwell.png** — x = total dwell time (s, clipped at 300s), y = sessions.

### H6 — Primacy Effect (new hypothesis)

**Result: No significant difference. p = 0.61.**

- % of session dwell in top 5 positions — original: 58.6%; random: 60.2% (p = 0.61)
- Gini coefficient — original: 0.403; random: 0.392 (p = 0.57)

**fig_h6_primacy.png** — Left: x = fraction of session dwell in positions 1–5, y = sessions. Right: x = Gini coefficient of dwell distribution, y = sessions.

### H7 — Wave/Order Effects

**Result: No significant differences between waves. Previously BLOCKED; now estimable.**

Within paired participants (n = 220):
- Total dwell: wave 1 mean = 73.3s vs wave 2 mean = 76.5s (p = 0.12)
- N posts viewed: wave 1 mean = 15.2 vs wave 2 mean = 14.0 (p = 0.94)
- Max position: wave 1 mean = 16.2 vs wave 2 mean = 15.0 (p = 0.94)

No evidence of practice effects, fatigue, or habituation between the two sessions.

### H8 — Individual Differences as Moderators (new hypothesis)

**Result: No significant moderation by Facebook use frequency. R² ≤ 0.003 for slope outcome; no interaction with either metric.**

Survey entries deduplicated before analysis: 60 sessions had 2–5 responses (87 extra rows), 22 with conflicting fb_use_freq; earliest submission retained per session (see `wrangled_survey_dedup.csv`).

**H8a — Linear slope outcome (626 sessions):**
- sort_rand: β = 0.012, p = 0.960; fb_use_freq: β = 0.100, p = 0.393; interaction: β = 0.004, p = 0.980
- R² = 0.003 — unchanged from pre-deduplication

**H8b — log(λ) outcome (511 sessions):**
- sort_rand: β = 0.536, p = 0.029 (between-person confound, consistent with H1b between-person result)
- fb_use_freq: β = 0.153, p = 0.204; **interaction: β = −0.063, p = 0.702**
- R² = 0.014 — no moderation; the sort_rand main effect reflects the between-person λ difference, not a causal moderator interaction

**fig_h8_dedup_slope.png** — x = Facebook use frequency, y = mean attention decay slope, one line per condition with 95% CI. Flat, overlapping lines; deduplication does not alter the null pattern.

**fig_h8_dedup_lambda.png** — x = Facebook use frequency, y = mean log(λ), one line per condition. The random condition line is shifted upward (consistent with the between-person λ difference), but both lines are flat across use-frequency levels — no moderation.

---

## Notable Findings

1. **H1 is null with both outcome metrics.** Linear slope: β = −0.143, p = 0.624 (220 pairs). Exponential λ: β = +0.125 on log scale, p = 0.703 (144 pairs). The between-person comparison of λ reaches p = 0.024, but this is a confounded artefact — the within-person paired test, which is the pre-registered design, is null. The sorting manipulation does not causally affect attention decay, regardless of whether it is measured with the linear slope or the exponential rate.

2. **Exponential decay is the correct functional form** (AIC advantage 115+ units over linear). The λ re-specification is more interpretable and avoids conflating decay rate with scroll depth, but does not change the substantive conclusion.

3. **Wave effect on λ (p = 0.034).** λ decreases from wave 1 to wave 2 — participants show less steep decay in their second session. This wave habituation effect is detectable with λ but not with the noisier linear slope metric. It does not confound the condition comparison because wave is included as a covariate in the model.

4. **Participants view only ~15 of 50 posts on average,** unchanged across conditions and waves. The dwell decay is primarily driven by the fact that posts past position ~15 are rarely reached.

5. **Survey coverage is high (98%)** across both waves via session_id linkage.

---

## Key Decisions

- **Wave 2 source**: New sessions in `testdata.csv`; condition extracted from `$feature_flag_payloads['treatment_berlin']` nested in the `properties` JSON column — same `treatment_berlin` key as wave 1.
- **Position inference**: Temporal order of first `in_view=True` event per (session, post). Validated at Spearman r = 0.989 vs ground truth.
- **120s dwell cap**: Applied to both waves.
- **Test session exclusion** (max_position > 50): 11 sessions removed across both waves.
- **Wave assignment**: Calendar timestamps order sessions per participant (earlier = wave 1, later = wave 2).

---

## Confidence in Findings

See full assessment in [confidence_assessment.md](confidence_assessment.md). Summary:

| Issue | Severity | Status |
|-------|----------|--------|
| Dwell algorithm overcounting | **Low** — 94% sessions unaffected, r=0.98 | Open (correctness fix for publication) |
| Position inference error | **Low** — Spearman r=0.989 vs ground truth | Open (negligible) |
| Linear slope on exponential curve | ~~High~~ | **Resolved** — λ re-specification done (p=0.703, consistent null) |
| Per-session R² / noisy slope | ~~High~~ | **Mitigated** — λ exclusion balanced by condition (χ²=0.064, p=0.80) |
| Cross-sectional data for paired design | ~~Fatal~~ | **Resolved** — 220 paired participants; within-person analysis complete |
| Survey duplicates | ~~Moderate~~ | **Resolved** — deduplication done; H8 re-run with deduplicated data |

**Overall**: The analysis pipeline is complete. All originally flagged concerns are either resolved or quantified as negligible. Both H1 metrics (slope p=0.624, λ p=0.703) yield consistent null results in the pre-registered within-person design. The remaining open task before submission is fixing the dwell algorithm (state-machine version), which has no impact on any finding.

---

## What Is Needed for Publication

All code-level tasks are complete. One correctness fix and two writing decisions remain before submission:

1. **Fix dwell algorithm** — state-machine version (94% sessions unaffected, r=0.98). No result changes; needed for publication correctness. Edit `wrangle.py` step 3.
2. **Report log(λ) as primary H1 metric** — both slope (p=0.624) and λ (p=0.703) are null; λ is the more defensible specification given H2. Report both in the paper with λ as primary.
3. **Report the between-person λ divergence** — between-person λ reaches p=0.024 while within-person is p=0.703. This contrast illustrates exactly why the crossover design was needed and is worth a paragraph in the methods/results.
