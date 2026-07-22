"""
Cross-table data-integrity tests for the Facebook Feed Effects study.

Purpose
-------
Verify that records across the raw event tables, the derived wrangled tables,
and the survey reconcile with the study design (two-wave within-participant
crossover, 50 posts per session, N~555 participants). Each test is a small,
isolated function returning a structured result so failures can be inspected
one at a time.

Design (per .claude/CLAUDE.md rules)
------------------------------------
- Data directory is parameterized (--data-dir / --wrangled-dir).
- One well-isolated function per check; each returns a Check(...) record.
- No mutation of source data; read-only.
- Tolerances are explicit constants so "reasonable" is auditable.

Usage
-----
    python data_integrity_tests.py                 # uses defaults below
    python data_integrity_tests.py --data-dir ../data \
        --wrangled-dir ../2026-05-21_eda-analysis --json out.json
"""

import argparse
import ast
import json
import os
from dataclasses import dataclass, asdict, field
from typing import Any, Optional

import pandas as pd

# --------------------------------------------------------------------------
# Configuration / expected values (from CLAUDE.md + findings.md, 2026-05-22)
# --------------------------------------------------------------------------
EXPECT = {
    "df_visibility_rows": 45045,
    "testdata_new_sessions": 344,
    "wrangled_total_sessions": 685,
    "wave1_sessions": 421,
    "wave2_sessions": 252,
    # 252 participants have >=2 sessions (every wave-2 session pairs with a
    # wave-1 session). The 220 figure in findings.md is a *downstream analysis*
    # subset (participants with a computable exponential/linear slope in BOTH
    # waves), not a raw-data property, so it is not asserted here.
    "paired_participants": 252,
    "slope_paired_subset": 220,  # documented, not tested against raw data
    "cond_original": 354,
    "cond_random": 349,
    "dwell_cap_s": 120.0,
    "max_posts_per_session": 50,
}

# Tolerances
COUNT_TOL = 5          # absolute tolerance for headline session/participant counts
POSTS_MEDIAN_RANGE = (5, 25)   # plausible median posts viewed per session
DWELL_P99_RANGE = (10, 60)     # plausible p99 dwell seconds (pre-cap raw)


# --------------------------------------------------------------------------
# Result container
# --------------------------------------------------------------------------
@dataclass
class Check:
    name: str
    passed: bool
    observed: Any
    expected: Any
    detail: str = ""

    def line(self) -> str:
        status = "PASS" if self.passed else "FAIL"
        return f"[{status}] {self.name}: observed={self.observed} expected={self.expected}  {self.detail}"


# --------------------------------------------------------------------------
# Loading helpers
# --------------------------------------------------------------------------
def load_tsv(data_dir: str, fname: str) -> pd.DataFrame:
    return pd.read_csv(os.path.join(data_dir, fname), sep="\t",
                       on_bad_lines="skip", low_memory=False)


def find_survey(data_dir: str) -> Optional[str]:
    for f in os.listdir(data_dir):
        if f.startswith("responses-") and f.endswith(".csv"):
            return f
    return None


def _approx(observed, expected, tol) -> bool:
    return abs(observed - expected) <= tol


# --------------------------------------------------------------------------
# Test 1 — participant / session counts reconcile across tables
# --------------------------------------------------------------------------
def test_session_counts(data_dir, wrangled_dir):
    checks = []
    vis = load_tsv(data_dir, "df_visibility.csv")
    test = load_tsv(data_dir, "testdata.csv")
    w1_sessions = set(vis["session_id"].dropna().unique())
    new_sessions = test[~test["session_id"].isin(w1_sessions)]["session_id"].nunique()

    checks.append(Check(
        "testdata new sessions (wave-2 source)",
        _approx(new_sessions, EXPECT["testdata_new_sessions"], COUNT_TOL),
        new_sessions, EXPECT["testdata_new_sessions"],
        "sessions in testdata.csv absent from df_visibility.csv",
    ))

    sess = pd.read_csv(os.path.join(wrangled_dir, "wrangled_sessions.csv"))
    n_total = sess["session_id"].nunique()
    checks.append(Check(
        "wrangled_sessions total sessions",
        _approx(n_total, EXPECT["wrangled_total_sessions"], COUNT_TOL),
        n_total, EXPECT["wrangled_total_sessions"],
    ))

    if "wave" in sess.columns:
        wave_counts = sess.drop_duplicates("session_id")["wave"].value_counts(dropna=False).to_dict()
        w1 = int(sess[sess["wave"] == 1]["session_id"].nunique())
        w2 = int(sess[sess["wave"] == 2]["session_id"].nunique())
        checks.append(Check(
            "wave-1 sessions", _approx(w1, EXPECT["wave1_sessions"], COUNT_TOL),
            w1, EXPECT["wave1_sessions"], f"full wave dist: {wave_counts}"))
        checks.append(Check(
            "wave-2 sessions", _approx(w2, EXPECT["wave2_sessions"], COUNT_TOL),
            w2, EXPECT["wave2_sessions"]))

    # paired participants (>=2 sessions with a pid)
    if "prolific_pid" in sess.columns:
        per_pid = (sess.dropna(subset=["prolific_pid"])
                       .drop_duplicates("session_id")
                       .groupby("prolific_pid")["session_id"].count())
        paired = int((per_pid >= 2).sum())
        checks.append(Check(
            "paired participants (>=2 sessions)",
            _approx(paired, EXPECT["paired_participants"], COUNT_TOL),
            paired, EXPECT["paired_participants"],
            "should equal wave-2 session count (every wave-2 pairs with wave-1); "
            "the 220 slope-paired subset is a downstream analysis filter"))
        # internal consistency: paired participants == wave-2 sessions
        checks.append(Check(
            "paired participants == wave-2 session count",
            paired == w2,
            (paired, w2), "equal"))
    return checks


# --------------------------------------------------------------------------
# Test 2 — event-volume sanity
# --------------------------------------------------------------------------
def test_event_volume(data_dir, wrangled_dir):
    checks = []
    df = load_tsv(data_dir, "df.csv")
    vis = load_tsv(data_dir, "df_visibility.csv")

    # df_visibility rows == usm-post-visibility subset of df.csv
    n_vis_in_df = int((df["event"] == "usm-post-visibility").sum())
    checks.append(Check(
        "df_visibility rows == df.csv visibility events",
        n_vis_in_df == len(vis),
        (len(vis), n_vis_in_df), "equal",
        "df_visibility should be exactly the usm-post-visibility subset"))

    # per-session visibility events within plausible range (not ~0, not absurd)
    ev_per_sess = vis.groupby("session_id").size()
    med = int(ev_per_sess.median())
    zero_sessions = int((ev_per_sess == 0).sum())
    checks.append(Check(
        "median visibility events / session plausible",
        10 <= med <= 1000,
        med, "10..1000",
        f"min={ev_per_sess.min()}, max={ev_per_sess.max()}, zero-event sessions={zero_sessions}"))
    return checks


# --------------------------------------------------------------------------
# Test 3 — posts-seen vs session-length coherence
# --------------------------------------------------------------------------
def test_posts_vs_length(data_dir, wrangled_dir):
    checks = []
    sess = pd.read_csv(os.path.join(wrangled_dir, "wrangled_sessions.csv"))
    dwell = pd.read_csv(os.path.join(wrangled_dir, "wrangled_dwell.csv"))

    # posts viewed per session: median in plausible range, none exceed 50
    med_posts = float(sess["n_posts_viewed"].median())
    max_posts = float(sess["n_posts_viewed"].max())
    lo, hi = POSTS_MEDIAN_RANGE
    checks.append(Check(
        "median posts viewed / session plausible",
        lo <= med_posts <= hi,
        med_posts, f"{lo}..{hi}"))
    checks.append(Check(
        "no session exceeds 50 posts (post-exclusion)",
        max_posts <= EXPECT["max_posts_per_session"],
        max_posts, f"<= {EXPECT['max_posts_per_session']}"))

    # dwell cap respected
    max_dwell = float(dwell["dwell_s"].max())
    checks.append(Check(
        "dwell cap respected",
        max_dwell <= EXPECT["dwell_cap_s"] + 1e-6,
        round(max_dwell, 3), f"<= {EXPECT['dwell_cap_s']}"))

    # p99 dwell in plausible range
    p99 = float(dwell["dwell_s"].quantile(0.99))
    lo, hi = DWELL_P99_RANGE
    checks.append(Check(
        "p99 dwell per post plausible",
        lo <= p99 <= hi,
        round(p99, 2), f"{lo}..{hi}"))

    # total session dwell ~ sum of per-post dwell (aggregation consistency)
    agg = dwell.groupby("session_id")["dwell_s"].sum()
    merged = sess[["session_id", "total_dwell_s"]].merge(
        agg.rename("recomputed").reset_index(), on="session_id", how="inner")
    max_abs_diff = float((merged["total_dwell_s"] - merged["recomputed"]).abs().max())
    checks.append(Check(
        "session total_dwell == sum(per-post dwell)",
        max_abs_diff < 0.01,
        round(max_abs_diff, 4), "< 0.01 s",
        f"checked {len(merged)} sessions"))
    return checks


# --------------------------------------------------------------------------
# Test 4 — enter/exit balance per (session, post)
# --------------------------------------------------------------------------
def test_enter_exit_balance(data_dir, wrangled_dir):
    checks = []
    vis = load_tsv(data_dir, "df_visibility.csv")
    iv = (vis["in_view"].astype(str).str.strip().str.lower()
          .map({"true": True, "false": False, "1": True, "0": False}))
    vis = vis.assign(_iv=iv)
    grp = vis.groupby(["session_id", "post_id"])["_iv"]
    enters = grp.apply(lambda s: (s == True).sum())
    exits = grp.apply(lambda s: (s == False).sum())
    diff = (enters - exits)
    # A well-formed record has |enters - exits| <= 1 (one may be truncated at
    # session boundary). Report share within tolerance.
    within = float((diff.abs() <= 1).mean())
    checks.append(Check(
        "enter/exit counts balanced per (session,post)",
        within >= 0.90,
        round(within, 4), ">= 0.90 within |diff|<=1",
        f"n (session,post) pairs = {len(diff)}; mean |enters-exits| = {round(diff.abs().mean(),3)}"))
    return checks


# --------------------------------------------------------------------------
# Test 5 — join integrity (condition, pid, survey dedup, orphan posts)
# --------------------------------------------------------------------------
def test_join_integrity(data_dir, wrangled_dir):
    checks = []
    dwell = pd.read_csv(os.path.join(wrangled_dir, "wrangled_dwell.csv"))

    # every dwell row resolves to a condition
    sort_cov = float(dwell["sort_by"].notna().mean())
    checks.append(Check(
        "dwell rows with condition assigned",
        sort_cov >= 0.95,
        f"{sort_cov:.1%}", ">= 95%"))
    pid_cov = float(dwell["prolific_pid"].notna().mean())
    checks.append(Check(
        "dwell rows with prolific_pid",
        pid_cov >= 0.90,
        f"{pid_cov:.1%}", ">= 90%"))

    # survey dedup: dedup file has unique session_id and fewer rows than raw
    surv_path = os.path.join(wrangled_dir, "wrangled_survey.csv")
    dedup_path = os.path.join(wrangled_dir, "wrangled_survey_dedup.csv")
    if os.path.exists(surv_path) and os.path.exists(dedup_path):
        surv = pd.read_csv(surv_path)
        dedup = pd.read_csv(dedup_path)
        key = "survey_session_id" if "survey_session_id" in dedup.columns else "session_id"
        unique_ok = dedup[key].is_unique if key in dedup.columns else False
        checks.append(Check(
            "survey_dedup has one row per session",
            bool(unique_ok) and len(dedup) < len(surv),
            (len(dedup), len(surv)), "dedup unique & < raw",
            f"key={key}; removed {len(surv) - len(dedup)} duplicate rows"))
    return checks


# --------------------------------------------------------------------------
# Test 6 — condition balance
# --------------------------------------------------------------------------
def test_condition_balance(data_dir, wrangled_dir):
    checks = []
    sess = pd.read_csv(os.path.join(wrangled_dir, "wrangled_sessions.csv"))
    counts = sess.drop_duplicates("session_id")["sort_by"].value_counts().to_dict()
    n_orig = int(counts.get("original", 0))
    n_rand = int(counts.get("random", 0))
    checks.append(Check(
        "original-condition sessions",
        _approx(n_orig, EXPECT["cond_original"], COUNT_TOL + 5),
        n_orig, EXPECT["cond_original"], f"full dist: {counts}"))
    checks.append(Check(
        "random-condition sessions",
        _approx(n_rand, EXPECT["cond_random"], COUNT_TOL + 5),
        n_rand, EXPECT["cond_random"]))
    # rough 50/50 balance
    if n_orig + n_rand > 0:
        frac = n_orig / (n_orig + n_rand)
        checks.append(Check(
            "condition split near 50/50",
            0.40 <= frac <= 0.60,
            f"{frac:.1%} original", "40%..60%"))
    return checks


# --------------------------------------------------------------------------
# Runner
# --------------------------------------------------------------------------
TESTS = [
    ("T1 session/participant counts", test_session_counts),
    ("T2 event volume", test_event_volume),
    ("T3 posts vs session length", test_posts_vs_length),
    ("T4 enter/exit balance", test_enter_exit_balance),
    ("T5 join integrity", test_join_integrity),
    ("T6 condition balance", test_condition_balance),
]


def run(data_dir, wrangled_dir):
    results = []
    for label, fn in TESTS:
        print(f"\n### {label}")
        try:
            checks = fn(data_dir, wrangled_dir)
        except Exception as e:  # keep other tests running
            checks = [Check(label, False, f"ERROR: {e}", "no error")]
        for c in checks:
            print("  " + c.line())
            results.append({"group": label, **asdict(c)})
    n_pass = sum(r["passed"] for r in results)
    print(f"\n==== {n_pass}/{len(results)} checks passed ====")
    return results


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default=os.path.join(here, "..", "data"))
    ap.add_argument("--wrangled-dir",
                    default=os.path.join(here, "..", "2026-05-21_eda-analysis"))
    ap.add_argument("--json", default=os.path.join(here, "integrity_results.json"))
    args = ap.parse_args()

    results = run(os.path.abspath(args.data_dir),
                  os.path.abspath(args.wrangled_dir))
    with open(args.json, "w") as f:
        json.dump(results, f, indent=2, default=str)
    print(f"\nWrote {args.json}")
    # exit non-zero if any failures (useful for CI)
    failures = [r for r in results if not r["passed"]]
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
