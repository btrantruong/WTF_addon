# Average Dwell Time per Feed Position — Facebook Feed Effects
_Date: 2026-07-17 (updated 2026-07-22: notebook version + raw-data section)_

## Task

Plot the average dwell time at each feed position, pooled over all participants,
in two versions:
- **(A/B) two panels** — panel A = Facebook (original) sorting, panel B = random sorting.
- **one panel** — per-position means as dots, coloured by sorting condition.

Added 2026-07-22: a notebook (`plot_dwell_by_position.ipynb`) that reproduces the
script step by step, plus a **raw-data section** that plots every (session, post)
record instead of pooling to a per-position mean ± CI.

## Data and method

- **Input:** [`wrangled_dwell.csv`](../2026-05-21_eda-analysis/wrangled_dwell.csv)
  (9,985 (session, post) records; `dwell_s` is 120 s-capped and the first/last
  position per session is already excluded, so the plot matches the modelled data).
- **Aggregation:** for each (condition, position) take the **mean of `dwell_s`
  across every record at that position, pooled over all participants**. Uncertainty
  is the 95% CI = 1.96 × SEM of the per-record dwell at that position.
- **Records used:** 5,126 original + 4,859 random, spanning positions 2–49
  (position 1 and the per-session last position are excluded by design).

## Files

| File | Description |
|------|-------------|
| `plot_dwell_by_position.py` | Script that aggregates and renders both figures. |
| `plot_dwell_by_position.ipynb` | Executed notebook: same pipeline one cell per section, plus the raw-data section. |
| `dwell_by_position.csv` | The plotted table: `sort_by, position, mean, sem, n, ci95`. |
| `fig_dwell_position_2panel.png` | Version 1 — two panels (A original, B random), **pooled** weighting. |
| `fig_dwell_position_1panel.png` | Version 2 — single panel, dots coloured by condition, **pooled** weighting. |
| `fig_dwell_position_2panel_partweighted.png` | Variant of version 1 — **each participant weighted equally**. |
| `fig_dwell_position_1panel_partweighted.png` | Variant of version 2 — **each participant weighted equally**. |
| `dwell_by_position_participant_weighted.csv` | Participant-weighted plotted table. |
| `fig_dwell_position_raw_2panel.png` | Raw records, two panels, per-position median overlay. |
| `fig_dwell_position_raw_1panel.png` | Raw records, both conditions overlaid, offset left/right of each tick. |
| `fig_dwell_position_raw_log.png` | Raw records, log y-axis. |
| `fig_dwell_position_raw_sessions.png` | One faint line per session + pooled mean. |

## Figures

**`fig_dwell_position_2panel.png`** — x = feed position (2–49, integer), y = mean
dwell time in seconds. Panel (A) Facebook/original sort (blue); panel (B) random
sort (orange). Each dot is the mean dwell over all (session, post) records at that
position; the shaded band is the 95% CI (1.96 × SEM). Shared y-axis. Both panels
show a steep drop over positions ~2–12 to a low plateau (~1–2 s); CI bands widen
past position ~35 where few sessions scroll that deep.

**`fig_dwell_position_1panel.png`** — same quantities on one panel, each position's
mean drawn as a dot coloured by condition (blue = original, orange = random) with a
faint connecting line. The two conditions overlap almost completely across the whole
feed.

## Notable findings

1. **Both conditions show the same rapid early decay then flat plateau.** Mean dwell
   falls from ~12–13 s at the top positions to ~1–2 s by position ~20, and stays
   there. This is the exponential-decay shape established in H2 (ΔAIC ≈ 115 over
   linear).
2. **Original and random are visually indistinguishable** at every position — the
   single-panel overlay shows the blue and orange dot clouds tracing the same curve.
   This is the descriptive counterpart of the null H1 result (paired within-person
   slope p = 0.624; λ p = 0.703): sorting does not change how attention decays over
   position.
3. **Tail noise beyond position ~35** (wide CIs, occasional spikes such as the
   original-sort blip at position 34) reflects the small number of sessions that
   scroll that deep — participants view only ~11–15 of the 50 posts on average, so
   deep positions are supported by few records.

## Variant — each participant weighted equally

The two figures above **pool records**, which already gives every *session* equal
weight at a position (position is a unique rank within a session, so there is
exactly one record per session per position). It over-weights a participant only
when that participant contributed **more than one session to the same condition**.

The variant removes that: it averages within participant first
(`participant × position` mean), then averages across participants at each
position — so each person counts once per condition per position.

- **127 participants** have >1 session in the same condition (the crossover is not
  perfectly one-session-per-condition in this dataset), so the reweighting is not
  a no-op.
- Effect is nonetheless small: **mean |pooled − participant-weighted| = 0.20 s**
  across positions, **max 1.77 s** (at a sparse deep position). The decay shape and
  the original-vs-random overlap are unchanged.

**`fig_dwell_position_2panel_partweighted.png`** / **`fig_dwell_position_1panel_partweighted.png`**
— identical axes and quantities to the pooled figures, but each dot is the mean of
per-participant means at that position. Conclusion is the same: same steep-then-flat
decay, and original and random remain indistinguishable at every position.

## Raw-data section (added 2026-07-22)

Sections 1–3 collapse each position to one number, which hides the spread the CI is
computed from. Section 4 of the notebook draws every (session, post) record.

Choices made:
- Horizontal jitter (±0.25 position) so records at the same integer position separate;
  no vertical jitter, so y is the true `dwell_s`.
- Small markers at alpha 0.12; density is read from overplotting.
- **Median**, not mean, overlaid on the raw cloud. `dwell_s` is heavily right-skewed
  (original: median 3.29 s vs mean 5.32 s; random: 2.90 vs 5.17), so a mean line sits
  above the visible bulk of points and reads as misplaced against the scatter.
- Log-scale version kept separate from the linear one rather than replacing it; the
  log panels drop the 708 records (7.1%) with `dwell_s` = 0.

**`fig_dwell_position_raw_2panel.png`** — x = feed position (2–49, jittered), y =
dwell time in seconds for a single (session, post) record; panel (A) original
(n = 5,126), (B) random (n = 4,859); black line = per-position median.

**`fig_dwell_position_raw_1panel.png`** — same records, both conditions on one panel,
original offset to the left of each integer tick and random to the right; coloured
lines = per-condition medians.

**`fig_dwell_position_raw_log.png`** — as 2panel with log y-axis.

**`fig_dwell_position_raw_sessions.png`** — one faint line per session (345 original,
340 random) tracing that session's dwell across positions, with the pooled mean of
section 2 in black.

Notable from the raw view:

1. **The spread dwarfs the between-condition difference.** At the top positions the
   records span roughly 0–40 s (max 99 s original, 120 s random = the cap) while the
   condition means differ by well under 1 s at every position. The near-perfect
   original/random overlap in the aggregate figures is not a smoothing artefact —
   the underlying clouds are the same.
2. **The plateau is a floor, not a plateau of typical behaviour.** On the log axis the
   post-position-20 records fan from ~10⁻² s to ~10 s; the median sits at ~0.5 s
   because most deep posts are scrolled past in a fraction of a second, with a thin
   tail of genuinely-read posts. The linear-axis "flat ~1–2 s" line is that mixture.
3. **Individual sessions are jagged, not smooth decays.** The per-session traces show
   spikes at arbitrary depths; the smooth exponential appears only after averaging.
   The apparent uptick at positions 45–49 in the medians comes from a handful of
   sessions that scroll that deep, consistent with the wide CIs already noted there.

## Reproduce

```
cd 2026-07-17_dwell-position-plots
python plot_dwell_by_position.py   # uses ../.venv; sections 1-3 only

# notebook (sections 1-4), run with the .venv kernel:
../.venv/bin/jupyter nbconvert --to notebook --execute --inplace \
    plot_dwell_by_position.ipynb
```

The notebook reproduces the four original figures and both CSVs byte-for-byte
(`tabulate` added to the venv for `to_markdown`).
