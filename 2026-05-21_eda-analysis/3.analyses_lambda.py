"""
H1 re-specification: exponential rate parameter λ as outcome.

Pre-registered outcome (linear slope) is misspecified: H2 shows the mean dwell
curve follows exponential decay (AIC advantage 115+ units over linear). The linear
slope conflates decay rate with scroll depth.

This script fits dwell = a·exp(−λ·position) + c per session and uses λ (the decay
rate) as the H1 outcome. The pre-registered paired LME is then:
    λ ~ sort_rand + wave + (1 | prolific_pid)

Exclusions beyond wrangle.py:
  - Sessions with fewer than 5 positive-dwell posts with inferred position (cannot
    reliably estimate 3-parameter exponential from sparse data).
  - Curve-fit failures (convergence error or non-positive parameters).

Outputs:
  wrangled_lambda.csv           — per-session λ, a, c, R², n_posts, condition, wave
  analyses_lambda_results.md    — numerical results
  fig_lambda_dist.png           — λ distribution by condition (paired subset + all)
  fig_lambda_decay_overlay.png  — mean decay curves with exponential fit overlaid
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
from scipy.optimize import curve_fit

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

results = []

def log(msg=""):
    print(msg)
    results.append(str(msg))

def hline():
    log("-" * 60)


# ---------------------------------------------------------------------------
# Load data
# ---------------------------------------------------------------------------
dwell  = pd.read_csv(os.path.join(OUT_DIR, "wrangled_dwell.csv"))
sess   = pd.read_csv(os.path.join(OUT_DIR, "wrangled_sessions.csv"))

dwell["dwell_s_cap"] = dwell["dwell_s"].clip(upper=120)

sess_meta = sess.drop_duplicates("session_id").set_index("session_id")

log("=" * 60)
log("H1 RE-SPECIFICATION — Exponential Rate Parameter λ")
log("=" * 60)
log()
log(f"Total sessions: {dwell['session_id'].nunique()}")
log(f"(session, post) records: {len(dwell)}")
log()


# ---------------------------------------------------------------------------
# Fit exponential model per session
# ---------------------------------------------------------------------------
def exp_func(x, a, b, c):
    return a * np.exp(-b * x) + c


MIN_POSTS = 5  # minimum positive-dwell posts with position to attempt fit

lambda_rows = []
n_fit_attempted = 0
n_fit_ok = 0
n_fit_failed = 0
n_skipped_sparse = 0

for session_id, grp in dwell.groupby("session_id"):
    # Use only positive-dwell posts with known position
    grp_pos = grp[(grp["dwell_s_cap"] > 0) & grp["position"].notna()].copy()

    if len(grp_pos) < MIN_POSTS:
        n_skipped_sparse += 1
        continue

    n_fit_attempted += 1
    x = grp_pos["position"].values.astype(float)
    y = grp_pos["dwell_s_cap"].values

    try:
        popt, _ = curve_fit(
            exp_func, x, y,
            p0=[float(y.max()), 0.1, float(y.min())],
            bounds=([0, 1e-6, 0], [np.inf, np.inf, np.inf]),
            maxfev=10000,
        )
        a_hat, lambda_hat, c_hat = popt
        y_pred = exp_func(x, *popt)
        ss_res = np.sum((y - y_pred) ** 2)
        ss_tot = np.sum((y - y.mean()) ** 2)
        r2 = 1 - ss_res / ss_tot if ss_tot > 1e-9 else np.nan
        n_fit_ok += 1
        lambda_rows.append({
            "session_id": session_id,
            "lam": lambda_hat,       # "lambda" is a Python keyword; use "lam"
            "a": a_hat,
            "c": c_hat,
            "r2": r2,
            "n_posts": len(grp_pos),
        })
    except Exception:
        n_fit_failed += 1

log(f"Sessions skipped (< {MIN_POSTS} positive-dwell posts): {n_skipped_sparse}")
log(f"Fit attempted: {n_fit_attempted}")
log(f"Fit succeeded: {n_fit_ok}")
log(f"Fit failed (convergence): {n_fit_failed}")
log()

lambda_df = pd.DataFrame(lambda_rows)
lambda_df["sort_by"]      = lambda_df["session_id"].map(sess_meta["sort_by"])
lambda_df["prolific_pid"] = lambda_df["session_id"].map(sess_meta["prolific_pid"])
lambda_df["wave"]         = lambda_df["session_id"].map(sess_meta["wave"])

# Log-transform λ for analysis (distribution is heavily right-skewed).
# lam=0 is theoretically possible (flat decay); add small epsilon before log.
# Use log(lam + 0.001) — ε = 0.001 is << median (0.17), so negligible shift for
# most sessions while avoiding log(0) for the small fraction with lam≈0.
EPSILON = 0.001
lambda_df["log_lam"] = np.log(lambda_df["lam"] + EPSILON)

log(f"Sessions with valid λ: {len(lambda_df)}")
log(f"  Condition balance: {lambda_df['sort_by'].value_counts(dropna=False).to_dict()}")
log(f"  Wave balance: {lambda_df['wave'].value_counts(dropna=False).to_dict()}")
log()

# Describe λ distribution
log("λ distribution (all sessions with valid fit):")
log(f"  mean={lambda_df['lam'].mean():.4f}, median={lambda_df['lam'].median():.4f}, "
    f"SD={lambda_df['lam'].std():.4f}")
log(f"  p5={lambda_df['lam'].quantile(0.05):.4f}, "
    f"p25={lambda_df['lam'].quantile(0.25):.4f}, "
    f"p75={lambda_df['lam'].quantile(0.75):.4f}, "
    f"p95={lambda_df['lam'].quantile(0.95):.4f}")
log(f"  NOTE: right-skewed (median << mean); analyses use log(λ+0.001)")
log(f"  log(λ+ε): mean={lambda_df['log_lam'].mean():.4f}, "
    f"median={lambda_df['log_lam'].median():.4f}, "
    f"SD={lambda_df['log_lam'].std():.4f}")
log(f"  R² distribution: mean={lambda_df['r2'].mean():.3f}, "
    f"median={lambda_df['r2'].median():.3f}, "
    f"pct R²>0.1: {100*(lambda_df['r2']>0.1).mean():.1f}%")
log()

# Save λ dataset
lambda_df.to_csv(os.path.join(OUT_DIR, "wrangled_lambda.csv"), index=False)
log(f"Saved wrangled_lambda.csv: {lambda_df.shape}")
log()


# ---------------------------------------------------------------------------
# H1 analysis with λ — between-person (reference)
# ---------------------------------------------------------------------------
hline()
log("A. Between-person analysis (reference, all valid sessions):")
hline()

orig = lambda_df[lambda_df["sort_by"] == "original"]["lam"].dropna()
rand = lambda_df[lambda_df["sort_by"] == "random"]["lam"].dropna()
orig_log = lambda_df[lambda_df["sort_by"] == "original"]["log_lam"].dropna()
rand_log = lambda_df[lambda_df["sort_by"] == "random"]["log_lam"].dropna()

u, p_mw = stats.mannwhitneyu(orig, rand, alternative="two-sided")
t, p_t  = stats.ttest_ind(orig_log, rand_log)

log(f"  Original: n={len(orig)}, mean_lam={orig.mean():.4f}, median_lam={orig.median():.4f}")
log(f"  Random:   n={len(rand)}, mean_lam={rand.mean():.4f}, median_lam={rand.median():.4f}")
log(f"  Mann-Whitney U={u:.0f}, p={p_mw:.4f}  (raw λ, non-parametric)")
log(f"  Welch t on log(λ): t={t:.3f}, p={p_t:.4f}")

try:
    lme_data = lambda_df.dropna(subset=["log_lam", "sort_by", "prolific_pid"]).copy()
    lme_data["sort_rand"] = (lme_data["sort_by"] == "random").astype(int)
    lme_fit = smf.mixedlm(
        "log_lam ~ sort_rand", lme_data, groups=lme_data["prolific_pid"]
    ).fit(reml=True)
    log(f"\n  LME: log(λ) ~ sort_rand + (1|pid), n_sessions={len(lme_data)}")
    log(f"  sort_rand: coeff={lme_fit.params['sort_rand']:.5f}, "
        f"SE={lme_fit.bse['sort_rand']:.5f}, "
        f"z={lme_fit.tvalues['sort_rand']:.3f}, "
        f"p={lme_fit.pvalues['sort_rand']:.4f}")
    log(f"  Intercept (original)={lme_fit.params['Intercept']:.5f}")
    log(f"  Interpretation: exp(coeff)={np.exp(lme_fit.params['sort_rand']):.4f} "
        f"= multiplicative change in λ for random vs original")
except Exception as e:
    log(f"  LME failed: {e}")

log()


# ---------------------------------------------------------------------------
# H1 analysis with λ — paired within-person (pre-registered confirmatory)
# ---------------------------------------------------------------------------
hline()
log("B. Pre-registered paired within-person analysis (confirmatory):")
hline()

# Participants with complete λ estimates in both waves
paired_pids = set(
    lambda_df.dropna(subset=["prolific_pid", "wave", "lam"])
    .groupby("prolific_pid")
    .filter(lambda g: g["wave"].nunique() >= 2)
    ["prolific_pid"]
)
log(f"  Participants with valid λ in both waves: {len(paired_pids)}")

paired = lambda_df[
    lambda_df["prolific_pid"].isin(paired_pids) &
    lambda_df["lam"].notna() &
    lambda_df["sort_by"].notna() &
    lambda_df["wave"].notna()
].copy()
paired["sort_rand"] = (paired["sort_by"] == "random").astype(int)
paired["wave_c"]    = paired["wave"] - 1  # 0 = wave 1, 1 = wave 2

log(f"  Sessions in paired analysis: {len(paired)}")
log(f"  Condition × wave:")
log(f"  {pd.crosstab(paired['sort_by'], paired['wave']).to_string()}")

# Descriptive (raw λ and log λ)
orig_p     = paired[paired["sort_by"] == "original"]["lam"].dropna()
rand_p     = paired[paired["sort_by"] == "random"]["lam"].dropna()
orig_p_log = paired[paired["sort_by"] == "original"]["log_lam"].dropna()
rand_p_log = paired[paired["sort_by"] == "random"]["log_lam"].dropna()

log(f"\n  Original: n={len(orig_p)}, mean_lam={orig_p.mean():.4f}, median_lam={orig_p.median():.4f}")
log(f"  Random:   n={len(rand_p)}, mean_lam={rand_p.mean():.4f}, median_lam={rand_p.median():.4f}")

u_p, p_mw_p = stats.mannwhitneyu(orig_p, rand_p, alternative="two-sided")
log(f"  Mann-Whitney (raw λ, ignoring pairing): U={u_p:.0f}, p={p_mw_p:.4f}")

# Paired LME on log(λ) — primary analysis
try:
    paired_fit = smf.mixedlm(
        "log_lam ~ sort_rand + wave_c",
        paired,
        groups=paired["prolific_pid"]
    ).fit(reml=True)
    log(f"\n  PRIMARY: LME: log(λ) ~ sort_rand + wave + (1|pid)")
    log(f"  n_pairs={len(paired_pids)}, n_sessions={len(paired)}")
    log(f"  sort_rand: coeff={paired_fit.params['sort_rand']:.5f}, "
        f"SE={paired_fit.bse['sort_rand']:.5f}, "
        f"z={paired_fit.tvalues['sort_rand']:.3f}, "
        f"p={paired_fit.pvalues['sort_rand']:.4f}")
    log(f"  Interpretation: exp({paired_fit.params['sort_rand']:.4f})="
        f"{np.exp(paired_fit.params['sort_rand']):.4f} "
        f"= multiplicative change in λ for random vs original")
    log(f"  wave_c:    coeff={paired_fit.params['wave_c']:.5f}, "
        f"SE={paired_fit.bse['wave_c']:.5f}, "
        f"z={paired_fit.tvalues['wave_c']:.3f}, "
        f"p={paired_fit.pvalues['wave_c']:.4f}")
    log(f"  Intercept={paired_fit.params['Intercept']:.5f}")
    re_var = paired_fit.cov_re.values[0][0]
    log(f"  Random intercept variance={re_var:.5f}, SD={re_var**0.5:.5f}")
    log(f"  Residual SD={paired_fit.scale**0.5:.5f}")
    d_within = abs(paired_fit.params['sort_rand']) / (paired_fit.scale ** 0.5)
    log(f"  Cohen's d (within-person) ≈ {d_within:.4f}")
except Exception as e:
    log(f"  Paired LME failed: {e}")

# Paired t-test fallback on log(λ) differences (simpler, for reporting)
try:
    pivot_log = paired.pivot_table(
        index="prolific_pid", columns="sort_rand", values="log_lam", aggfunc="mean"
    ).dropna()
    if 1 in pivot_log.columns and 0 in pivot_log.columns:
        diffs_log = pivot_log[1] - pivot_log[0]  # random - original in log scale
        t_p, p_p = stats.ttest_1samp(diffs_log, 0)
        log(f"\n  Paired t-test on log(λ) diff (random − original), n={len(diffs_log)}:")
        log(f"  mean_diff={diffs_log.mean():.4f} (= {np.exp(diffs_log.mean()):.3f}× on raw scale), "
            f"SD={diffs_log.std():.4f}, t={t_p:.3f}, p={p_p:.4f}")
except Exception as e:
    log(f"  Paired t-test failed: {e}")

log()


# ---------------------------------------------------------------------------
# Comparison: linear slope vs λ in same paired sample
# ---------------------------------------------------------------------------
hline()
log("C. Linear slope (original metric) in same paired sessions (for direct comparison):")
hline()

# Load old slope results
dwell_for_slope = dwell.copy()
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
    dwell_for_slope.groupby("session_id")
    .apply(compute_slope, include_groups=False)
    .reset_index(name="slope")
)
slope_df["sort_by"]     = slope_df["session_id"].map(sess_meta["sort_by"])
slope_df["prolific_pid"] = slope_df["session_id"].map(sess_meta["prolific_pid"])
slope_df["wave"]         = slope_df["session_id"].map(sess_meta["wave"])

paired_slopes = slope_df[
    slope_df["prolific_pid"].isin(paired_pids) &
    slope_df["slope"].notna() &
    slope_df["sort_by"].notna() &
    slope_df["wave"].notna()
].copy()
paired_slopes["sort_rand"] = (paired_slopes["sort_by"] == "random").astype(int)
paired_slopes["wave_c"]    = paired_slopes["wave"] - 1

try:
    slope_fit = smf.mixedlm(
        "slope ~ sort_rand + wave_c",
        paired_slopes,
        groups=paired_slopes["prolific_pid"]
    ).fit(reml=True)
    log(f"  LME (linear slope): sort_rand coeff={slope_fit.params['sort_rand']:.5f}, "
        f"SE={slope_fit.bse['sort_rand']:.5f}, "
        f"p={slope_fit.pvalues['sort_rand']:.4f}, n_sessions={len(paired_slopes)}")
    log(f"  Random intercept SD={slope_fit.cov_re.values[0][0]**0.5:.5f}")
except Exception as e:
    log(f"  Slope LME failed: {e}")

log()


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

# Figure 1: λ distribution by condition (all + paired subset)
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

# All sessions — log scale for display clarity
for cond, col in [("original", "steelblue"), ("random", "coral")]:
    sub = lambda_df[lambda_df["sort_by"] == cond]["log_lam"].dropna()
    axes[0].hist(sub, bins=40, alpha=0.5,
                 label=f"{cond} (n={len(sub)})", color=col, edgecolor="none")
axes[0].set_xlabel("log(λ + 0.001)  [λ = exponential decay rate]")
axes[0].set_ylabel("Sessions")
axes[0].set_title("log(λ) distribution by condition\n(all sessions with valid fit)")
axes[0].legend()

# Paired subset
for cond, col in [("original", "steelblue"), ("random", "coral")]:
    sub = paired[paired["sort_by"] == cond]["log_lam"].dropna()
    axes[1].hist(sub, bins=35, alpha=0.5,
                 label=f"{cond} (n={len(sub)})", color=col, edgecolor="none")
axes[1].set_xlabel("log(λ + 0.001)")
axes[1].set_ylabel("Sessions")
axes[1].set_title("log(λ) distribution — paired subset\n(pre-registered confirmatory analysis)")
axes[1].legend()

plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "fig_lambda_dist.png"), dpi=150)
plt.close()

# Figure 2: Mean decay curves with exponential fit overlaid, by condition
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

mean_dwell = (
    dwell[(dwell["position"].notna()) & (dwell["dwell_s_cap"] > 0)]
    .groupby(["sort_by", "position"])["dwell_s_cap"]
    .agg(["mean", "sem", "count"])
    .reset_index()
)

colors = {"original": "steelblue", "random": "coral"}
for ax, cond in zip(axes, ["original", "random"]):
    grp = mean_dwell[mean_dwell["sort_by"] == cond].copy()
    grp = grp[grp["position"].between(1, 30)].sort_values("position")
    x = grp["position"].values.astype(float)
    y = grp["mean"].values
    ci = 1.96 * grp["sem"].values

    ax.scatter(x, y, s=12, color=colors[cond], alpha=0.6, label="Observed mean")
    ax.fill_between(x, y - ci, y + ci, alpha=0.15, color=colors[cond])

    # Fit exponential to mean curve
    try:
        popt, _ = curve_fit(
            exp_func, x, y,
            p0=[y.max(), 0.1, y.min()],
            bounds=([0, 1e-6, 0], [np.inf, np.inf, np.inf]),
            maxfev=5000
        )
        x_fine = np.linspace(x.min(), x.max(), 200)
        ax.plot(x_fine, exp_func(x_fine, *popt),
                color="black", linewidth=2,
                label=f"Exp fit: λ={popt[1]:.3f}, a={popt[0]:.1f}, c={popt[2]:.1f}")
    except Exception:
        pass

    ax.set_xlabel("Feed position")
    ax.set_ylabel("Mean dwell time (s, positive only)")
    ax.set_title(f"{cond.capitalize()} sort\nMean dwell curve with exponential fit")
    ax.legend(fontsize=9)
    ax.set_xlim(1, 30)

plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "fig_lambda_decay_overlay.png"), dpi=150)
plt.close()

log("Figures saved: fig_lambda_dist.png, fig_lambda_decay_overlay.png")

# ---------------------------------------------------------------------------
# Save report
# ---------------------------------------------------------------------------
report_path = os.path.join(OUT_DIR, "analyses_lambda_results.md")
with open(report_path, "w") as f:
    f.write("\n".join(results))
log(f"Results saved to {report_path}")
