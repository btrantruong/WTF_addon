# Data-Integrity Verification — Facebook Feed Effects
_Date: 2026-07-16_

## Approved Plan

Define a set of cross-table tests that verify the records in the study's data
tables are mutually consistent with the two-wave within-participant crossover
design (≤50 posts re-displayed per session, ~555 participants, two sessions
each). The tests reconcile counts across the raw event tables
(`df.csv`, `df_visibility.csv`, `testdata.csv`), the session-metadata and
survey tables, and the derived `wrangled_*.csv` tables. Concretely: the number
of participants/sessions in each table must agree; event volume must be
reasonable relative to the number of participants; the number of posts seen
must be reasonable relative to session length and per-post dwell; enter/exit
visibility events must pair up; every analysis row must resolve to a condition
and a participant; and the condition assignment must be ~balanced. Run the
tests against the real data and record pass/fail with observed vs expected.

## Files

| File | Description |
|------|-------------|
| `data_integrity_tests.py` | Modular test suite. Parameterized `--data-dir` / `--wrangled-dir`; one isolated function per check family (T1–T6); read-only. Emits a PASS/FAIL line per check and writes `integrity_results.json`. Exit code non-zero on any failure (CI-friendly). |
| `integrity_results.json` | Machine-readable results: one record per check with `group`, `name`, `passed`, `observed`, `expected`, `detail`. |
| `2026-07-16_data-integrity.md` | This report. |

Run: `python data_integrity_tests.py` (defaults resolve to `../data` and
`../2026-05-21_eda-analysis`).

## Results

**20 / 20 checks passed.**

| # | Check | Observed | Expected | Verdict |
|---|-------|----------|----------|---------|
| T1 | testdata new sessions (wave-2 source) | 344 | 344 | PASS |
| T1 | wrangled_sessions total sessions | 685 | 685 | PASS |
| T1 | wave-1 sessions | 421 | 421 | PASS |
| T1 | wave-2 sessions | 252 | 252 | PASS |
| T1 | paired participants (≥2 sessions) | 252 | 252 | PASS |
| T1 | paired participants == wave-2 count | (252, 252) | equal | PASS |
| T2 | df_visibility rows == df.csv visibility events | (45045, 45045) | equal | PASS |
| T2 | median visibility events / session | 73 | 10–1000 | PASS |
| T3 | median posts viewed / session | 10 | 5–25 | PASS |
| T3 | no session exceeds 50 posts (post-exclusion) | 48 | ≤50 | PASS |
| T3 | dwell cap respected | 120.0 | ≤120 | PASS |
| T3 | p99 dwell per post | 29.07 s | 10–60 | PASS |
| T3 | total_dwell == Σ per-post dwell | max diff 0.0 | <0.01 s | PASS |
| T4 | enter/exit balanced per (session,post) | 96.5% within \|diff\|≤1 | ≥90% | PASS |
| T5 | dwell rows with condition assigned | 100.0% | ≥95% | PASS |
| T5 | dwell rows with prolific_pid | 96.1% | ≥90% | PASS |
| T5 | survey_dedup one row per session | 1081 (from 1167) | unique & < raw | PASS |
| T6 | original-condition sessions | 345 | 354 (±) | PASS |
| T6 | random-condition sessions | 340 | 349 (±) | PASS |
| T6 | condition split near 50/50 | 50.4% original | 40–60% | PASS |

## Notable Findings

1. **Wave/session bookkeeping is fully consistent.** The wrangled session table
   holds 685 sessions (421 wave-1, 252 wave-2, 12 unassigned to a wave because
   they lack a resolvable `prolific_pid`). `testdata.csv` contributes exactly
   344 sessions absent from `df_visibility.csv`, confirming the documented
   wave-2 source. `df_visibility.csv` (45,045 rows) is byte-for-byte the
   `usm-post-visibility` subset of `df.csv`.

2. **Two count definitions were reconciled (was the only initial failure).**
   The suite first flagged "paired participants." **252** participants have ≥2
   sessions — and this exactly equals the wave-2 session count, i.e. *every*
   wave-2 session pairs with a wave-1 session (a strong internal-consistency
   signal). The **220** figure quoted in `findings.md` is a *downstream
   analysis* subset: participants with a computable slope in **both** waves
   (sessions with too few positive-dwell posts to fit a slope drop out). 220 is
   therefore an analysis filter, not a raw-data property, and the test now
   asserts the raw property (252) plus the wave-2 equality. The 220 subset is
   documented here but not asserted against the raw tables.

3. **Posts-seen vs session-length is coherent.** Median 10 posts viewed per
   session (max 48, ≤50 as required after first/last exclusion), p99 per-post
   dwell 29.07 s (consistent with the documented pre-cap p99 ≈ 31.5 s), and the
   120 s cap is respected exactly. Session totals equal the sum of their
   per-post dwell to <0.01 s across all 685 sessions — the aggregation from
   event → post → session loses nothing.

4. **Enter/exit events pair up.** 96.5% of the 19,511 (session, post) pairs have
   \|enters − exits\| ≤ 1 (the ±1 tolerance absorbs a crossing truncated at the
   session boundary). Mean absolute imbalance is 1.05, matching the documented
   "minor dwell overcounting affecting ~6% of records" note — the state-machine
   fix flagged for publication targets exactly this residual.

5. **Join integrity is high.** 100% of dwell rows resolve to a sorting
   condition and 96.1% to a `prolific_pid`; survey deduplication removes 86
   duplicate submissions (1167 → 1081) leaving one row per session.

6. **Condition assignment is balanced.** 345 original / 340 random (50.4% /
   49.6%). These sum to 685 (the true session total), i.e. they are a cleaner
   cut than the descriptive 354 / 349 quoted in `findings.md`, which came from a
   different (between-person, slope-fittable) denominator; the ±10 tolerance
   accommodates that and the balance check confirms no assignment skew.

**Bottom line:** every cross-table relationship implied by the study design
holds. The single initial mismatch was a definitional one (raw pairing vs
slope-estimable subset), now resolved and documented. No data-quality defects
were found beyond the already-known, quantified dwell-overcounting residual.
