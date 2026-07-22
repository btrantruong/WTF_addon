## Project Overview

**Facebook Feed Effects** — a two-wave within-participant browser add-on experiment (N≈555 Prolific adults) testing how Facebook's feed-sorting algorithm affects attention allocation. Participants installed a browser add-on that collected their first 50 feed posts, then re-displayed those same posts under two conditions (original vs. randomised sorting) across two sessions ≈3 days apart. Dwell time and hypothetical engagement were recorded.

Conducted in collaboration with WhoTargetsMe (client_id: `berlin`). Pre-registered at AsPredicted: https://aspredicted.org/mpf3-mg22.pdf (ID: 185233, registered 08/02/2024). Published extended abstract at IC²S² 2025.

_Last updated: 2026-05-20_

---

## Research Questions

### Pre-registered (confirmatory)

**H1 (main):** Randomising feed sorting causes faster attention decay — dwell time decreases more steeply over feed positions in the randomised condition compared to the original Facebook sorting.

- **DV:** Slope of dwell time over feed position (linear fit, original units = seconds/position)
- **IV:** Sorting condition (original vs. random), within-participant crossover
- **Pre-registered model:** `attention_decay ~ condition + (1 | participant)`
- **Estimand:** Average marginal contrast in slope between conditions

**Exclusion rules (pre-registered):**
- Participants who did not finish the full experiment are excluded from confirmatory analysis but kept for descriptive analysis
- Participants with no feed scrolling at all (stuck at position 1 or jumped immediately to bottom) are excluded
- First and last post may need to be excluded due to technical artefacts (immediate exit on first post; last post lingers after session end)

### Secondary / exploratory

- Shape of the decay curve: does dwell time follow a linear, exponential, or wave-like function of position?
- Interactions between attention decay effects and engagement metrics (hypothetical likes/shares/comments) and content properties (age, engagement count)
- Whether Facebook's algorithm selects content with attention-sustaining properties beyond mere ordering

---

## Data Inventory

All files in `data/` are **tab-separated** (`.csv` extension is misleading). Load with `sep='\t'`.

| File | Rows | Cols | Description |
|------|------|------|-------------|
| `df.csv` | 48,075 | 17 | Master event log — all event types combined |
| `df_visibility.csv` | 45,045 | 78 | Post-visibility events only (`usm-post-visibility`) — **primary analysis data** |
| `df_ordering.csv` | 613 | 76 | Feed ordering events (`usm-injected-content:berlin`) — maps sessions to sorted/unsorted post ID lists |
| `df_engagement.csv` | 53 | ~40 | Engagement events (`usm-engagment-post-engagement`) — hypothetical likes/shares |
| `data_flat.csv` | 225 | 68 | Flattened version of ordering events with one row per `usm-all-posts-meta` event |
| `sorted.csv` | 225 | 2 | Extracted `sortedIds` column only |
| `unsorted.csv` | 225 | 2 | Extracted `unsortedIds` column only |
| `testdata.csv` | 78,230 | 17 | Broader test/pilot dataset (same schema as `df.csv`) |
| `df_onesession.csv` | 0 | 17 | Empty — likely a single-session test stub |
| `responses-*.csv` | 1,167 | 36 | Typeform survey responses — demographics, political leaning, Facebook usage habits |

### Event types in `df.csv`

| Event | Count | Meaning |
|-------|-------|---------|
| `usm-post-visibility` | 45,045 | Post entered/left viewport; carries `post_id`, `in_view`, `time` |
| `getClientConfiguration` | 780 | Add-on config fetch |
| `usm-organic-post-engagement` | 758 | Engagement on organic posts (like/share/comment) |
| `usm-all-posts-meta` | 615 | Summary metadata per session (includes `sortedIds`, `unsortedIds`, `sortMethod`) |
| `usm-injected-content:berlin` | 612 | Feed injection event (same as `df_ordering.csv`) |
| `usm-organic-post-content` | 63 | Post content metadata |
| `usm-engagment-post-engagement` | 53 | Engagement event (alt spelling) |
| `usm-sponsored-posts-engagement` | 36 | Engagement on sponsored posts |
| Others | <30 each | Reactions, headers, call-to-action, etc. |

### Key columns per file

**`df_visibility.csv`** (primary analysis file):
- `post_id` — unique post identifier (UUID)
- `in_view` — `True`/`False` (post entered or left viewport)
- `time` — timestamp in milliseconds (cumulative from session start)
- `scroll_direction` — up/down
- `session_id` — participant × wave identifier
- `group` — condition group
- `treatment` — treatment assignment (original/random sort)

**`df_ordering.csv` / `data_flat.csv`**:
- `sortedIds` — ordered list of 50 post UUIDs (Facebook's original sort or randomised)
- `unsortedIds` — the complementary ordering
- `sortMethod` — `'original'` or `'random'`
- `session_id`, `prolific_prolific_pid`, `prolific_session_id`

**`responses-*.csv`**:
- Demographics: gender, birth year, country, education, race/ethnicity, employment
- Politics: party ID (Dem/Rep scale), political ideology, proximity to party
- Facebook habits: frequency of use, posting, commenting, liking
- Prolific IDs: `prolific_prolific_pid`, `prolific_session_id`, `prolific_study_id`
- Study metadata: `client_id`, `session_id`, `formid`

---

## Scripts

| File | Location | Status | Description |
|------|----------|--------|-------------|
| `check_data.R` | project root | Exploratory / prototype | Loads TSV files, parses JSON properties, loops through sessions to compute dwell time per position and plots position × time. Key logic: filter `in_view == True`, compute pairwise timestamp differences, map post_id → position via `sortedIds`. |
| `extract_pdfs.py` | `report/articles/` | Done | Extracts text from PDFs using PyPDF2 → writes `.txt` files (already run). |
| `main.py` | project root | Stub | Placeholder `Hello from wtm-addon!` only. |

---

## Key Decisions Made

- **Condition parsing**: `$feature_flag_payloads` (ast.literal_eval → json.loads) used rather than sparse `treatment` column. Provides 100% coverage.
- **Prolific PID extraction**: Parsed from `person_properties` JSON dict (embedded `prolificParams.prolific_prolific_pid`). Direct `prolific_prolific_pid` column only covers 6.7% of rows.
- **Position inference**: Temporal order of first `in_view=True` event per (session, post) used as proxy for displayed feed position. `sortedIds` lists only exist for 15 pilot sessions in `data_flat.csv`; absent from main dataset. Valid for top-to-bottom scrolling; adds noise for any backscrolling.
- **Dwell time computation**: Sum of (exit_time - enter_time) for all enter/exit cycles per (session, post). Enter/exit pairs matched chronologically.
- **Dwell cap**: 120s per post. p99 = 31.5s; protects against idle-screen artefacts.
- **Test session exclusion**: 11 sessions with max_position > 50 removed across both waves.
- **Survey linkage**: PostHog `session_id` == `survey_session_id` in the Typeform export. Provides 100% linkage. Direct PID column only covers 4.3% of survey rows.
- **Wave 2 source**: `testdata.csv` (78,230 rows) contains 344 sessions not in `df_visibility.csv`. Of these, 297 have visibility events and 220 participants have complete paired slope estimates. Properties packed in a single JSON column rather than flat columns; condition extracted via same `$feature_flag_payloads['treatment_berlin']` key.

## Analysis Results (2026-05-22, updated)

Full outputs in `2026-05-21_eda-analysis/`. See [findings.md](2026-05-21_eda-analysis/findings.md).

**685 sessions total** (421 wave 1, 252 wave 2). **220 participants with paired crossover sessions**. Pre-registered within-person analysis now executable.

| Hypothesis | Outcome | p-value | Note |
|-----------|---------|---------|------|
| H1 pre-reg: original sort → slower attention decay (linear slope) | **Null** | 0.624 | Paired within-person LME, n=220 participants |
| H1b re-spec: original sort → lower exponential λ | **Null** | 0.703 | log(λ) LME, n=144 pairs; between-person spuriously p=0.024 |
| H2: exponential decay fits better than linear | **Supported** | AIC −52 vs +63 (orig) | Best fit = exponential for both conditions; ΔAIC=115 |
| H3: original → more backscrolling | **Null** | 0.77 | ~22 median upscrolls/session each |
| H4: original → deeper feed exploration | **Null** | 0.57 | Both: median 11 posts viewed |
| H5: original → longer total dwell | **Null** | 0.17 | Original ~78s, random ~73s |
| H6: original → stronger primacy effect | **Null** | 0.61 | ~60% dwell in top-5 for both |
| H7: wave/order effects | **Null** | 0.12–0.94 | No fatigue/practice effects between waves |
| H8: FB use moderates sorting effect | **Null** | 0.96 | R² = 0.003 |

## Critical Data Quality Notes

- **Dwell algorithm**: minor overcounting (94% sessions unaffected). Fix: use state-machine (ignore repeated same-state events). r=0.98 with correct version — results unchanged.
- **Position inference**: high quality (Spearman r=0.989 vs ground truth in pilot). Only adjacent positions at initial viewport may be swapped.
- **Slope metric is misspecified**: decay is exponential, not linear (H2, ΔAIC=115). Linear slope conflates decay rate with scroll depth. Should use exponential rate parameter λ instead.
- **H1 null is a true null**: within-person design with 220 pairs yields β = −0.143, p = 0.624. Random intercept SD = 0.778 confirms individual differences are real but condition effect is negligible.
- **Survey duplicates**: 60 sessions have 2–5 survey responses. Deduplicate before H8.

## Next Steps (for publication)

All code tasks complete. Remaining items are one correctness fix and two writing decisions:

1. **Fix dwell algorithm** — state-machine version in `wrangle.py` step 3 (r=0.98, no result changes).
2. **Report log(λ) as primary H1 metric** — both slope (p=0.624) and λ (p=0.703) are null; λ is more defensible given H2. Report both in the paper.
3. **Report between-person λ divergence** (p=0.024 vs p=0.703 within-person) as a methodological illustration of why the crossover design was needed.

_Last updated: 2026-05-24_
