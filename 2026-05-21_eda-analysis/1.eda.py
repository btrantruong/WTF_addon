"""
EDA, missing data audit, and cross-file sanity checks.
Reads wrangled_dwell.csv and wrangled_sessions.csv (outputs of wrangle.py),
plus the raw data files for cross-validation.

Outputs:
  eda_report.md            — written summary of all findings
  fig_event_dist.png       — event type distribution in df.csv
  fig_dwell_dist.png       — dwell time distribution (overall + by condition)
  fig_session_coverage.png — session overlap across files (Venn-like bar chart)
  fig_zero_dwell.png       — zero-dwell rate by session
  fig_position_coverage.png— n posts with position data per session by condition
"""

import ast
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.dirname(OUT_DIR), "data")

findings = []

def log(msg):
    print(msg)
    findings.append(msg)

# ---------------------------------------------------------------------------
# Load wrangled data
# ---------------------------------------------------------------------------
dwell  = pd.read_csv(os.path.join(OUT_DIR, "wrangled_dwell.csv"))
sess   = pd.read_csv(os.path.join(OUT_DIR, "wrangled_sessions.csv"))
survey = pd.read_csv(os.path.join(OUT_DIR, "wrangled_survey.csv"))

log("=" * 70)
log("EDA REPORT — Facebook Feed Effects")
log("=" * 70)

# ---------------------------------------------------------------------------
# 1. Raw file shapes and missing data
# ---------------------------------------------------------------------------
log("\n## 1. Raw File Shapes and Missing Data\n")

raw_vis = pd.read_csv(
    os.path.join(DATA_DIR, "df_visibility.csv"),
    sep="\t", on_bad_lines="skip", low_memory=False,
)
raw_ord = pd.read_csv(
    os.path.join(DATA_DIR, "df_ordering.csv"),
    sep="\t", on_bad_lines="skip", low_memory=False,
)
raw_eng = pd.read_csv(
    os.path.join(DATA_DIR, "df_engagement.csv"),
    sep="\t", on_bad_lines="skip", low_memory=False,
)
raw_df  = pd.read_csv(
    os.path.join(DATA_DIR, "df.csv"),
    sep="\t", on_bad_lines="skip", low_memory=False,
)

log(f"df_visibility.csv:  {raw_vis.shape[0]:>6} rows × {raw_vis.shape[1]} cols")
log(f"df_ordering.csv:    {raw_ord.shape[0]:>6} rows × {raw_ord.shape[1]} cols")
log(f"df_engagement.csv:  {raw_eng.shape[0]:>6} rows × {raw_eng.shape[1]} cols")
log(f"df.csv (master):    {raw_df.shape[0]:>6} rows × {raw_df.shape[1]} cols")
log(f"survey (responses): {survey.shape[0]:>6} rows × {survey.shape[1]} cols")
log(f"wrangled_dwell:     {dwell.shape[0]:>6} rows × {dwell.shape[1]} cols")
log(f"wrangled_sessions:  {sess.shape[0]:>6} rows × {sess.shape[1]} cols")

# Missing data for key columns in visibility
log("\n### Missing data (key columns in df_visibility.csv)")
key_cols = ["session_id", "post_id", "in_view", "time", "sort_by",
            "$feature_flag_payloads", "prolific_prolific_pid"]
for col in key_cols:
    if col in raw_vis.columns:
        n_null = raw_vis[col].isna().sum()
        pct = 100 * n_null / len(raw_vis)
        log(f"  {col:<35} null: {n_null:>6} ({pct:.1f}%)")

# ---------------------------------------------------------------------------
# 2. Event type distribution
# ---------------------------------------------------------------------------
log("\n## 2. Event Type Distribution (df.csv)\n")

event_counts = raw_df["event"].value_counts()
for evt, cnt in event_counts.items():
    log(f"  {evt:<45} {cnt:>6}")

fig, ax = plt.subplots(figsize=(9, 5))
event_counts.plot.barh(ax=ax)
ax.set_xlabel("Count")
ax.set_title("Event type distribution — df.csv")
ax.invert_yaxis()
plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "fig_event_dist.png"), dpi=150)
plt.close()

# ---------------------------------------------------------------------------
# 3. Session coverage across files
# ---------------------------------------------------------------------------
log("\n## 3. Session Coverage Across Files\n")

vis_sessions = set(raw_vis["session_id"].dropna().unique())
ord_sessions = set(raw_ord["session_id"].dropna().unique())
dwell_sessions = set(dwell["session_id"].dropna().unique())
survey_sessions = set(survey["survey_session_id"].dropna().unique()) if "survey_session_id" in survey.columns else set()

log(f"  Sessions in df_visibility:    {len(vis_sessions)}")
log(f"  Sessions in df_ordering:      {len(ord_sessions)}")
log(f"  Sessions in wrangled_dwell:   {len(dwell_sessions)}")
log(f"  Sessions in survey:           {len(survey_sessions)}")
log(f"  vis ∩ ordering:               {len(vis_sessions & ord_sessions)}")
log(f"  vis only (not in ordering):   {len(vis_sessions - ord_sessions)}")
log(f"  ordering only (not in vis):   {len(ord_sessions - vis_sessions)}")
log(f"  vis ∩ survey:                 {len(vis_sessions & survey_sessions)}")

# Condition balance
cond_bal = sess["sort_by"].value_counts(dropna=False)
log(f"\n  Condition balance (session level):")
for k, v in cond_bal.items():
    log(f"    {k}: {v}")

# Participants
n_pids = sess["prolific_pid"].nunique()
log(f"\n  Unique prolific PIDs in sessions: {n_pids}")
pid_wave_counts = sess.groupby("prolific_pid")["session_id"].count()
log(f"  Participants with 1 session:  {(pid_wave_counts == 1).sum()}")
log(f"  Participants with 2 sessions: {(pid_wave_counts == 2).sum()}")
log(f"  Participants with 3+ sessions: {(pid_wave_counts >= 3).sum()}")

fig, ax = plt.subplots(figsize=(7, 4))
labels = ["vis", "ordering", "survey"]
counts_total = [len(vis_sessions), len(ord_sessions), len(survey_sessions)]
counts_in_vis = [len(vis_sessions), len(vis_sessions & ord_sessions), len(vis_sessions & survey_sessions)]
x = np.arange(len(labels))
w = 0.35
ax.bar(x - w/2, counts_total, w, label="Total sessions", color="steelblue")
ax.bar(x + w/2, counts_in_vis, w, label="Also in df_visibility", color="coral")
ax.set_xticks(x)
ax.set_xticklabels(labels)
ax.set_ylabel("Number of sessions")
ax.set_title("Session coverage across files")
ax.legend()
plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "fig_session_coverage.png"), dpi=150)
plt.close()

# ---------------------------------------------------------------------------
# 4. Dwell time distributions
# ---------------------------------------------------------------------------
log("\n## 4. Dwell Time Distribution\n")

log(f"  Total (session, post) pairs: {len(dwell)}")
log(f"  Positive dwell (>0s): {(dwell['dwell_s']>0).sum()} ({100*(dwell['dwell_s']>0).mean():.1f}%)")
log(f"  Zero dwell: {(dwell['dwell_s']==0).sum()} ({100*(dwell['dwell_s']==0).mean():.1f}%)")

for q in [0.25, 0.5, 0.75, 0.9, 0.95, 0.99]:
    log(f"  p{int(q*100):>2}: {dwell['dwell_s'].quantile(q):.2f}s")

log(f"\n  Max single-post dwell: {dwell['dwell_s'].max():.1f}s  "
    f"(session: {dwell.loc[dwell['dwell_s'].idxmax(), 'session_id']})")

# Per condition
for cond in ["original", "random"]:
    sub = dwell[dwell["sort_by"] == cond]["dwell_s"]
    log(f"\n  Condition={cond}: n={len(sub)}, median={sub.median():.2f}s, "
        f"mean={sub.mean():.2f}s, p95={sub.quantile(0.95):.2f}s")

# Zero dwell per session
zero_rate = dwell.groupby("session_id").apply(
    lambda g: (g["dwell_s"] == 0).mean(), include_groups=False
)
log(f"\n  Sessions with >50% zero-dwell posts: "
    f"{(zero_rate > 0.5).sum()} / {len(zero_rate)}")

fig, axes = plt.subplots(1, 2, figsize=(12, 4))
# Left: log-scale histogram of positive dwell times
pos = dwell[dwell["dwell_s"] > 0]["dwell_s"]
axes[0].hist(pos.clip(upper=60), bins=60, edgecolor="none", color="steelblue", alpha=0.8)
axes[0].set_xlabel("Dwell time (s), clipped at 60s")
axes[0].set_ylabel("Count")
axes[0].set_title("Dwell time distribution (positive only)")

# Right: by condition
for cond, col in [("original", "steelblue"), ("random", "coral")]:
    sub = dwell[dwell["sort_by"] == cond]["dwell_s"]
    sub_pos = sub[sub > 0].clip(upper=60)
    axes[1].hist(sub_pos, bins=40, alpha=0.5, label=cond, color=col, edgecolor="none")
axes[1].set_xlabel("Dwell time (s), clipped at 60s")
axes[1].set_ylabel("Count")
axes[1].set_title("Dwell time by condition")
axes[1].legend()

plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "fig_dwell_dist.png"), dpi=150)
plt.close()

# ---------------------------------------------------------------------------
# 5. Position coverage and sanity checks
# ---------------------------------------------------------------------------
log("\n## 5. Position Coverage and Sanity Checks\n")

pos_coverage = dwell.groupby("session_id").agg(
    n_posts=("post_id", "nunique"),
    n_with_position=("position", lambda x: x.notna().sum()),
    max_pos=("position", "max"),
    sort_by=("sort_by", "first"),
).reset_index()

log(f"  Mean posts per session (after first/last exclusion): "
    f"{pos_coverage['n_posts'].mean():.1f}")
log(f"  Mean posts with inferred position: "
    f"{pos_coverage['n_with_position'].mean():.1f} "
    f"({100*pos_coverage['n_with_position'].mean()/pos_coverage['n_posts'].mean():.1f}%)")
log(f"  Sessions with max_position > 50: "
    f"{(pos_coverage['max_pos'] > 50).sum()} (expected 0 if feed = 50 posts)")
log(f"  Sessions with max_position <= 50: "
    f"{(pos_coverage['max_pos'] <= 50).sum()}")

# Sanity: every session in dwell should have a sort_by
log(f"\n  Sessions missing sort_by: "
    f"{dwell['sort_by'].isna().groupby(dwell['session_id']).any().sum()}")

# Sanity: post_ids in dwell should match post_ids in raw_vis
vis_post_ids = set(raw_vis["post_id"].dropna().unique())
dwell_post_ids = set(dwell["post_id"].dropna().unique())
log(f"  Post IDs in dwell but not in raw_vis: {len(dwell_post_ids - vis_post_ids)}")
log(f"  Post IDs in raw_vis but not in dwell: {len(vis_post_ids - dwell_post_ids)}")

# Sanity: wave assignment
wave_dist = sess["wave"].value_counts(dropna=False).to_dict()
log(f"\n  Wave distribution in session table: {wave_dist}")
log(f"  NOTE: Only 1 participant has both waves in df_visibility.csv. "
    f"Data appears to be predominantly wave 1.")

# Positions > 50
if (pos_coverage['max_pos'] > 50).sum() > 0:
    over50 = pos_coverage[pos_coverage['max_pos'] > 50]
    log(f"\n  Sessions with >50 positions (n={len(over50)}):")
    for _, r in over50.head(10).iterrows():
        log(f"    session={r['session_id'][:15]}  max_pos={r['max_pos']}  "
            f"n_posts={r['n_posts']}  sort_by={r['sort_by']}")

fig, axes = plt.subplots(1, 2, figsize=(12, 4))
axes[0].hist(pos_coverage["n_with_position"], bins=30, color="steelblue", edgecolor="none")
axes[0].set_xlabel("N posts with inferred position per session")
axes[0].set_ylabel("Sessions")
axes[0].set_title("Posts with inferred position per session")

for cond, col in [("original", "steelblue"), ("random", "coral")]:
    sub = pos_coverage[pos_coverage["sort_by"] == cond]["max_pos"].dropna()
    axes[1].hist(sub, bins=30, alpha=0.5, label=cond, color=col, edgecolor="none")
axes[1].axvline(50, color="black", linestyle="--", linewidth=1, label="Feed size=50")
axes[1].set_xlabel("Max inferred position per session")
axes[1].set_ylabel("Sessions")
axes[1].set_title("Max feed position reached by condition")
axes[1].legend()

plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "fig_position_coverage.png"), dpi=150)
plt.close()

# ---------------------------------------------------------------------------
# 6. Survey completeness and linking
# ---------------------------------------------------------------------------
log("\n## 6. Survey Completeness and Participant Linking\n")

log(f"  Survey rows: {len(survey)}")
log(f"  Survey unique PIDs: {survey['prolific_pid'].nunique() if 'prolific_pid' in survey.columns else 'col missing'}")

if "prolific_pid" in survey.columns:
    matched = sess["prolific_pid"].isin(survey["prolific_pid"])
    log(f"  Sessions matched to survey: {matched.sum()} / {len(sess)} "
        f"({100*matched.mean():.1f}%)")

# Survey column missingness for key variables
key_survey_cols = ["gender", "birth_year", "country", "education",
                   "party_id", "political_ideology",
                   "fb_use_freq", "fb_post_freq", "fb_like_freq", "prolific_pid"]
log(f"\n  Missing rates for key survey columns:")
for col in key_survey_cols:
    if col in survey.columns:
        n_null = survey[col].isna().sum()
        log(f"    {col:<25} null: {n_null:>5} ({100*n_null/len(survey):.1f}%)")

if "fb_use_freq" in survey.columns:
    log(f"\n  Facebook use frequency distribution:")
    for k, v in survey["fb_use_freq"].value_counts(dropna=False).items():
        log(f"    {str(k):<40} {v:>5}")

# ---------------------------------------------------------------------------
# 7. Zero-dwell investigation
# ---------------------------------------------------------------------------
log("\n## 7. Zero-Dwell Investigation\n")

vis_enter = raw_vis[raw_vis["in_view"].astype(str).str.lower() == "true"]
vis_exit  = raw_vis[raw_vis["in_view"].astype(str).str.lower() == "false"]

log(f"  in_view=True rows:  {len(vis_enter)}")
log(f"  in_view=False rows: {len(vis_exit)}")
log(f"  Ratio exits/enters: {len(vis_exit)/max(len(vis_enter),1):.2f}")

# Posts with only exits (no enter event) per session
enter_pairs = vis_enter.groupby(["session_id","post_id"]).size().reset_index(name="n_enters")
exit_pairs  = vis_exit.groupby(["session_id","post_id"]).size().reset_index(name="n_exits")
all_pairs = enter_pairs.merge(exit_pairs, on=["session_id","post_id"], how="outer").fillna(0)
exit_only = all_pairs[all_pairs["n_enters"] == 0]
enter_only = all_pairs[all_pairs["n_exits"] == 0]
log(f"  (session, post) pairs with exits only (no enter): {len(exit_only)} "
    f"→ explain zero dwell")
log(f"  (session, post) pairs with enters only (no exit): {len(enter_only)} "
    f"→ truncated at session end")

# ---------------------------------------------------------------------------
# Save report
# ---------------------------------------------------------------------------
report_path = os.path.join(OUT_DIR, "eda_report.md")
with open(report_path, "w") as f:
    f.write("\n".join(findings))

print(f"\nEDA complete. Report saved to {report_path}")
print("Figures: fig_event_dist.png, fig_dwell_dist.png, "
      "fig_session_coverage.png, fig_position_coverage.png")
