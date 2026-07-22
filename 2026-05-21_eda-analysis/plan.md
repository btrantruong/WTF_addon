# Analysis Plan — Facebook Feed Effects
_Approved: 2026-05-21_

## Study Overview

Two-wave within-participant crossover experiment (N≈555 recruited, N≈416 sessions in data).
Participants installed a browser add-on that captured their first 50 Facebook feed posts, then
re-displayed those same posts under two conditions (original Facebook sort vs. random sort)
across two sessions ~3 days apart.

Pre-registration: https://aspredicted.org/mpf3-mg22.pdf (AsPredicted #185233, 2024-08-02)
Published abstract: IC²S² 2025 (Lorenz-Spreen et al.)

---

## What Is Already Done

- `check_data.R`: exploratory per-session prototype — loops through sessions, computes dwell
  time per position as pairwise timestamp differences, plots position × time curves.
- IC²S² Figure 2: descriptive average dwell time per position for original vs. random
  (preliminary, no formal statistical test, partial sample).

---

## Prerequisite: Data Wrangling (`wrangle.py`)

Shared pipeline all analyses depend on:

1. **Parse condition** from `$feature_flag_payloads` in `df_visibility.csv`
   → `sort_by` ∈ {`'original'`, `'random'`}
2. **Extract prolific PID** from `person_properties` JSON (embedded — not reliably in direct column)
   → `prolific_pid` for within-participant linking across waves
3. **Compute dwell time per (session, post)**:
   - Filter `in_view == True` (enter) and `in_view == False` (exit) events
   - Dwell = time_exit − time_enter per (session, post_id)
   - Aggregate per post (sum if multiple enter/exit cycles)
4. **Map post_id → feed position**: join with `df_ordering.csv` → look up post_id index in
   `sortedIds` list per session
5. **Merge survey** (`responses-*.csv`) on `prolific_pid` for moderator analyses

---

## EDA & Sanity Checks (`eda.py`)

- Missing data audit: null rates per column in each file
- Session counts per file and overlap (how many sessions appear in visibility, ordering, survey)
- Event type distribution in `df.csv`
- Condition balance: sessions per sort_by
- Dwell time distributions: range, outliers, zero-dwell sessions
- Sanity: every `post_id` in visibility appears in `sortedIds` for that session
- Sanity: every session in visibility has a corresponding row in ordering
- Wave assignment: identify wave 1 vs wave 2 per participant via timestamp order
- Participant coverage: how many have both waves, one wave only

---

## Analysis 1 — H1 (confirmatory, pre-registered)
**Attention decay slope differs between conditions**

- Compute OLS slope of `dwell_time ~ position` within each session
- Outcome: slope (seconds/position)
- Model: `slope ~ sort_by + (1 | prolific_pid)` (LME, random intercept per participant)
- Estimand: average marginal contrast (original units: sec/position)
- Descriptive: mean dwell time per position by condition with 95% CI ribbons

---

## Analysis 2 — H2 (pre-registered exploratory)
**Decay curve shape: linear vs. exponential vs. quadratic**

- Fit mean dwell-time curves per condition: linear, exponential (log-linear), quadratic
- Compare AIC/BIC within condition
- Test condition × curvature: `dwell ~ position × sort_by + position² × sort_by + (1|pid)`

---

## Analysis 3 — H3 (new hypothesis)
**Original sort → more backscrolling (re-reading)**

- Count `scroll_direction` upward events per session
- Model: `n_upscrolls ~ sort_by + (1 | prolific_pid)`
- Secondary: up:down scroll ratio by condition

---

## Analysis 4 — H4 (new hypothesis)
**Original sort → deeper feed exploration**

- Compute max feed position visited per session
- Model: `max_position ~ sort_by + (1 | prolific_pid)`
- Secondary: proportion of 50 posts with any dwell time > 0

---

## Analysis 5 — H5 (new hypothesis)
**Original sort → longer total session dwell time**

- Sum dwell time over all posts per session
- Model: `total_dwell ~ sort_by + (1 | prolific_pid)`
- Distinguishes steeper decay (H1) from greater aggregate attention (H5)

---

## Analysis 6 — H6 (new hypothesis)
**Primacy effect: original sort concentrates attention at top positions**

- Compute % of total session dwell time in positions 1–5 vs. 6–50
- Gini coefficient of dwell time across positions per session
- Compare by condition

---

## Analysis 7 — H7 (new hypothesis, blocked on PID extraction)
**Wave/order effects on attention decay**

- Assign wave (1=first session, 2=second session) per participant via timestamp
- Model: `slope ~ sort_by + wave + sort_by:wave + (1 | prolific_pid)`

---

## Analysis 8 — H8 (new hypothesis, blocked on survey merge)
**Individual differences moderate sorting effect**

- Merge with `responses-*.csv` on `prolific_pid`
- Moderators: Facebook use frequency, political ideology, education
- Model: `slope ~ sort_by × fb_use_freq + (1 | prolific_pid)`

---

## Known Data Quality Issues

- `prolific_prolific_pid` is a direct column for only 16/416 sessions in `df_visibility.csv`;
  remainder is embedded in `person_properties` JSON — must parse.
- Only 10 `distinct_id`s appear under both conditions; participant linking requires PID extraction.
- `data_flat.csv` (225 rows, all `sortMethod='original'`) appears to be a pilot/subset only.
- `df_engagement.csv` has 53 rows — engagement analyses are descriptive only (severely underpowered).
- First and last post per session may need exclusion per pre-registration (technical artefacts).
