"""
Analyses 1–8 for Facebook Feed Effects study.
Reads wrangled_dwell.csv, wrangled_sessions.csv, wrangled_survey.csv.

Pre-processing decisions applied here (beyond wrangle.py):
  - Exclude sessions with max_position > 50: test/pilot sessions already excluded
    in wrangle.py; this step is a safety check only.
  - Survey linked to sessions via session_id == survey_session_id.
  - Wave 2 data (testdata.csv new sessions) is now incorporated: 252 participants
    have paired wave 1 + wave 2 sessions, enabling the pre-registered within-person
    crossover analysis for H1.
  - Dwell times capped at 120s per post.

Outputs (all in same directory):
  fig_h1_decay_curve.png          — mean dwell time per position by condition
  fig_h1_slope_dist.png           — per-session slope distribution by condition
  fig_h2_curve_fits.png           — linear / exponential / quadratic fit overlay
  fig_h3_backscroll.png           — upscroll count distribution by condition
  fig_h4_depth.png                — max position reached by condition
  fig_h5_total_dwell.png          — total session dwell time by condition
  fig_h6_primacy.png              — % dwell in positions 1–5 vs 6–50 by condition
  fig_h8_moderators.png           — slope by fb_use_freq × condition
  analyses_results.md             — numerical results summary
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
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy.optimize import curve_fit

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.dirname(OUT_DIR), "data")

results = []

def log(msg=""):
    print(msg)
    results.append(msg)

def hline():
    log("-" * 60)

# ---------------------------------------------------------------------------
# Load and pre-process
# ---------------------------------------------------------------------------
dwell  = pd.read_csv(os.path.join(OUT_DIR, "wrangled_dwell.csv"))
sess   = pd.read_csv(os.path.join(OUT_DIR, "wrangled_sessions.csv"))
survey = pd.read_csv(os.path.join(OUT_DIR, "wrangled_survey.csv"))

# Exclude test sessions (max_position > 50)
max_pos = dwell.groupby("session_id")["position"].max()
test_sessions = set(max_pos[max_pos > 50].index)
log(f"Excluding {len(test_sessions)} test sessions with max_position > 50: {test_sessions}")
dwell = dwell[~dwell["session_id"].isin(test_sessions)].copy()
sess  = sess[~sess["session_id"].isin(test_sessions)].copy()

# Cap dwell at 120s
dwell["dwell_s_cap"] = dwell["dwell_s"].clip(upper=120)

# Survey linkage: session_id == survey_session_id
survey_link = survey[["survey_session_id", "gender", "birth_year",
                       "fb_use_freq", "political_ideology", "education",
                       "party_id"]].rename(columns={"survey_session_id": "session_id"})
# Keep only complete-case survey rows
survey_link = survey_link.dropna(subset=["session_id"])

sess = sess.merge(survey_link, on="session_id", how="left")

log(f"Analysis dataset: {dwell['session_id'].nunique()} sessions, "
    f"{len(dwell)} (session, post) records")
log(f"Condition split — original: "
    f"{sess['sort_by'].eq('original').sum()}, "
    f"random: {sess['sort_by'].eq('random').sum()}")
wave_dist = sess["wave"].value_counts(dropna=False).to_dict()
log(f"Wave split: {wave_dist}")
n_paired = (
    sess.dropna(subset=["prolific_pid","wave"])
    .groupby("prolific_pid")["wave"].count()
    >= 2
).sum()
log(f"Participants with 2 sessions (paired design): {n_paired}")
log()

# Helper: two-sample test (Mann-Whitney + t-test, report both)
def compare_two(orig, rand, label):
    u, p_mw = stats.mannwhitneyu(orig.dropna(), rand.dropna(), alternative="two-sided")
    t, p_t  = stats.ttest_ind(orig.dropna(), rand.dropna())
    log(f"  {label}")
    log(f"    original: n={len(orig.dropna())}, mean={orig.mean():.3f}, median={orig.median():.3f}, sd={orig.std():.3f}")
    log(f"    random:   n={len(rand.dropna())}, mean={rand.mean():.3f}, median={rand.median():.3f}, sd={rand.std():.3f}")
    log(f"    Mann-Whitney U={u:.0f}, p={p_mw:.4f}")
    log(f"    Welch t={t:.3f}, p={p_t:.4f}")

# ============================================================
# ANALYSIS 1 — H1: Attention decay slope by condition
# ============================================================
log("=" * 60)
log("ANALYSIS 1 — H1: Attention Decay Slope (pre-registered)")
log("=" * 60)

# Compute per-session OLS slope of dwell_s_cap ~ position
def compute_slope(grp):
    grp = grp.dropna(subset=["position", "dwell_s_cap"])
    if len(grp) < 3:
        return np.nan
    x = grp["position"].values.astype(float)
    y = grp["dwell_s_cap"].values
    # Centre position so intercept is interpretable
    x_c = x - x.mean()
    slope, intercept = np.polyfit(x_c, y, 1)
    return slope

sess_slopes = (
    dwell.groupby("session_id")
    .apply(compute_slope, include_groups=False)
    .reset_index(name="slope")
)
sess_meta = sess.drop_duplicates("session_id").set_index("session_id")
sess_slopes["sort_by"]      = sess_slopes["session_id"].map(sess_meta["sort_by"])
sess_slopes["prolific_pid"] = sess_slopes["session_id"].map(sess_meta["prolific_pid"])
sess_slopes["wave"]         = sess_slopes["session_id"].map(sess_meta["wave"])

orig_slopes = sess_slopes[sess_slopes["sort_by"] == "original"]["slope"].dropna()
rand_slopes = sess_slopes[sess_slopes["sort_by"] == "random"]["slope"].dropna()

hline()
log("Per-session OLS slope of dwell_time ~ position (centred)")
compare_two(orig_slopes, rand_slopes, "slope (sec/position)")

# ---- A. Between-person analysis (all sessions, for reference) ----
log("\n  A. Between-person analysis (all sessions, reference only):")
try:
    lme_data = sess_slopes.dropna(subset=["slope","sort_by","prolific_pid"]).copy()
    lme_data["sort_rand"] = (lme_data["sort_by"] == "random").astype(int)
    lme_model = smf.mixedlm("slope ~ sort_rand", lme_data, groups=lme_data["prolific_pid"])
    lme_fit = lme_model.fit(reml=True)
    log(f"  LME: slope ~ sort_rand + (1|prolific_pid), n_sessions={len(lme_data)}")
    log(f"  sort_rand: coeff={lme_fit.params['sort_rand']:.4f}, "
        f"SE={lme_fit.bse['sort_rand']:.4f}, "
        f"z={lme_fit.tvalues['sort_rand']:.3f}, "
        f"p={lme_fit.pvalues['sort_rand']:.4f}")
    log(f"  Intercept (original)={lme_fit.params['Intercept']:.4f}")
except Exception as e:
    log(f"  LME failed: {e}")

# ---- B. Pre-registered within-person paired analysis (confirmatory) ----
log("\n  B. Pre-registered paired analysis (participants with 2 sessions):")
paired_pids = set(
    sess_slopes.dropna(subset=["prolific_pid","wave","slope"])
    .groupby("prolific_pid").filter(lambda g: g["wave"].nunique() >= 2)
    ["prolific_pid"]
)
log(f"  Participants with both waves: {len(paired_pids)}")

paired_data = sess_slopes[
    sess_slopes["prolific_pid"].isin(paired_pids) &
    sess_slopes["slope"].notna() &
    sess_slopes["sort_by"].notna() &
    sess_slopes["wave"].notna()
].copy()
paired_data["sort_rand"] = (paired_data["sort_by"] == "random").astype(int)
paired_data["wave_c"] = paired_data["wave"] - 1  # wave 1=0, wave 2=1

log(f"  Sessions in paired analysis: {len(paired_data)}")
log(f"  Condition × wave distribution:")
log(f"  {pd.crosstab(paired_data['sort_by'], paired_data['wave']).to_string()}")

try:
    paired_model = smf.mixedlm(
        "slope ~ sort_rand + wave_c",
        paired_data,
        groups=paired_data["prolific_pid"]
    )
    paired_fit = paired_model.fit(reml=True)
    log(f"\n  LME: slope ~ sort_rand + wave + (1|prolific_pid)")
    log(f"  sort_rand: coeff={paired_fit.params['sort_rand']:.4f}, "
        f"SE={paired_fit.bse['sort_rand']:.4f}, "
        f"z={paired_fit.tvalues['sort_rand']:.3f}, "
        f"p={paired_fit.pvalues['sort_rand']:.4f}")
    log(f"  wave_c:    coeff={paired_fit.params['wave_c']:.4f}, "
        f"SE={paired_fit.bse['wave_c']:.4f}, "
        f"z={paired_fit.tvalues['wave_c']:.3f}, "
        f"p={paired_fit.pvalues['wave_c']:.4f}")
    log(f"  Intercept={paired_fit.params['Intercept']:.4f}")
    re_var = paired_fit.cov_re.values[0][0]
    log(f"  Random intercept variance={re_var:.4f}, "
        f"SD={re_var**0.5:.4f}")
except Exception as e:
    log(f"  Paired LME failed: {e}")
    log("  Falling back to paired t-test on per-participant slope differences...")
    pivot = paired_data.pivot_table(
        index="prolific_pid", columns="sort_rand", values="slope", aggfunc="mean"
    )
    pivot = pivot.dropna()
    if 1 in pivot.columns and 0 in pivot.columns:
        diffs = pivot[1] - pivot[0]
        t, p = stats.ttest_1samp(diffs, 0)
        log(f"  Paired t-test on slope(random) - slope(original):")
        log(f"  mean diff={diffs.mean():.4f}, SD={diffs.std():.4f}, n={len(diffs)}")
        log(f"  t={t:.3f}, p={p:.4f}")

# Descriptive: mean dwell per position by condition
log("\n  Computing mean dwell per position...")
mean_dwell = (
    dwell[dwell["position"].notna() & dwell["dwell_s_cap"].notna()]
    .groupby(["sort_by", "position"])["dwell_s_cap"]
    .agg(["mean", "sem", "count"])
    .reset_index()
)

fig, axes = plt.subplots(1, 2, figsize=(14, 5))

colors = {"original": "steelblue", "random": "coral"}
for cond, grp in mean_dwell.groupby("sort_by"):
    grp = grp[grp["position"] <= 50].sort_values("position")
    ci = 1.96 * grp["sem"]
    axes[0].plot(grp["position"], grp["mean"], label=cond, color=colors.get(cond,"gray"))
    axes[0].fill_between(grp["position"], grp["mean"]-ci, grp["mean"]+ci,
                         alpha=0.2, color=colors.get(cond,"gray"))
axes[0].set_xlabel("Feed position")
axes[0].set_ylabel("Mean dwell time (s)")
axes[0].set_title("H1: Mean dwell time per position by condition\n(mean ± 95% CI)")
axes[0].legend()
axes[0].set_xlim(1, 50)

# Slope distribution
for cond, col in [("original","steelblue"), ("random","coral")]:
    sub = sess_slopes[sess_slopes["sort_by"]==cond]["slope"].dropna()
    axes[1].hist(sub.clip(-1, 0.2), bins=40, alpha=0.5, label=cond, color=col, edgecolor="none")
axes[1].axvline(0, color="black", linestyle="--", linewidth=1)
axes[1].set_xlabel("OLS slope (s/position), clipped")
axes[1].set_ylabel("Sessions")
axes[1].set_title("H1: Per-session attention decay slope distribution")
axes[1].legend()

plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "fig_h1_decay_curve.png"), dpi=150)
plt.close()

# ============================================================
# ANALYSIS 2 — H2: Decay curve shape
# ============================================================
log()
log("=" * 60)
log("ANALYSIS 2 — H2: Decay Curve Shape")
log("=" * 60)

fig, axes = plt.subplots(1, 2, figsize=(14, 5))

aic_results = {}
for ax, cond in zip(axes, ["original", "random"]):
    grp = mean_dwell[mean_dwell["sort_by"]==cond].copy()
    grp = grp[grp["position"].between(2, 49)].sort_values("position")
    x = grp["position"].values.astype(float)
    y = grp["mean"].values

    # Linear
    coeffs_lin = np.polyfit(x, y, 1)
    y_lin = np.polyval(coeffs_lin, x)
    ss_lin = np.sum((y - y_lin)**2)
    aic_lin = len(x) * np.log(ss_lin/len(x)) + 2*2

    # Quadratic
    coeffs_quad = np.polyfit(x, y, 2)
    y_quad = np.polyval(coeffs_quad, x)
    ss_quad = np.sum((y - y_quad)**2)
    aic_quad = len(x) * np.log(ss_quad/len(x)) + 2*3

    # Exponential: y = a * exp(-b * x) + c
    def exp_func(x, a, b, c):
        return a * np.exp(-b * x) + c
    try:
        popt, _ = curve_fit(exp_func, x, y, p0=[y.max(), 0.05, y.min()],
                            maxfev=5000, bounds=([0, 0, -np.inf], [np.inf, np.inf, np.inf]))
        y_exp = exp_func(x, *popt)
        ss_exp = np.sum((y - y_exp)**2)
        aic_exp = len(x) * np.log(ss_exp/len(x)) + 2*3
        exp_ok = True
    except Exception:
        aic_exp = np.inf
        exp_ok = False

    aic_results[cond] = {"linear": aic_lin, "quadratic": aic_quad, "exponential": aic_exp}

    log(f"\n  Condition={cond}")
    log(f"    AIC linear:      {aic_lin:.2f}")
    log(f"    AIC quadratic:   {aic_quad:.2f}")
    log(f"    AIC exponential: {aic_exp:.2f}")
    best = min(["linear","quadratic","exponential"], key=lambda k: aic_results[cond][k])
    log(f"    Best fit: {best}")

    ax.scatter(x, y, s=10, color="gray", alpha=0.6, label="observed")
    ax.plot(x, y_lin, label=f"linear (AIC={aic_lin:.0f})", linewidth=1.5)
    ax.plot(x, y_quad, label=f"quadratic (AIC={aic_quad:.0f})", linewidth=1.5, linestyle="--")
    if exp_ok:
        ax.plot(x, y_exp, label=f"exponential (AIC={aic_exp:.0f})", linewidth=1.5, linestyle=":")
    ax.set_xlabel("Feed position")
    ax.set_ylabel("Mean dwell time (s)")
    ax.set_title(f"H2: Curve shape — {cond}")
    ax.legend(fontsize=8)

plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "fig_h2_curve_fits.png"), dpi=150)
plt.close()

# ============================================================
# ANALYSIS 3 — H3: Backscrolling
# ============================================================
log()
log("=" * 60)
log("ANALYSIS 3 — H3: Backscrolling (upscrolls per session)")
log("=" * 60)

hline()
orig_up = sess[sess["sort_by"]=="original"]["n_upscrolls"].dropna()
rand_up = sess[sess["sort_by"]=="random"]["n_upscrolls"].dropna()
compare_two(orig_up, rand_up, "n_upscrolls per session")

# Up:down ratio
sess["updown_ratio"] = sess["n_upscrolls"] / (sess["n_downscrolls"] + 1)
orig_ratio = sess[sess["sort_by"]=="original"]["updown_ratio"].dropna()
rand_ratio = sess[sess["sort_by"]=="random"]["updown_ratio"].dropna()
log()
compare_two(orig_ratio, rand_ratio, "up:down scroll ratio")

fig, axes = plt.subplots(1, 2, figsize=(12, 4))
for cond, col in [("original","steelblue"), ("random","coral")]:
    sub = sess[sess["sort_by"]==cond]["n_upscrolls"].dropna()
    axes[0].hist(sub.clip(upper=200), bins=40, alpha=0.5, label=cond,
                 color=col, edgecolor="none")
axes[0].set_xlabel("N upscrolls per session")
axes[0].set_ylabel("Sessions")
axes[0].set_title("H3: Upscroll count by condition")
axes[0].legend()

for cond, col in [("original","steelblue"), ("random","coral")]:
    sub = sess[sess["sort_by"]==cond]["updown_ratio"].dropna().clip(upper=1.5)
    axes[1].hist(sub, bins=40, alpha=0.5, label=cond, color=col, edgecolor="none")
axes[1].set_xlabel("Up:down scroll ratio")
axes[1].set_ylabel("Sessions")
axes[1].set_title("H3: Up:down scroll ratio by condition")
axes[1].legend()

plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "fig_h3_backscroll.png"), dpi=150)
plt.close()

# ============================================================
# ANALYSIS 4 — H4: Feed depth
# ============================================================
log()
log("=" * 60)
log("ANALYSIS 4 — H4: Feed Depth (max position reached)")
log("=" * 60)

hline()
orig_depth = sess[sess["sort_by"]=="original"]["max_position"].dropna()
rand_depth = sess[sess["sort_by"]=="random"]["max_position"].dropna()
compare_two(orig_depth, rand_depth, "max_position per session")

orig_np = sess[sess["sort_by"]=="original"]["n_posts_viewed"].dropna()
rand_np = sess[sess["sort_by"]=="random"]["n_posts_viewed"].dropna()
log()
compare_two(orig_np, rand_np, "n_posts_viewed per session")

fig, axes = plt.subplots(1, 2, figsize=(12, 4))
for cond, col in [("original","steelblue"), ("random","coral")]:
    sub = sess[sess["sort_by"]==cond]["max_position"].dropna()
    axes[0].hist(sub, bins=30, alpha=0.5, label=cond, color=col, edgecolor="none")
axes[0].set_xlabel("Max feed position reached")
axes[0].set_ylabel("Sessions")
axes[0].set_title("H4: Feed depth by condition")
axes[0].legend()

for cond, col in [("original","steelblue"), ("random","coral")]:
    sub = sess[sess["sort_by"]==cond]["n_posts_viewed"].dropna()
    axes[1].hist(sub, bins=25, alpha=0.5, label=cond, color=col, edgecolor="none")
axes[1].set_xlabel("N unique posts viewed")
axes[1].set_ylabel("Sessions")
axes[1].set_title("H4: Posts viewed per session by condition")
axes[1].legend()

plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "fig_h4_depth.png"), dpi=150)
plt.close()

# ============================================================
# ANALYSIS 5 — H5: Total session dwell time
# ============================================================
log()
log("=" * 60)
log("ANALYSIS 5 — H5: Total Session Dwell Time")
log("=" * 60)

hline()
orig_td = sess[sess["sort_by"]=="original"]["total_dwell_s"].dropna()
rand_td = sess[sess["sort_by"]=="random"]["total_dwell_s"].dropna()
compare_two(orig_td, rand_td, "total_dwell_s per session")

fig, ax = plt.subplots(figsize=(7, 4))
for cond, col in [("original","steelblue"), ("random","coral")]:
    sub = sess[sess["sort_by"]==cond]["total_dwell_s"].dropna().clip(upper=300)
    ax.hist(sub, bins=40, alpha=0.5, label=cond, color=col, edgecolor="none")
ax.set_xlabel("Total dwell time (s), clipped at 300s")
ax.set_ylabel("Sessions")
ax.set_title("H5: Total session dwell time by condition")
ax.legend()
plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "fig_h5_total_dwell.png"), dpi=150)
plt.close()

# ============================================================
# ANALYSIS 6 — H6: Primacy effect
# ============================================================
log()
log("=" * 60)
log("ANALYSIS 6 — H6: Primacy Effect (attention to top positions)")
log("=" * 60)

# % of session dwell in positions 1–5
dwell_by_pos = dwell.copy()
dwell_by_pos["top5"] = dwell_by_pos["position"] <= 5

primacy = (
    dwell_by_pos.groupby("session_id")
    .apply(
        lambda g: pd.Series({
            "total_dwell": g["dwell_s_cap"].sum(),
            "top5_dwell": g.loc[g["top5"], "dwell_s_cap"].sum(),
        }), include_groups=False
    )
    .reset_index()
)
primacy["pct_top5"] = primacy["top5_dwell"] / primacy["total_dwell"].replace(0, np.nan)
primacy["sort_by"] = primacy["session_id"].map(sess_meta["sort_by"])

# Gini coefficient
def gini(arr):
    arr = np.sort(np.abs(arr[~np.isnan(arr)]))
    n = len(arr)
    if n == 0:
        return np.nan
    index = np.arange(1, n+1)
    return (2 * np.sum(index * arr) / (n * np.sum(arr))) - (n + 1) / n

gini_by_sess = (
    dwell.groupby("session_id")["dwell_s_cap"]
    .apply(gini)
    .reset_index(name="gini")
)
gini_by_sess["sort_by"] = gini_by_sess["session_id"].map(sess_meta["sort_by"])

hline()
orig_p5 = primacy[primacy["sort_by"]=="original"]["pct_top5"].dropna()
rand_p5 = primacy[primacy["sort_by"]=="random"]["pct_top5"].dropna()
compare_two(orig_p5, rand_p5, "% dwell time in positions 1–5")

log()
orig_g = gini_by_sess[gini_by_sess["sort_by"]=="original"]["gini"].dropna()
rand_g = gini_by_sess[gini_by_sess["sort_by"]=="random"]["gini"].dropna()
compare_two(orig_g, rand_g, "Gini coefficient of dwell distribution")

fig, axes = plt.subplots(1, 2, figsize=(12, 4))
for cond, col in [("original","steelblue"), ("random","coral")]:
    sub = primacy[primacy["sort_by"]==cond]["pct_top5"].dropna()
    axes[0].hist(sub, bins=30, alpha=0.5, label=cond, color=col, edgecolor="none")
axes[0].set_xlabel("Fraction of session dwell in positions 1–5")
axes[0].set_ylabel("Sessions")
axes[0].set_title("H6: Primacy effect — % attention to top 5 positions")
axes[0].legend()

for cond, col in [("original","steelblue"), ("random","coral")]:
    sub = gini_by_sess[gini_by_sess["sort_by"]==cond]["gini"].dropna()
    axes[1].hist(sub, bins=30, alpha=0.5, label=cond, color=col, edgecolor="none")
axes[1].set_xlabel("Gini coefficient")
axes[1].set_ylabel("Sessions")
axes[1].set_title("H6: Gini coefficient of dwell distribution")
axes[1].legend()

plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "fig_h6_primacy.png"), dpi=150)
plt.close()

# ============================================================
# ANALYSIS 7 — H7: Wave / order effects
# ============================================================
log()
log("=" * 60)
log("ANALYSIS 7 — H7: Wave/Order Effects")
log("=" * 60)
log("  Wave 2 data now available (testdata.csv). Previously blocked.")
log()

paired_sess = sess[sess["prolific_pid"].isin(paired_pids)].copy()
log(f"  Paired participants: {paired_sess['prolific_pid'].nunique()}")
log(f"  Wave 1 sessions: {(paired_sess['wave']==1).sum()}")
log(f"  Wave 2 sessions: {(paired_sess['wave']==2).sum()}")

hline()
# Compare session-level engagement across waves within paired participants
for var, label in [
    ("total_dwell_s", "Total dwell time (s)"),
    ("n_posts_viewed", "N posts viewed"),
    ("max_position", "Max position reached"),
]:
    w1_vals = paired_sess[paired_sess["wave"]==1][var].dropna()
    w2_vals = paired_sess[paired_sess["wave"]==2][var].dropna()
    log(f"\n  {label}:")
    log(f"    Wave 1: mean={w1_vals.mean():.2f}, median={w1_vals.median():.2f}, n={len(w1_vals)}")
    log(f"    Wave 2: mean={w2_vals.mean():.2f}, median={w2_vals.median():.2f}, n={len(w2_vals)}")
    _, p_mw = stats.mannwhitneyu(w1_vals, w2_vals, alternative="two-sided")
    log(f"    Mann-Whitney p={p_mw:.4f}")

# Condition assignment by wave
log()
log("  Condition assignment by wave (paired participants only):")
cross_tab = pd.crosstab(
    paired_sess["wave"].map({1: "Wave 1", 2: "Wave 2"}),
    paired_sess["sort_by"]
)
log(cross_tab.to_string())

# ============================================================
# ANALYSIS 8 — H8: Individual differences as moderators
# ============================================================
log()
log("=" * 60)
log("ANALYSIS 8 — H8: Individual Differences as Moderators")
log("=" * 60)

# Merge slopes with survey (sess already has survey columns from the earlier merge)
slopes_survey = sess_slopes.merge(
    sess[["session_id",
          "fb_use_freq","political_ideology","education",
          "gender","birth_year"]],
    on="session_id", how="left"
)
n_survey_matched = slopes_survey["fb_use_freq"].notna().sum()
log(f"  Sessions with survey data: {n_survey_matched} / {len(slopes_survey)}")

if n_survey_matched > 20:
    # Facebook use frequency × condition
    fb_order = [
        "Several times a day", "Once or twice a day", "Every other day",
        "Once or twice a week", "Once or twice a month",
        "A few times a year", "Never"
    ]
    slopes_survey["fb_freq_num"] = slopes_survey["fb_use_freq"].map(
        {v: i for i, v in enumerate(fb_order)}
    )

    fig, ax = plt.subplots(figsize=(10, 5))
    for cond, col in [("original","steelblue"), ("random","coral")]:
        sub = slopes_survey[
            (slopes_survey["sort_by"]==cond) & slopes_survey["fb_freq_num"].notna()
        ]
        means = sub.groupby("fb_freq_num")["slope"].mean()
        sems  = sub.groupby("fb_freq_num")["slope"].sem()
        ax.plot(means.index, means.values, label=cond, color=col, marker="o")
        ax.fill_between(means.index,
                        means.values - 1.96*sems.values,
                        means.values + 1.96*sems.values,
                        alpha=0.2, color=col)
    ax.set_xticks(range(len(fb_order)))
    ax.set_xticklabels([v.replace(" ", "\n") for v in fb_order], fontsize=7)
    ax.set_xlabel("Facebook use frequency (frequent → infrequent)")
    ax.set_ylabel("Mean attention decay slope")
    ax.set_title("H8: Attention decay slope by FB use frequency × condition")
    ax.legend()
    ax.axhline(0, color="black", linewidth=0.8, linestyle="--")
    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "fig_h8_moderators.png"), dpi=150)
    plt.close()

    # Interaction model
    try:
        sub = slopes_survey.dropna(subset=["slope","sort_by","fb_freq_num"]).copy()
        sub["sort_rand"] = (sub["sort_by"] == "random").astype(float)
        sub["fb_c"] = sub["fb_freq_num"] - sub["fb_freq_num"].mean()
        int_model = smf.ols("slope ~ sort_rand * fb_c", data=sub).fit()
        log(f"\n  OLS: slope ~ sort_rand * fb_use_freq")
        log(f"  sort_rand:   coeff={int_model.params['sort_rand']:.4f}, "
            f"p={int_model.pvalues['sort_rand']:.4f}")
        log(f"  fb_c:        coeff={int_model.params['fb_c']:.4f}, "
            f"p={int_model.pvalues['fb_c']:.4f}")
        log(f"  sort_rand:fb_c: coeff={int_model.params['sort_rand:fb_c']:.4f}, "
            f"p={int_model.pvalues['sort_rand:fb_c']:.4f}")
        log(f"  R² = {int_model.rsquared:.4f}, n = {len(sub)}")
    except Exception as e:
        log(f"  Interaction model error: {e}")
else:
    log(f"  Insufficient survey-linked data ({n_survey_matched} sessions). Skipping.")

# ============================================================
# Save report
# ============================================================
report_path = os.path.join(OUT_DIR, "analyses_results.md")
with open(report_path, "w") as f:
    f.write("\n".join(results))

print(f"\nAnalyses complete. Results saved to {report_path}")
