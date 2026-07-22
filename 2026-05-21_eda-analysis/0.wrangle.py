"""
Data wrangling pipeline for Facebook Feed Effects study.

Data sources:
  Wave 1: data/df_visibility.csv (45,045 rows) — flat column format
  Wave 2: data/testdata.csv (78,230 rows) — all event properties packed in
          a single JSON 'properties' column; new sessions not already in
          df_visibility are extracted and used as wave 2.

Outputs (written to same directory):
  wrangled_dwell.csv     — one row per (session_id, post_id): dwell_s,
                           position, sort_by, prolific_pid, wave
  wrangled_sessions.csv  — one row per session: sort_by, prolific_pid,
                           total_dwell_s, n_upscrolls, n_downscrolls,
                           max_position, n_posts_viewed, wave
  wrangled_survey.csv    — survey responses with renamed columns

Design choices:
  - Condition: extracted from $feature_flag_payloads['treatment_berlin'] JSON
    for both wave 1 (flat column) and wave 2 (nested in properties dict).
  - Prolific PID: parsed from person_properties JSON (100% coverage) in both
    sources; direct columns have <10% coverage.
  - Position: inferred from temporal order of first in_view=True event per
    (session, post_id). Valid for top-to-bottom scrolling; minor noise (~0.011
    Spearman error) at session start.
  - Dwell: sum of (exit_time - enter_time) for all enter/exit cycles per
    (session, post_id). Enter/exit events paired chronologically.
  - Wave assignment: session timestamps used to assign wave 1 (Aug-Sep 2024,
    df_visibility) vs wave 2 (Oct 2024, testdata new sessions). For participants
    with 2 sessions, earlier session = wave 1, later = wave 2.
  - Exclusions: first and last inferred position per session (pre-registration
    artefact); sessions with max_position > 50 (test/dev sessions).
"""

import ast
import json
import os

import numpy as np
import pandas as pd

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.dirname(OUT_DIR), "data")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def parse_sort_by_ffp(payload):
    """Extract sort_by from $feature_flag_payloads string (wave 1 flat column)."""
    try:
        d = ast.literal_eval(str(payload))
        inner = json.loads(d["treatment_berlin"])
        return inner.get("sort_by")
    except Exception:
        return None


def parse_sort_by_props(prop_str):
    """Extract sort_by from properties JSON dict (wave 2 packed format)."""
    try:
        props = ast.literal_eval(str(prop_str))
        # Primary: $feature_flag_payloads nested inside properties
        ffp = props.get("$feature_flag_payloads", {})
        if isinstance(ffp, dict) and "treatment_berlin" in ffp:
            inner = json.loads(ffp["treatment_berlin"])
            sb = inner.get("sort_by")
            if sb:
                return str(sb)
        # Fallback: $feature/should_sort_random boolean (older pilot flag)
        val = props.get("$feature/should_sort_random")
        if val is True:
            return "random"
        if val is False:
            return "original"
    except Exception:
        pass
    return None


def extract_pid_from_pp(pp_str):
    """Extract prolific_pid from person_properties JSON string."""
    try:
        pp = ast.literal_eval(str(pp_str))
        if isinstance(pp, dict):
            params = pp.get("prolificParams", {})
            if isinstance(params, str):
                params = json.loads(params)
            pid = (params or {}).get("prolific_prolific_pid")
            if pid:
                return str(pid).strip()
    except Exception:
        pass
    return None


def compute_dwell(vis_df):
    """
    Compute per-(session, post_id) dwell time in milliseconds.
    vis_df must have columns: session_id, post_id, in_view (bool), time (numeric ms).
    Returns DataFrame with columns: session_id, post_id, dwell_ms.
    """
    rows = []
    for session_id, grp in vis_df.groupby("session_id"):
        grp = grp.sort_values("time")
        for post_id, pg in grp.groupby("post_id"):
            pg = pg.sort_values("time").reset_index(drop=True)
            enters = pg[pg["in_view"] == True]["time"].tolist()
            exits  = pg[pg["in_view"] == False]["time"].tolist()
            dwell_ms = 0.0
            ei = 0
            for enter_t in enters:
                while ei < len(exits) and exits[ei] <= enter_t:
                    ei += 1
                if ei < len(exits):
                    dwell_ms += exits[ei] - enter_t
                    ei += 1
            rows.append({"session_id": session_id, "post_id": post_id,
                         "dwell_ms": dwell_ms})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Load and normalise wave 1 (df_visibility.csv)
# ---------------------------------------------------------------------------
print("Loading wave 1 data (df_visibility.csv)...")
raw_vis = pd.read_csv(
    os.path.join(DATA_DIR, "df_visibility.csv"),
    sep="\t", on_bad_lines="skip", low_memory=False,
)
print(f"  Raw shape: {raw_vis.shape}")

raw_vis["sort_by"] = raw_vis["$feature_flag_payloads"].apply(parse_sort_by_ffp)
raw_vis["prolific_pid"] = [
    extract_pid_from_pp(pp) or (str(d).strip() if pd.notna(d) and str(d).strip() else None)
    for pp, d in zip(raw_vis["person_properties"],
                     raw_vis.get("prolific_prolific_pid", pd.Series([None]*len(raw_vis))))
]
raw_vis["time"] = pd.to_numeric(raw_vis["time"], errors="coerce")
raw_vis["in_view"] = (
    raw_vis["in_view"].astype(str).str.strip().str.lower()
    .map({"true": True, "false": False, "1": True, "0": False})
)

w1_vis = raw_vis[raw_vis["event"] == "usm-post-visibility"].copy() if "event" in raw_vis.columns else raw_vis.copy()
# scroll_direction already a column in w1
w1_sessions = set(w1_vis["session_id"].dropna().unique())
print(f"  Wave 1 sessions: {len(w1_sessions)}")


# ---------------------------------------------------------------------------
# Load and normalise wave 2 (testdata.csv — new sessions only)
# ---------------------------------------------------------------------------
print("\nLoading wave 2 data (testdata.csv)...")
raw_test = pd.read_csv(
    os.path.join(DATA_DIR, "testdata.csv"),
    sep="\t", on_bad_lines="skip", low_memory=False,
)
print(f"  Raw shape: {raw_test.shape}")

# Keep only sessions not already in wave 1
raw_test_new = raw_test[~raw_test["session_id"].isin(w1_sessions)].copy()
print(f"  New sessions (not in wave 1): {raw_test_new['session_id'].nunique()}")

# Parse properties JSON for each row
print("  Parsing properties JSON...")
test_props = raw_test_new["properties"].apply(
    lambda s: ast.literal_eval(str(s)) if pd.notna(s) else {}
)

raw_test_new["sort_by"]        = [p.get("$feature_flag_payloads", {}) for p in test_props]
# Re-run proper parse
raw_test_new["sort_by"]        = raw_test_new["properties"].apply(parse_sort_by_props)
raw_test_new["post_id"]        = [p.get("post_id") for p in test_props]
raw_test_new["in_view"]        = [p.get("in_view") for p in test_props]
raw_test_new["time"]           = pd.to_numeric(
    [p.get("time") for p in test_props], errors="coerce"
)
raw_test_new["scroll_direction"] = [p.get("scroll_direction") for p in test_props]
raw_test_new["prolific_pid"]   = [extract_pid_from_pp(pp) for pp in raw_test_new["person_properties"]]

w2_vis = raw_test_new[
    (raw_test_new["event"] == "usm-post-visibility") &
    raw_test_new["post_id"].notna() &
    raw_test_new["in_view"].notna()
].copy()
w2_sessions = set(w2_vis["session_id"].dropna().unique())
print(f"  Wave 2 visibility sessions: {len(w2_sessions)}")

# Session-level sort_by for wave 2 (use all event types, not just visibility)
w2_all_vis_events = raw_test_new[raw_test_new["event"] == "usm-post-visibility"].copy()
w2_all_events = raw_test_new.copy()
w2_sess_sort = (
    w2_all_events.groupby("session_id")["sort_by"]
    .agg(lambda x: x.dropna().mode().iloc[0] if x.notna().any() else None)
)
print(f"  Wave 2 sessions with known sort_by: {w2_sess_sort.notna().sum()} / {len(w2_sess_sort)}")
print(f"  Wave 2 sort_by dist: {w2_sess_sort.value_counts(dropna=False).to_dict()}")


# ---------------------------------------------------------------------------
# Step 1: Session-level condition and PID maps
# ---------------------------------------------------------------------------
print("\nBuilding session-level metadata maps...")

# Wave 1
w1_sess_sort = (
    w1_vis.groupby("session_id")["sort_by"]
    .agg(lambda x: x.mode().iloc[0] if x.notna().any() else None)
)
w1_sess_pid = w1_vis.groupby("session_id")["prolific_pid"].first()

# Wave 2
w2_sess_pid = w2_vis.groupby("session_id")["prolific_pid"].first()

# Combined maps: concat and keep first occurrence per session_id (wave 1 takes precedence)
sess_sort = pd.concat([w1_sess_sort, w2_sess_sort])
sess_sort = sess_sort[~sess_sort.index.duplicated(keep="first")]
sess_pid  = pd.concat([w1_sess_pid,  w2_sess_pid])
sess_pid  = sess_pid[~sess_pid.index.duplicated(keep="first")]

print(f"  Total sessions with sort_by: {sess_sort.notna().sum()} / {len(sess_sort)}")


# ---------------------------------------------------------------------------
# Step 2: Dwell time
# ---------------------------------------------------------------------------
print("\nComputing dwell times...")

print("  Wave 1...")
dwell1 = compute_dwell(w1_vis[["session_id", "post_id", "in_view", "time"]])

print("  Wave 2...")
dwell2 = compute_dwell(w2_vis[["session_id", "post_id", "in_view", "time"]])

dwell_df = pd.concat([dwell1, dwell2], ignore_index=True)
dwell_df["dwell_s"] = dwell_df["dwell_ms"] / 1000.0
print(f"  Combined dwell rows: {len(dwell_df)}")
print(f"  Zero-dwell: {(dwell_df['dwell_s']==0).sum()} ({100*(dwell_df['dwell_s']==0).mean():.1f}%)")


# ---------------------------------------------------------------------------
# Step 3: Infer displayed feed position
# ---------------------------------------------------------------------------
print("\nInferring feed positions...")

combined_vis = pd.concat([
    w1_vis[["session_id", "post_id", "in_view", "time"]],
    w2_vis[["session_id", "post_id", "in_view", "time"]],
], ignore_index=True)

first_appear = (
    combined_vis[combined_vis["in_view"] == True]
    .groupby(["session_id", "post_id"])["time"]
    .min()
    .reset_index()
    .rename(columns={"time": "first_appear_time"})
)
first_appear["position"] = (
    first_appear.groupby("session_id")["first_appear_time"]
    .rank(method="first")
    .astype(int)
)

dwell_df = dwell_df.merge(
    first_appear[["session_id", "post_id", "position"]],
    on=["session_id", "post_id"],
    how="left",
)
print(f"  Posts with position: {dwell_df['position'].notna().sum()} / {len(dwell_df)}")


# ---------------------------------------------------------------------------
# Step 4: Attach metadata; exclude first/last position; cap dwell
# ---------------------------------------------------------------------------
print("\nAttaching metadata and applying exclusions...")

dwell_df["sort_by"]     = dwell_df["session_id"].map(sess_sort)
dwell_df["prolific_pid"] = dwell_df["session_id"].map(sess_pid)

max_pos_per_sess = dwell_df.groupby("session_id")["position"].max()
dwell_df["max_pos_in_session"] = dwell_df["session_id"].map(max_pos_per_sess)

# Exclude test sessions (max_position > 50)
test_sessions_excl = set(max_pos_per_sess[max_pos_per_sess > 50].index)
print(f"  Test sessions excluded (max_pos > 50): {len(test_sessions_excl)}")
dwell_df = dwell_df[~dwell_df["session_id"].isin(test_sessions_excl)].copy()

# Exclude first/last position per session (pre-reg)
n_before = len(dwell_df)
dwell_df = dwell_df[
    (dwell_df["position"] > 1) &
    (dwell_df["position"] < dwell_df["max_pos_in_session"])
].copy()
dwell_df.drop(columns=["max_pos_in_session"], inplace=True)
print(f"  First/last excluded: {n_before - len(dwell_df)} rows removed")

# 120s dwell cap (pre-reg; p99 = 31.5s; removes idle-screen artefacts)
dwell_df["dwell_s"] = dwell_df["dwell_s"].clip(upper=120.0)
print(f"  Rows remaining: {len(dwell_df)}")


# ---------------------------------------------------------------------------
# Step 5: Wave assignment using calendar timestamps (not elapsed ms)
# ---------------------------------------------------------------------------
print("\nAssigning waves...")

# Use actual calendar timestamps from original files.
# df_visibility has a 'timestamp' column; testdata also has 'timestamp'.
# Sessions from df_visibility are wave 1 candidates; new testdata sessions
# are wave 2 candidates. For participants with sessions in both sources,
# df_visibility session is wave 1 and testdata session is wave 2 by definition.
# For participants appearing in only one source, we use calendar timestamp ordering.

raw_vis["_timestamp"] = pd.to_datetime(raw_vis["timestamp"], errors="coerce")
w2_all_events["_timestamp"] = pd.to_datetime(w2_all_events["timestamp"], errors="coerce")

w1_cal_ts = raw_vis.groupby("session_id")["_timestamp"].min()
w2_cal_ts = w2_all_events.groupby("session_id")["_timestamp"].min()
all_cal_ts = pd.concat([w1_cal_ts, w2_cal_ts])
all_cal_ts = all_cal_ts[~all_cal_ts.index.duplicated(keep="first")]

dwell_df["cal_timestamp"] = dwell_df["session_id"].map(all_cal_ts)

def assign_wave(grp):
    grp = grp.sort_values("cal_timestamp").copy()
    grp["wave"] = range(1, len(grp) + 1)
    return grp

pid_sessions_for_wave = (
    dwell_df[["session_id", "prolific_pid", "cal_timestamp"]]
    .drop_duplicates("session_id")
    .dropna(subset=["prolific_pid"])
    .copy()
)

if len(pid_sessions_for_wave) > 0:
    waved = pid_sessions_for_wave.groupby("prolific_pid", group_keys=False).apply(
        assign_wave, include_groups=False
    )
    waved["session_id"] = pid_sessions_for_wave["session_id"].values
    dwell_df = dwell_df.merge(
        waved.reset_index()[["session_id", "wave"]],
        on="session_id", how="left"
    )
else:
    dwell_df["wave"] = np.nan

dwell_df.drop(columns=["cal_timestamp"], inplace=True)

wave_dist = dwell_df.drop_duplicates("session_id")["wave"].value_counts(dropna=False).to_dict()
print(f"  Wave distribution (sessions): {wave_dist}")
n_cross = (
    dwell_df.drop_duplicates("session_id")
    .dropna(subset=["prolific_pid"])
    .groupby("prolific_pid")["session_id"].count()
    >= 2
).sum()
print(f"  Participants with 2 sessions: {n_cross}")


# ---------------------------------------------------------------------------
# Step 6: Session summary table
# ---------------------------------------------------------------------------
print("\nBuilding session summary...")

# Scroll stats from combined raw data
combined_for_scroll = pd.concat([
    raw_vis[["session_id", "scroll_direction"]],
    w2_all_events[["session_id", "scroll_direction"]],
], ignore_index=True)
scroll_dir_str = combined_for_scroll["scroll_direction"].astype(str)
is_up   = scroll_dir_str.str.contains("'vertical': 'up'",   regex=False)
is_down = scroll_dir_str.str.contains("'vertical': 'down'", regex=False)

scroll_stats = (
    combined_for_scroll.assign(is_up=is_up, is_down=is_down)
    .groupby("session_id")
    .agg(n_upscrolls=("is_up", "sum"), n_downscrolls=("is_down", "sum"))
    .reset_index()
)

dwell_sess = dwell_df.groupby("session_id").agg(
    total_dwell_s=("dwell_s", "sum"),
    n_posts_viewed=("post_id", "nunique"),
    max_position=("position", "max"),
    mean_dwell_s=("dwell_s", "mean"),
).reset_index()

sess_df = dwell_sess.merge(scroll_stats, on="session_id", how="left")
sess_df["sort_by"]       = sess_df["session_id"].map(sess_sort)
sess_df["prolific_pid"]  = sess_df["session_id"].map(sess_pid)
sess_df["cal_timestamp"] = sess_df["session_id"].map(all_cal_ts)

# Assign wave to session table using same logic
pid_sess_for_wave2 = (
    sess_df[["session_id", "prolific_pid", "cal_timestamp"]]
    .dropna(subset=["prolific_pid"])
    .copy()
)
if len(pid_sess_for_wave2) > 0:
    waved2 = pid_sess_for_wave2.groupby("prolific_pid", group_keys=False).apply(
        assign_wave, include_groups=False
    )
    waved2["session_id"] = pid_sess_for_wave2["session_id"].values
    sess_df = sess_df.merge(
        waved2.reset_index()[["session_id", "wave"]],
        on="session_id", how="left"
    )
else:
    sess_df["wave"] = np.nan

sess_df.drop(columns=["cal_timestamp"], inplace=True)

print(f"  Session table: {sess_df.shape}")
print(f"  Wave dist: {sess_df['wave'].value_counts(dropna=False).to_dict()}")
print(f"  Condition dist: {sess_df['sort_by'].value_counts(dropna=False).to_dict()}")


# ---------------------------------------------------------------------------
# Step 7: Clean survey
# ---------------------------------------------------------------------------
print("\nCleaning survey data...")

resp = pd.read_csv(
    os.path.join(DATA_DIR,
                 "responses-m3hXE7wO-01KMFVN41SJ97BN40H2PQE9S4T-PD4DAII3F4BT5NAWNCMY0VRM.csv")
)

survey_col_map = {
    "What is your gender?": "gender",
    "When were you born?": "birth_year",
    "What is your country of residence?": "country",
    "What is the highest level of education you have completed?": "education",
    "What racial or ethnic group best describes you": "race_ethnicity",
    "Which of the following best describes your current employment status": "employment",
    "Generally speaking, do you think of yourself as a ...?": "party_id",
    "Would you call yourself a strong Democrat or a not very strong Democrat?": "dem_strength",
    "Would you call yourself a strong Republican or a not very strong Republican?": "rep_strength",
    "Do you think of yourself as closer to the Democratic or the Republican Party?": "party_lean",
    "In general, how would you describe your own political viewpoint?": "political_ideology",
    "How often do you use Facebook?": "fb_use_freq",
    "How often do you make/share posts on Facebook?": "fb_post_freq",
    "How often do you comment/reply to people's posts on Facebook ": "fb_comment_freq",
    "How often do you like people's Facebook posts? ": "fb_like_freq",
    "How important is it for you to always share accurate information?": "accuracy_importance",
    "Do you usually open an external link and read the source before re-posting?": "check_before_repost",
    "prolific_prolific_pid": "prolific_pid",
    "session_id": "survey_session_id",
    "Start Date (UTC)": "survey_start",
    "Submit Date (UTC)": "survey_submit",
    "Ending": "survey_ending",
}
resp_clean = resp.rename(
    columns={k: v for k, v in survey_col_map.items() if k in resp.columns}
)
consent_col = resp_clean.columns[1]
resp_clean = resp_clean.rename(columns={consent_col: "consent"})
print(f"  Survey shape: {resp_clean.shape}, unique PIDs: {resp_clean['prolific_pid'].nunique() if 'prolific_pid' in resp_clean.columns else 'N/A'}")


# ---------------------------------------------------------------------------
# Save outputs
# ---------------------------------------------------------------------------
print("\nSaving outputs...")

dwell_df.to_csv(os.path.join(OUT_DIR, "wrangled_dwell.csv"), index=False)
print(f"  wrangled_dwell.csv: {dwell_df.shape}")

sess_df.to_csv(os.path.join(OUT_DIR, "wrangled_sessions.csv"), index=False)
print(f"  wrangled_sessions.csv: {sess_df.shape}")

resp_clean.to_csv(os.path.join(OUT_DIR, "wrangled_survey.csv"), index=False)
print(f"  wrangled_survey.csv: {resp_clean.shape}")

print("\nWrangling complete.")
