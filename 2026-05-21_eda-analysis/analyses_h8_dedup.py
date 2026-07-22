"""
Survey deduplication and H8 re-analysis.

Problem: 60 survey sessions have 2–5 responses (87 duplicate rows total).
22 of these have conflicting values for key moderators (e.g., fb_use_freq).
The current H8 in analyses.py uses an uncontrolled merge that may draw from
any of the duplicate rows.

Strategy: keep the earliest submission per survey_session_id
(sort by survey_submit ascending, take first). This preserves the original
response before any resubmission, which is most likely the genuine answer.

Outputs:
  wrangled_survey_dedup.csv      — 1,080 rows (one per session)
  analyses_h8_dedup_results.md   — H8 with both slope and log(λ) outcomes
  fig_h8_dedup_slope.png         — slope × FB use frequency × condition
  fig_h8_dedup_lambda.png        — log(λ) × FB use frequency × condition
"""

import os
import warnings
warnings.filterwarnings("ignore")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy.stats as stats
import statsmodels.formula.api as smf

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

results = []

def log(msg=""):
    print(msg)
    results.append(str(msg))

def hline():
    log("-" * 60)


# ---------------------------------------------------------------------------
# Step 1: Deduplicate survey
# ---------------------------------------------------------------------------
survey_raw = pd.read_csv(os.path.join(OUT_DIR, "wrangled_survey.csv"))

log("=" * 60)
log("SURVEY DEDUPLICATION")
log("=" * 60)
log(f"Raw rows: {len(survey_raw)}, unique sessions: {survey_raw['survey_session_id'].nunique()}")

dup_counts = survey_raw.groupby("survey_session_id").size()
log(f"Sessions with 1 response:   {(dup_counts == 1).sum()}")
log(f"Sessions with 2+ responses: {(dup_counts > 1).sum()}  ({(dup_counts[dup_counts>1]-1).sum()} extra rows)")

# Sort by survey_submit ascending; keep first (earliest) per session
survey_raw["survey_submit"] = pd.to_datetime(survey_raw["survey_submit"], errors="coerce")
survey_dedup = (
    survey_raw
    .sort_values("survey_submit", ascending=True, na_position="last")
    .drop_duplicates(subset=["survey_session_id"], keep="first")
    .reset_index(drop=True)
)

log(f"\nAfter deduplication: {len(survey_dedup)} rows")
log(f"Rows removed: {len(survey_raw) - len(survey_dedup)}")

# Verify key moderators unchanged
for col in ["fb_use_freq", "political_ideology"]:
    if col in survey_dedup.columns:
        log(f"  {col} null after dedup: {survey_dedup[col].isna().sum()}")

survey_dedup.to_csv(os.path.join(OUT_DIR, "wrangled_survey_dedup.csv"), index=False)
log(f"\nSaved wrangled_survey_dedup.csv: {survey_dedup.shape}")
log()


# ---------------------------------------------------------------------------
# Step 2: Load analysis data and merge deduplicated survey
# ---------------------------------------------------------------------------
dwell = pd.read_csv(os.path.join(OUT_DIR, "wrangled_dwell.csv"))
sess  = pd.read_csv(os.path.join(OUT_DIR, "wrangled_sessions.csv"))
lam   = pd.read_csv(os.path.join(OUT_DIR, "wrangled_lambda.csv"))

dwell["dwell_s_cap"] = dwell["dwell_s"].clip(upper=120)

# Build session-level metadata
sess_meta = sess.drop_duplicates("session_id").set_index("session_id")

# Compute per-session linear slope (same as analyses.py)
def compute_slope(grp):
    grp = grp.dropna(subset=["position", "dwell_s_cap"])
    if len(grp) < 3:
        return np.nan
    x = grp["position"].values.astype(float)
    y = grp["dwell_s_cap"].values
    x_c = x - x.mean()
    slope, _ = np.polyfit(x_c, y, 1)
    return slope

slope_df = (
    dwell.groupby("session_id")
    .apply(compute_slope, include_groups=False)
    .reset_index(name="slope")
)
slope_df["sort_by"]      = slope_df["session_id"].map(sess_meta["sort_by"])
slope_df["prolific_pid"] = slope_df["session_id"].map(sess_meta["prolific_pid"])
slope_df["wave"]         = slope_df["session_id"].map(sess_meta["wave"])

# Merge deduplicated survey
survey_link = survey_dedup[
    ["survey_session_id", "fb_use_freq", "political_ideology",
     "education", "gender", "birth_year"]
].rename(columns={"survey_session_id": "session_id"})

slope_survey = slope_df.merge(survey_link, on="session_id", how="left")
lam_survey   = lam.merge(survey_link, on="session_id", how="left")

# FB use frequency ordinal encoding
fb_order = [
    "Several times a day", "Once or twice a day", "Every other day",
    "Once or twice a week", "Once or twice a month",
    "A few times a year", "Never"
]
for df in [slope_survey, lam_survey]:
    df["fb_freq_num"] = df["fb_use_freq"].map({v: i for i, v in enumerate(fb_order)})

log("=" * 60)
log("H8 RE-ANALYSIS — Deduplicated Survey")
log("=" * 60)
log(f"Slope sessions matched to survey: {slope_survey['fb_use_freq'].notna().sum()} / {len(slope_survey)}")
log(f"Lambda sessions matched to survey: {lam_survey['fb_use_freq'].notna().sum()} / {len(lam_survey)}")
log()


# ---------------------------------------------------------------------------
# H8a: Slope ~ sort_rand × fb_use_freq (deduplicated)
# ---------------------------------------------------------------------------
hline()
log("H8a: Linear slope ~ sort_rand × fb_use_freq (deduplicated survey)")
hline()

sub_slope = slope_survey.dropna(subset=["slope", "sort_by", "fb_freq_num"]).copy()
sub_slope["sort_rand"] = (sub_slope["sort_by"] == "random").astype(float)
sub_slope["fb_c"] = sub_slope["fb_freq_num"] - sub_slope["fb_freq_num"].mean()

log(f"N sessions: {len(sub_slope)}")

try:
    m = smf.ols("slope ~ sort_rand * fb_c", data=sub_slope).fit()
    log(f"  sort_rand:      coeff={m.params['sort_rand']:.4f}, p={m.pvalues['sort_rand']:.4f}")
    log(f"  fb_c:           coeff={m.params['fb_c']:.4f}, p={m.pvalues['fb_c']:.4f}")
    log(f"  sort_rand:fb_c: coeff={m.params['sort_rand:fb_c']:.4f}, p={m.pvalues['sort_rand:fb_c']:.4f}")
    log(f"  R² = {m.rsquared:.4f}, adj-R² = {m.rsquared_adj:.4f}")
except Exception as e:
    log(f"  OLS failed: {e}")

log()


# ---------------------------------------------------------------------------
# H8b: log(λ) ~ sort_rand × fb_use_freq (new, with λ outcome)
# ---------------------------------------------------------------------------
hline()
log("H8b: log(λ) ~ sort_rand × fb_use_freq (new outcome, deduplicated)")
hline()

sub_lam = lam_survey.dropna(subset=["log_lam", "sort_by", "fb_freq_num"]).copy()
sub_lam["sort_rand"] = (sub_lam["sort_by"] == "random").astype(float)
sub_lam["fb_c"] = sub_lam["fb_freq_num"] - sub_lam["fb_freq_num"].mean()

log(f"N sessions: {len(sub_lam)}")

try:
    m_lam = smf.ols("log_lam ~ sort_rand * fb_c", data=sub_lam).fit()
    log(f"  sort_rand:      coeff={m_lam.params['sort_rand']:.4f}, p={m_lam.pvalues['sort_rand']:.4f}")
    log(f"  fb_c:           coeff={m_lam.params['fb_c']:.4f}, p={m_lam.pvalues['fb_c']:.4f}")
    log(f"  sort_rand:fb_c: coeff={m_lam.params['sort_rand:fb_c']:.4f}, p={m_lam.pvalues['sort_rand:fb_c']:.4f}")
    log(f"  R² = {m_lam.rsquared:.4f}, adj-R² = {m_lam.rsquared_adj:.4f}")
except Exception as e:
    log(f"  OLS failed: {e}")

log()


# ---------------------------------------------------------------------------
# Supplementary: compare pre/post deduplication counts for affected sessions
# ---------------------------------------------------------------------------
hline()
log("Deduplication impact check (22 sessions with conflicting fb_use_freq)")
hline()

# Find sessions where the chosen response differs from what would have been
# selected by the old (non-deterministic) merge
survey_raw = pd.read_csv(os.path.join(OUT_DIR, "wrangled_survey.csv"))
dup_sessions = survey_raw.groupby("survey_session_id").filter(lambda g: len(g) > 1)
if "fb_use_freq" in dup_sessions.columns:
    conflicting = (
        dup_sessions.groupby("survey_session_id")["fb_use_freq"]
        .nunique().reset_index()
    )
    conflicting = conflicting[conflicting["fb_use_freq"] > 1]
    log(f"  Sessions with conflicting fb_use_freq: {len(conflicting)}")
    log(f"  These {len(conflicting)} sessions now use their earliest submission.")

log()


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------
def plot_h8(data, outcome_col, outcome_label, figpath, title_suffix=""):
    fig, ax = plt.subplots(figsize=(10, 5))
    colors = {"original": "steelblue", "random": "coral"}
    for cond, col in [("original", "steelblue"), ("random", "coral")]:
        sub = data[(data["sort_by"] == cond) & data["fb_freq_num"].notna()]
        means = sub.groupby("fb_freq_num")[outcome_col].mean()
        sems  = sub.groupby("fb_freq_num")[outcome_col].sem()
        ax.plot(means.index, means.values, label=cond, color=col, marker="o")
        ax.fill_between(means.index,
                        means.values - 1.96 * sems.values,
                        means.values + 1.96 * sems.values,
                        alpha=0.2, color=col)
    ax.set_xticks(range(len(fb_order)))
    ax.set_xticklabels([v.replace(" ", "\n") for v in fb_order], fontsize=7)
    ax.set_xlabel("Facebook use frequency (frequent → infrequent)")
    ax.set_ylabel(outcome_label)
    ax.set_title(f"H8: {outcome_label} by FB use frequency × condition\n"
                 f"(deduplicated survey{title_suffix})")
    ax.legend()
    ax.axhline(0, color="black", linewidth=0.8, linestyle="--")
    plt.tight_layout()
    fig.savefig(figpath, dpi=150)
    plt.close()

plot_h8(
    sub_slope, "slope", "Attention decay slope (s/position)",
    os.path.join(OUT_DIR, "fig_h8_dedup_slope.png")
)
plot_h8(
    sub_lam, "log_lam", "log(λ)  [exponential decay rate]",
    os.path.join(OUT_DIR, "fig_h8_dedup_lambda.png"),
    title_suffix=", λ outcome"
)

log("Figures saved: fig_h8_dedup_slope.png, fig_h8_dedup_lambda.png")

# ---------------------------------------------------------------------------
# Save report
# ---------------------------------------------------------------------------
report_path = os.path.join(OUT_DIR, "analyses_h8_dedup_results.md")
with open(report_path, "w") as f:
    f.write("\n".join(results))
log(f"\nResults saved to {report_path}")
