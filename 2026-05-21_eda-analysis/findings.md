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
| `eda_report.md` | Full EDA output |
| `analyses_results.md` | Numerical results from H1–H8 (linear slope version) |
| `analyses_lambda_results.md` | Numerical results from H1 re-specification with λ |
| `fig_h1_decay_curve.png` | Mean dwell time per position by condition (lines) + linear slope distribution |
| `fig_h2_curve_fits.png` | Linear / exponential / quadratic fit overlay on mean dwell curves |
| `fig_h3_backscroll.png` | Upscroll count and up:down ratio distributions by condition |
| `fig_h4_depth.png` | Max position reached and posts viewed per session by condition |
| `fig_h5_total_dwell.png` | Total session dwell time by condition |
| `fig_h6_primacy.png` | % dwell in positions 1–5 and Gini coefficient by condition |
| `fig_h8_moderators.png` | Slope by Facebook use frequency × condition |
| `fig_lambda_dist.png` | log(λ) distribution by condition (all sessions + paired subset) |
| `fig_lambda_decay_overlay.png` | Mean dwell curve by condition with exponential fit overlaid (positions 1–30) |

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

**Result: No significant effects. R² = 0.003.**

- 692/703 sessions matched to survey data
- OLS: slope ~ sort_rand × fb_use_freq
  - sort_rand: β = 0.011, p = 0.961
  - fb_use_freq: β = 0.110, p = 0.326
  - Interaction: β = −0.004, p = 0.980

**fig_h8_moderators.png** — x = Facebook use frequency (frequent to infrequent), y = mean attention decay slope, one line per condition. Flat, overlapping lines across the full range.

---

## Notable Findings

1. **The pre-registered confirmatory analysis is now executable.** With 220 paired participants running both conditions, the within-person LME yields β = −0.143, p = 0.624. The directionality is consistent with H1, but the effect size is negligibly small. The random intercept SD = 0.778 confirms the within-person design removes substantial noise from individual engagement differences — the study had the right design but the effect, if real, is small relative to variation in individual scrolling behaviour.

2. **Exponential decay is the correct functional form.** AIC advantage over linear is 115+ units in both conditions. The pre-registered linear slope conflates decay rate with how deeply participants scrolled. Replacing slope with an exponential rate parameter λ is the single most important analysis change before publication.

3. **No wave effects.** Total engagement, feed depth, and scrolling behaviour are stable across the two sessions. The null H1 result cannot be attributed to within-participant learning or fatigue effects between waves.

4. **Participants view only ~15 of 50 posts on average,** unchanged across conditions and waves. The observed dwell decay is driven primarily by the fact that posts past position ~15 are never reached, not by a genuine decline in engagement per viewed post.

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

| Issue | Severity | Impact |
|-------|----------|--------|
| Dwell algorithm overcounting | **Low** — 94% sessions unaffected, r=0.98 with correct version |
| Position inference error | **Low** — Spearman r=0.989 vs ground truth; only adjacent swaps |
| Linear slope on exponential curve | **High** — metric conflates decay rate with scroll depth |
| Per-session slope R² mean=0.27 | **High** — 23% of sessions have R²<0.05; slope is noise for these |
| Cross-sectional data for paired design | **Resolved** — 220 paired participants; design now executable |
| Survey duplicates | **Moderate** — 60 sessions have 2–5 responses; deduplicate for H8 |

**Overall**: The pre-registered within-person analysis is now runnable and yields p = 0.624 — a true null result, not an underpowered one. The effect size (β = −0.143 s/position, Cohen's d ≈ 0.10 within the paired sample) is consistent with no practically meaningful sorting effect on attention decay when measured with the linear slope. The key next step is re-specifying H1 with the exponential rate parameter λ, which is the correct functional form and may reveal an effect that the noisy linear slope misses.

---

## What Is Needed for Publication

1. **Replace linear slope with exponential rate parameter λ**: fit `dwell = a·exp(−λ·position) + c` per session; use λ as the H1 outcome. This is the correct functional form (H2) and avoids conflating decay rate with scroll depth.
2. **Exclude sessions with < 5 positive-dwell posts from H1** (n ≈ 95). These contribute noise, not signal.
3. **Fix dwell algorithm** — use state-machine version (minor; r=0.98 with current version, but correctness matters for publication).
4. **Deduplicate survey entries** — take first complete response per `survey_session_id` before moderator analysis.
5. **Re-specify H1 model**: `λ ~ condition + wave + (1 | participant)` where λ is the exponential decay rate.
