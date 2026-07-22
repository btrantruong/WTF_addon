"""
Average dwell time per feed position, over all participants, by sorting condition.

Input:  2026-05-21_eda-analysis/wrangled_dwell.csv
        (one row per (session, post): dwell_s [120s-capped, first/last position
         already excluded], position, sort_by, prolific_pid, wave)

Outputs (this folder):
  fig_dwell_position_2panel.png  — (A) Facebook/original sort, (B) random sort
  fig_dwell_position_1panel.png  — one panel, per-position mean dots coloured by sort
  dwell_by_position.csv          — the plotted table (position × condition means)

Design choices
--------------
- Metric: mean of `dwell_s` across ALL (session, post) records at a given
  position, pooled over every participant. `dwell_s` is the canonical analysis
  value (120 s cap, first/last position removed) so the plot matches the models.
- Uncertainty: 95% CI = 1.96 × SEM of the per-record dwell at each position
  (SEM across records, i.e. over participants/posts sharing that position).
- x-axis capped at position 50 (the feed length); positions are integers.
- Colours held consistent with the existing H1 figures: original = steelblue,
  random = coral.
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
DWELL = os.path.join(HERE, "..", "2026-05-21_eda-analysis", "wrangled_dwell.csv")

MAXPOS = 50
COLORS = {"original": "#3a7bd5", "random": "#e8743b"}
LABEL = {"original": "Facebook (original) sort", "random": "Random sort"}

# ---------------------------------------------------------------------------
# Aggregate: mean dwell per (condition, position) over all participants
# ---------------------------------------------------------------------------
dwell = pd.read_csv(DWELL)
d = dwell[dwell["position"].notna() & dwell["dwell_s"].notna()].copy()
d = d[(d["position"] >= 1) & (d["position"] <= MAXPOS)]

agg = (
    d.groupby(["sort_by", "position"])["dwell_s"]
    .agg(mean="mean", sem="sem", n="count")
    .reset_index()
)
agg["ci95"] = 1.96 * agg["sem"]
agg.to_csv(os.path.join(HERE, "dwell_by_position.csv"), index=False)
print("records used:", len(d), "| positions:", d["position"].nunique())
print(agg.groupby("sort_by")["n"].sum().to_dict())

# ---------------------------------------------------------------------------
# Version 1 — two panels: (A) original, (B) random
# ---------------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(13, 5), sharey=True)
for ax, cond, tag in zip(axes, ["original", "random"], ["A", "B"]):
    g = agg[agg["sort_by"] == cond].sort_values("position")
    c = COLORS[cond]
    ax.fill_between(g["position"], g["mean"] - g["ci95"], g["mean"] + g["ci95"],
                    color=c, alpha=0.18, linewidth=0)
    ax.plot(g["position"], g["mean"], color=c, linewidth=1.5, zorder=2)
    ax.scatter(g["position"], g["mean"], s=22, color=c, zorder=3,
               edgecolor="white", linewidth=0.5)
    ax.set_title(f"({tag}) {LABEL[cond]}", fontsize=12)
    ax.set_xlabel("Feed position")
    ax.set_xlim(0.5, MAXPOS + 0.5)
    ax.grid(True, alpha=0.25, linewidth=0.5)
axes[0].set_ylabel("Mean dwell time (s)")
fig.suptitle("Average dwell time per feed position, pooled over all participants "
             "(mean ± 95% CI)", fontsize=13, y=1.02)
plt.tight_layout()
fig.savefig(os.path.join(HERE, "fig_dwell_position_2panel.png"), dpi=150,
            bbox_inches="tight")
plt.close()

# ---------------------------------------------------------------------------
# Version 2 — one panel: per-position mean dots coloured by condition
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 5.5))
for cond in ["original", "random"]:
    g = agg[agg["sort_by"] == cond].sort_values("position")
    c = COLORS[cond]
    ax.plot(g["position"], g["mean"], color=c, linewidth=1.0, alpha=0.5, zorder=1)
    ax.scatter(g["position"], g["mean"], s=34, color=c, label=LABEL[cond],
               zorder=3, edgecolor="white", linewidth=0.5, alpha=0.9)
ax.set_xlabel("Feed position")
ax.set_ylabel("Mean dwell time (s)")
ax.set_xlim(0.5, MAXPOS + 0.5)
ax.set_title("Average dwell time per feed position, coloured by sorting condition\n"
             "(each dot = mean over all participants at that position)", fontsize=12)
ax.grid(True, alpha=0.25, linewidth=0.5)
ax.legend(frameon=False, fontsize=11)
plt.tight_layout()
fig.savefig(os.path.join(HERE, "fig_dwell_position_1panel.png"), dpi=150,
            bbox_inches="tight")
plt.close()

print("Saved: fig_dwell_position_2panel.png, fig_dwell_position_1panel.png, "
      "dwell_by_position.csv")

# ===========================================================================
# VARIANT — each PARTICIPANT weighted equally
# ---------------------------------------------------------------------------
# The pooled aggregation above already gives every *session* equal weight at a
# position (position is a unique rank within a session → one record per session
# per position). It over-weights a participant only if that participant
# contributed >1 session to the SAME condition. This variant removes that by
# averaging within participant first, then across participants.
# ===========================================================================
dp = d.dropna(subset=["prolific_pid"]).copy()
# step 1: participant × position mean (collapses any repeated sessions per person)
per_part = (
    dp.groupby(["sort_by", "prolific_pid", "position"])["dwell_s"]
    .mean().reset_index()
)
# step 2: average across participants at each position
aggP = (
    per_part.groupby(["sort_by", "position"])["dwell_s"]
    .agg(mean="mean", sem="sem", n="count")
    .reset_index()
)
aggP["ci95"] = 1.96 * aggP["sem"]
aggP.to_csv(os.path.join(HERE, "dwell_by_position_participant_weighted.csv"),
            index=False)

# how different is it from the pooled version?
cmp = agg.merge(aggP, on=["sort_by", "position"], suffixes=("_pooled", "_partwt"))
cmp["abs_diff"] = (cmp["mean_pooled"] - cmp["mean_partwt"]).abs()
n_multi = (dp.groupby(["sort_by", "prolific_pid"])["session_id"].nunique() > 1).sum()
print(f"\n[participant-weighted variant] participants with >1 session in a "
      f"condition: {n_multi}")
print(f"max |pooled − participant-weighted| across positions: "
      f"{cmp['abs_diff'].max():.4f} s; mean: {cmp['abs_diff'].mean():.4f} s")

# --- Variant version 1: two panels ---
fig, axes = plt.subplots(1, 2, figsize=(13, 5), sharey=True)
for ax, cond, tag in zip(axes, ["original", "random"], ["A", "B"]):
    g = aggP[aggP["sort_by"] == cond].sort_values("position")
    c = COLORS[cond]
    ax.fill_between(g["position"], g["mean"] - g["ci95"], g["mean"] + g["ci95"],
                    color=c, alpha=0.18, linewidth=0)
    ax.plot(g["position"], g["mean"], color=c, linewidth=1.5, zorder=2)
    ax.scatter(g["position"], g["mean"], s=22, color=c, zorder=3,
               edgecolor="white", linewidth=0.5)
    ax.set_title(f"({tag}) {LABEL[cond]}", fontsize=12)
    ax.set_xlabel("Feed position")
    ax.set_xlim(0.5, MAXPOS + 0.5)
    ax.grid(True, alpha=0.25, linewidth=0.5)
axes[0].set_ylabel("Mean dwell time (s)")
fig.suptitle("Average dwell time per feed position — each participant weighted "
             "equally (mean ± 95% CI)", fontsize=13, y=1.02)
plt.tight_layout()
fig.savefig(os.path.join(HERE, "fig_dwell_position_2panel_partweighted.png"),
            dpi=150, bbox_inches="tight")
plt.close()

# --- Variant version 2: one panel ---
fig, ax = plt.subplots(figsize=(9, 5.5))
for cond in ["original", "random"]:
    g = aggP[aggP["sort_by"] == cond].sort_values("position")
    c = COLORS[cond]
    ax.plot(g["position"], g["mean"], color=c, linewidth=1.0, alpha=0.5, zorder=1)
    ax.scatter(g["position"], g["mean"], s=34, color=c, label=LABEL[cond],
               zorder=3, edgecolor="white", linewidth=0.5, alpha=0.9)
ax.set_xlabel("Feed position")
ax.set_ylabel("Mean dwell time (s)")
ax.set_xlim(0.5, MAXPOS + 0.5)
ax.set_title("Average dwell time per feed position, coloured by sorting condition\n"
             "(each participant weighted equally)", fontsize=12)
ax.grid(True, alpha=0.25, linewidth=0.5)
ax.legend(frameon=False, fontsize=11)
plt.tight_layout()
fig.savefig(os.path.join(HERE, "fig_dwell_position_1panel_partweighted.png"),
            dpi=150, bbox_inches="tight")
plt.close()

print("Saved: fig_dwell_position_2panel_partweighted.png, "
      "fig_dwell_position_1panel_partweighted.png, "
      "dwell_by_position_participant_weighted.csv")
