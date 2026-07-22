
# Data schema - relationship 
_Date: 2026-07-16_

## Files 

All files in `data/` are **tab-separated** (`.csv` extension is misleading). Load with `sep='\t'`.

| File | Rows | Cols | Description | Key columns |
|------|------|------|-------------|------------- |
| `df.csv` | 48,075 | 17 | Master event log — all event types combined ||
| `df_visibility.csv` | 45,045 | 78 | Post-visibility events only (`usm-post-visibility`) — **primary analysis data** | - `post_id` — unique post identifier (UUID)
- `in_view` — `True`/`False` (post entered or left viewport)
- `time` — timestamp in milliseconds (cumulative from session start)
- `scroll_direction` — up/down
- `session_id` — participant × wave identifier
- `group` — condition group
- `treatment` — treatment assignment (original/random sort)|
| `df_ordering.csv` | 613 | 76 | Feed ordering events (`usm-injected-content:berlin`) — maps sessions to sorted/unsorted post ID lists ||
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

## File provenance: `df_visibility.csv` ⊂ `df.csv` ⊂ `testdata.csv`

These three event tables are **not three separate datasets** — they are three
**nested slices of the same PostHog event log**. Verified at the event level
using the unique `uuid` per event (an exact identity check, not just counts):

| Check (by event `uuid`) | Result |
|---|---|
| `df_visibility` events ⊆ `df.csv` | ✅ all 45,045 in `df.csv` (0 outside) |
| `df.csv` events ⊆ `testdata` | ✅ all 48,075 in `testdata` (0 outside) |
| `df_visibility` = the `usm-post-visibility` subset of `df.csv` | ✅ identical uuid sets (0 differences either way) |

So the containment is strict and exact:

```mermaid
flowchart LR
    subgraph T["testdata.csv — full raw project dump"]
      direction LR
      subgraph DF["df.csv — wave-1-window master (all event types)"]
        direction LR
        VIS["df_visibility.csv<br/>usm-post-visibility only"]
      end
    end
    style T fill:#ffe9d6,stroke:#d5762f
    style DF fill:#dbeeff,stroke:#2f79d5
    style VIS fill:#d8f5d0,stroke:#3a9d34
```

### What each layer adds

| File | Rows | Sessions | Event types | Date span | What it is |
|------|------|----------|-------------|-----------|------------|
| `df_visibility.csv` | 45,045 | 416 | `usm-post-visibility` **only** | Aug 20 – Oct 3 2024 | The visibility-only **projection** of `df.csv` (identical uuids). |
| `df.csv` | 48,075 | 447 | **all** (17 types) | Aug 20 – Oct 3 2024 | Master log for the **wave-1 window**: `df_visibility` + 3,030 non-visibility events (engagement, meta, config, reactions…) + **31 extra sessions** that logged only non-visibility events. Same date window as `df_visibility` — **contains no wave 2.** |
| `testdata.csv` | 78,230 | 760 | **all** (19 types) | **Mar 6 – Oct 10 2024** | The **complete raw project dump**: `df.csv` + **wave-2 (Oct 4–10)** + **March pilot** + additional sessions. The only file that contains wave 2. |

### Reading the layers

- **`df_visibility` → `df.csv`:** drop every non-visibility event. Nothing else
  changes; the 45,045 visibility uuids are byte-identical between the two files.
  `df.csv` additionally carries the 31 sessions that produced engagement/meta
  events but no visibility crossing (so they are absent from `df_visibility`).
- **`df.csv` → `testdata`:** `df.csv` is a **wave-1-only** curated export (it
  stops at Oct 3). `testdata` is a later, wider re-pull of the same project that
  also includes the Oct-2024 **wave-2** sessions and 8 March-2024 **pilot**
  sessions. This is why wave 2 is recovered from `testdata` as "sessions not
  already in `df_visibility`" (see the wave-1-vs-wave-2 analysis).

### Practical implications

- Use **`df_visibility.csv`** for wave-1 dwell/position analysis (pre-filtered,
  fastest).
- Use **`df.csv`** when you need wave-1 non-visibility events (engagement, meta,
  ordering) aligned with the same window.
- Use **`testdata.csv`** as the source of truth for **wave 2** and for any
  cross-wave/complete-history question — but remember it also carries pilot and
  abandoned sessions, so filter by date/volume (Wave 1 = Aug–Sep, Wave 2 = Oct;
  drop March + `<10`-event sessions).
- Because the files are nested, **do not sum row counts across them** — that
  double-counts the same events. `testdata` already contains everything in the
  other two.

_Verification: `uuid`-level subset checks and per-file event/session/date
tallies, 2026-07-16 (re-runnable against `data/`)._

---

## Data Schema & Relationships

_Field dictionary + relationship diagram for the tables used in analysis. Verified against the actual files (row counts and columns re-checked on load)._

### Grain hierarchy

The data is a nested event log. From coarse to fine:

```
participant (prolific_pid)
  └─ session  (session_id = participant × wave; PostHog session)
       └─ post (post_id, up to 50 per session)
            └─ visibility event (in_view enter/exit, one row per crossing)
```

- **`prolific_pid`** — the person. A participant contributes up to 2 sessions (wave 1 + wave 2).
- **`session_id`** — the universal join key. One PostHog session = one participant in one wave under one sorting condition. It links raw events, ordering metadata, survey, and every derived table.
- **`post_id`** — UUID of a Facebook post. The same `post_id` appears in a participant's wave-1 and wave-2 sessions (same 50 posts re-displayed), which is what makes the within-post / crossover contrast possible.
- **`person_id` / `distinct_id`** — PostHog's own identity keys (≈1:1 with `session_id` in wave 1). Prefer `prolific_pid` for cross-wave participant linkage; `person_id` is not stable across waves.

**Physical location of each wave:** wave-1 rows live in `df_visibility.csv` (flat columns). Wave-2 rows live in `testdata.csv` as the 344 sessions absent from `df_visibility` — there the event fields (`post_id`, `in_view`, `time`, `scroll_direction`, `$feature_flag_payloads`) are packed inside a single JSON `properties` column and must be parsed out. Both waves are unioned in the wrangling step.

### Field dictionary (analysis-relevant)

**`df_visibility.csv`** — grain: one viewport-crossing event. 45,045 rows, 416 sessions (all wave 1). Event is uniformly `usm-post-visibility`.

| Field | Meaning / role |
|-------|----------------|
| `session_id` | join key (participant × wave) |
| `post_id` | post UUID (join key across waves) |
| `in_view` | `True` = post entered viewport, `False` = left it. Enter/exit pairs → dwell |
| `time` | ms elapsed **from session start** (not wall-clock); used to order events and infer position |
| `scroll_direction` | JSON-ish string; `'vertical': 'up'/'down'` substring → up/down scroll counts |
| `$feature_flag_payloads` | flat column holding `treatment_berlin` JSON → `sort_by` ∈ {original, random} |
| `person_properties` | JSON; `prolificParams.prolific_prolific_pid` → participant id (100% coverage vs <10% for the flat `prolific_prolific_pid` column) |
| `timestamp` | wall-clock; used for wave assignment (earlier session = wave 1) |
| `treatment` | sparse flat condition column — **not used** (see `$feature_flag_payloads` instead) |

**`testdata.csv`** — grain: one event (all types). 78,230 rows, 760 sessions; **344 not in `df_visibility`** = wave-2 source. Same logical fields as above but nested in the `properties` JSON column. Condition key is identical (`$feature_flag_payloads['treatment_berlin']`); a legacy `$feature/should_sort_random` boolean is a fallback.

**`df.csv`** — grain: one event, all types combined. 48,075 rows, 447 sessions. `event` column discriminates types (`usm-post-visibility` 45,045; `usm-all-posts-meta` 615; `usm-injected-content:berlin` 612; engagement/reaction types <800 each). `df_visibility.csv` is exactly the `usm-post-visibility` subset.

**`df_ordering.csv`** — grain: one feed-injection/meta event. 613 rows, 429 sessions. Maps sessions to condition metadata. NOTE: `sortedIds`/`unsortedIds`/`sortMethod` are **not flat columns here** — they live inside JSON and are surfaced in `data_flat.csv`.

**`data_flat.csv` / `sorted.csv` / `unsorted.csv`** — grain: one `usm-all-posts-meta` event. 225 rows. `sortedIds`/`unsortedIds` = ordered 50-post UUID lists; `sortMethod` ∈ {original, random}. Ground-truth ordering exists for ~15 pilot sessions only; used to validate temporal position inference (Spearman r=0.989).

**`df_engagement.csv`** — grain: one hypothetical-engagement event. 53 rows. `session_id`, `post_id`, hypothetical like/share/comment; low volume (secondary analyses only).

**`responses-*.csv`** (Typeform survey) — grain: one survey submission. 1,167 rows. Linked to events by `session_id` == survey `session_id` (100% linkage; direct PID column covers 4.3%). Demographics, politics, Facebook-use frequencies. 60 sessions have 2–5 duplicate submissions → deduplicated to `wrangled_survey_dedup.csv`.

**Derived tables (produced by `0.wrangle.py` + analysis scripts):**

| File | Grain | Key fields |
|------|-------|-----------|
| `wrangled_dwell.csv` | (session_id, post_id) | `dwell_s`, `position`, `sort_by`, `prolific_pid`, `wave` |
| `wrangled_sessions.csv` | session_id | `total_dwell_s`, `n_posts_viewed`, `max_position`, `n_upscrolls`, `n_downscrolls`, `sort_by`, `prolific_pid`, `wave` |
| `wrangled_lambda.csv` | session_id | exponential fit `λ, a, c, R², log_lam` |
| `wrangled_survey.csv` | survey submission | renamed survey columns |
| `wrangled_survey_dedup.csv` | session_id | one survey row per session (earliest submission kept) |

### Relationship diagram

```mermaid
erDiagram
    PARTICIPANT ||--o{ SESSION : "has ≤2 (waves)"
    SESSION ||--o{ VISIBILITY_EVENT : "1—* crossings"
    SESSION ||--o{ POST_DWELL : "1—* posts (≤50)"
    SESSION ||--o| ORDERING_META : "0/1 sortedIds list"
    SESSION ||--o| SURVEY_DEDUP : "1—1 after dedup"
    POST ||--o{ POST_DWELL : "same post, both waves"
    POST_DWELL }o--|| SESSION_SUMMARY : "aggregates to"

    PARTICIPANT {
        string prolific_pid PK
    }
    SESSION {
        string session_id PK
        string prolific_pid FK
        int    wave "1 or 2"
        string sort_by "original|random"
    }
    VISIBILITY_EVENT {
        string session_id FK
        string post_id FK
        bool   in_view "enter/exit"
        float  time_ms "from session start"
    }
    POST_DWELL {
        string session_id FK
        string post_id FK
        float  dwell_s
        int    position
    }
    ORDERING_META {
        string session_id FK
        string sortedIds "50 UUIDs"
        string sortMethod
    }
    SURVEY_DEDUP {
        string session_id FK
        string fb_use_freq
        string party_id
    }
    SESSION_SUMMARY {
        string session_id FK
        float  total_dwell_s
        int    n_posts_viewed
        int    max_position
    }
```

**How to read it:** 
- PK, FK: A Primary Key (PK) is a column or set of columns that uniquely identifies every row within its own table and cannot contain NULL values.  
- A Foreign Key (FK) is a column or set of columns in one table that references the Primary Key of another table to establish a relationship between them
- everything hangs off `session_id`. Raw `VISIBILITY_EVENT` rows (enter/exit crossings) collapse to one `POST_DWELL` row per (session, post), which aggregate to one `SESSION_SUMMARY` row. `sort_by` (condition) comes from the feature-flag payload, not from `ORDERING_META` (which only has ground-truth order for pilot sessions). Survey joins 1—1 per session *after* deduplication. The crossover contrast uses the fact that the same `post_id` set recurs across a participant's two `SESSION`s.

---

## Scripts

| File | Location | Status | Description |
|------|----------|--------|-------------|
| `check_data.R` | project root | Exploratory / prototype | Loads TSV files, parses JSON properties, loops through sessions to compute dwell time per position and plots position × time. Key logic: filter `in_view == True`, compute pairwise timestamp differences, map post_id → position via `sortedIds`. |
| `extract_pdfs.py` | `report/articles/` | Done | Extracts text from PDFs using PyPDF2 → writes `.txt` files (already run). |
| `main.py` | project root | Stub | Placeholder `Hello from wtm-addon!` only. |
| `0.wrangle.py` + `.ipynb` | `2026-05-21_eda-analysis/` | Done | Wrangling pipeline: unions wave 1/2, computes dwell + position, assigns waves, writes `wrangled_*.csv`. Notebook is the executed, step-by-step version (byte-identical outputs). |
| `1.eda.py` + `.ipynb` | `2026-05-21_eda-analysis/` | Done | EDA, missingness, session coverage, dwell/position sanity checks → `eda_report.md` + figures. |
| `2.analyses.py` + `.ipynb` | `2026-05-21_eda-analysis/` | Done | H1–H8 (linear-slope H1) → `analyses_results.md` + figures. |
| `3.analyses_lambda.py` + `.ipynb` | `2026-05-21_eda-analysis/` | Done | H1 re-specification with exponential rate λ → `wrangled_lambda.csv`, `analyses_lambda_results.md`. |
| `analyses_h8_dedup.py` + `.ipynb` | `2026-05-21_eda-analysis/` | Done | Survey deduplication + H8 re-analysis (slope & λ) → `wrangled_survey_dedup.csv`. |
| `data_integrity_tests.py` | `2026-07-16_data-integrity/` | Done | Cross-table integrity suite (T1–T6, 20 checks, all pass). Parameterized data/wrangled dirs; writes `integrity_results.json` + report. See [report](2026-07-16_data-integrity/2026-07-16_data-integrity.md). |

**Notebooks (`.ipynb`)** are executed step-by-step versions of the `.py` scripts (one cell per section, markdown explanations, inline figures). Run order = dependency order: `0.wrangle` → `1.eda` / `2.analyses` → `3.analyses_lambda` → `analyses_h8_dedup`. Execute with the `.venv` kernel; re-running reproduces every wrangled CSV byte-for-byte and the headline stats (H1 slope p=0.624, λ p=0.703, H2 exponential best).


# Data Preprocessing Summary
_Numbers verified against the executed notebooks (`0.wrangle.ipynb`, `3.analyses_lambda.ipynb`, `analyses_h8_dedup.ipynb`)._

This document traces how the raw browser-add-on event logs are transformed into
the analysis-ready tables, what each step does, why, and how the data shape
changes after it.

---

## 1. Inputs and outputs at a glance

| Raw table | Rows in | Sessions | Role |
|---|---|---|---|
| `df_visibility.csv` | 45,045 events | 416 | Wave-1 post-visibility events (flat columns) |
| `testdata.csv` | 78,230 events | 760 | Wave-2 source (event fields packed in a JSON `properties` column) |
| `responses-*.csv` | 1,167 submissions | — | Typeform survey |

| Derived table | Shape out | Grain |
|---|---|---|
| `wrangled_dwell.csv` | 9,985 × 8 | one row per (session, post) after exclusions |
| `wrangled_sessions.csv` | 685 × 10 | one row per session |
| `wrangled_survey.csv` | 1,167 × 36 | one survey submission (renamed cols) |
| `wrangled_lambda.csv` | 522 × 10 | one row per session with a valid exponential fit |
| `wrangled_survey_dedup.csv` | 1,081 × 36 | one survey row per session (earliest kept) |

---

## 2. Unit of analysis

The pipeline produces tables at **four nested grains**. Every analysis picks one
grain as its *observation* and (for the confirmatory tests) a coarser grain as
the *grouping/clustering* level. Getting this right is the whole point of the
crossover design.

```mermaid
flowchart TD
    P["PARTICIPANT · prolific_pid<br/>one person"] --> S["SESSION · session_id<br/>one person × one wave × one condition"]
    S --> PD["POST-IN-SESSION · (session_id, post_id)<br/>one post's dwell + position in that session"]
    PD --> EV["VISIBILITY EVENT<br/>one in_view enter/exit crossing"]
    style P fill:#e6d5ff,stroke:#7a3ad5
    style S fill:#cfe8ff,stroke:#3a7bd5
    style PD fill:#fff4cc,stroke:#d5b83a
    style EV fill:#ffe0cc,stroke:#d57a3a
```

**What each grain captures**

- **Visibility event** — the rawest record: a single moment a post entered
  (`in_view=True`) or left (`False`) the viewport. Not analyzed directly; it is
  the raw material for dwell.
- **Post-in-session `(session_id, post_id)`** (`wrangled_dwell.csv`) — one post
  as it was seen by one participant in one session: its **dwell time** and its
  inferred **feed position**. This is the atom the position-decay curve is built
  from.
- **Session `session_id`** (`wrangled_sessions.csv`) — **the primary unit of
  analysis.** One session = one participant, in one wave, viewing their own 50
  captured posts under **one** sorting condition (original *or* random), with all
  their scroll/dwell behavior for that sitting. The sorting **condition and wave
  are assigned at this level.** Session-level summaries (total dwell, posts
  viewed, max position, back-scrolls) and the per-session decay metrics (linear
  slope, exponential λ) are all one-number-per-session.
- **Participant `prolific_pid`** — one person, contributing up to two sessions
  (one per wave, one per condition — the crossover). This is the **grouping**
  level: the random intercept `(1 | prolific_pid)` in every confirmatory model,
  and the pairing unit for within-person contrasts.

**Which analysis lives at which unit**

| Analysis | Observation unit (one row = …) | Grouping / contrast | Notes |
|---|---|---|---|
| **H1 slope** (pre-reg) | session (one OLS slope per session) | `(1｜participant)`, condition within-person | slope computed from that session's post-in-session rows |
| **H1b λ** | session (one λ per session) | `(1｜participant)`, condition within-person | λ from ≥5 post-in-session rows |
| **H2 curve shape** | position × condition (mean dwell per feed position) | condition (between-curve AIC) | aggregates post-rows across sessions |
| **H3–H6** | session (back-scrolls, depth, total dwell, primacy) | condition (between-session) | pure session-level metrics |
| **H7 wave/order** | session | wave, within paired participants | fatigue/practice check |
| **H8 moderation** | session (slope or λ) × survey moderator | condition × `fb_use_freq` | survey joined 1–1 per session |

**Key consequence:** because condition is a *session*-level property and each
*participant* supplies both conditions, the confirmatory tests compare a
participant against **their own** other-condition session. That is why the
observation unit is the session but the inference unit is effectively the
**participant** — and why the between-person λ result (p = 0.024) and the
within-person one (p = 0.703) diverge.

---

## 3. Pipeline overview

```mermaid
flowchart TD
    A["df_visibility.csv<br/>45,045 events · 416 sessions<br/>(wave 1, flat cols)"]
    B["testdata.csv<br/>78,230 events · 760 sessions<br/>(packed JSON)"]
    S["responses-*.csv<br/>1,167 survey rows"]

    A --> P1["Parse condition + PID,<br/>coerce in_view / time"]
    B --> F["Keep 344 sessions<br/>NOT in wave 1<br/>→ unpack JSON properties"]
    F --> P2["297 sessions have<br/>visibility events"]

    P1 --> M["Session → condition / PID maps<br/>(wave 1 wins on overlap)"]
    P2 --> M

    M --> D["Dwell: pair in_view enter/exit<br/>→ 33,282 (session, post) rows<br/>67.3% zero-dwell"]
    D --> POS["Infer position from first<br/>in_view=True time<br/>12,129 rows get a position"]
    POS --> X["Exclusions + 120s cap:<br/>drop 11 test sessions,<br/>drop first/last position<br/>(−22,319 rows)"]
    X --> DW["wrangled_dwell.csv<br/>9,985 × 8"]

    DW --> W["Assign waves by calendar ts<br/>421 w1 · 252 w2 · 12 n/a"]
    W --> SESS["wrangled_sessions.csv<br/>685 × 10<br/>(345 original · 340 random)"]

    S --> SV["Rename Typeform columns"]
    SV --> SVO["wrangled_survey.csv<br/>1,167 × 36"]

    DW --> LAM["Fit dwell = a·e^(−λ·pos)+c<br/>per session (≥5 posts)<br/>685 → 522 fittable"]
    LAM --> LAMO["wrangled_lambda.csv<br/>522 × 10"]

    SVO --> DEDUP["Keep earliest submission<br/>per session (−86 rows)"]
    DEDUP --> DEDUPO["wrangled_survey_dedup.csv<br/>1,081 × 36"]

    style DW fill:#cfe8ff,stroke:#3a7bd5
    style SESS fill:#cfe8ff,stroke:#3a7bd5
    style LAMO fill:#d8f5d0,stroke:#4a9d3a
    style DEDUPO fill:#d8f5d0,stroke:#4a9d3a
    style SVO fill:#d8f5d0,stroke:#4a9d3a
```

---

## 4. Step-by-step (the wrangle pipeline, `0.wrangle`)

Each row = one processing step; the last column is the observable effect on the data.

| # | Step | What it does | Why | Shape change |
|---|------|--------------|-----|--------------|
| 1 | **Load wave 1** | Read `df_visibility.csv`; parse `sort_by` from `$feature_flag_payloads`, PID from `person_properties`; coerce `in_view`/`time` | Wave-1 events in flat columns | 45,045 rows, 416 sessions; columns added, none dropped |
| 2 | **Load + filter wave 2** | Read `testdata.csv`, keep only the **344** sessions absent from wave 1, unpack JSON `properties` → `post_id`/`in_view`/`time`/condition | Wave 2 has no separate export; it lives in `testdata` in a packed format | 760 → 344 sessions; **297** have visibility events; 335 have a known condition |
| 3 | **Metadata maps** | Build session→condition and session→PID maps (wave 1 precedence) | Keys every later join depends on | 751 / 760 sessions get `sort_by` |
| 4 | **Dwell time** | Pair `in_view` enter/exit chronologically per (session, post), sum durations (ms→s) | Turn the raw event stream into one attention value per post | Events → **33,282** (session, post) rows; **67.3% zero-dwell** (exit with no enter, or never rested) |
| 5 | **Infer position** | Rank posts by time of first `in_view=True` per session | Ground-truth `sortedIds` exists only for pilot sessions; temporal proxy validated r=0.989 | **12,129 / 33,282** rows get a position (rest are zero-dwell/never-entered) |
| 6 | **Exclusions + cap** | Drop 11 test sessions (max pos > 50); drop first & last position per session; clip dwell at 120 s | Pre-registration artefacts (immediate first-post exit, lingering last post); idle-screen protection | **33,282 → 9,985 rows** (−22,319). Biggest cut in the pipeline |
| 7 | **Assign waves** | Order each participant's sessions by calendar timestamp: earlier = wave 1, later = wave 2 | Establishes the within-person crossover pairing | **421** wave-1 · **252** wave-2 · **12** unassigned (no PID); 252 participants have both waves |
| 8 | **Session summary** | Aggregate post-rows → one row per session (total dwell, posts viewed, max position, up/down scrolls, condition, wave) | Session-level DV for H3–H8 | 9,985 → **685** sessions; **345 original / 340 random** |
| 9 | **Clean survey** | Rename Typeform columns to analysis names | Usability; no filtering | 1,167 rows unchanged |

---

## 5. Two downstream transforms

**λ fit (`3.analyses_lambda`)** — re-specifies the H1 outcome.

| Step | Effect |
|------|--------|
| Fit `dwell = a·exp(−λ·position) + c` per session, ≥5 positive-dwell posts required | **685 → 522** sessions fittable (163 too sparse), **0** convergence failures |
| Log-transform λ | λ right-skewed (median 0.165, mean 1.15, SD 2.96) → analysis uses `log(λ + 0.001)` |
| Why | H2 shows decay is exponential, not linear; λ is the correctly-specified decay-rate outcome |

**Survey deduplication (`analyses_h8_dedup`)** — one survey row per session.

| Step | Effect |
|------|--------|
| 60 sessions had 2–5 submissions (69 extra rows; 22 with conflicting `fb_use_freq`) | — |
| Keep the **earliest** submission per session | **1,167 → 1,081** rows (−86); 0 nulls in key moderators |
| Why | The original H8 merge could draw from any duplicate; deterministic dedup fixes it before moderation tests |

---

## 6. Shape-change funnel

How many records survive each major reduction:

```mermaid
flowchart LR
    E["Raw events<br/>45,045 + 78,230"] --> D["Dwell rows<br/>33,282<br/>(events → posts)"]
    D --> C["Clean position-rows<br/>9,985<br/>(−test, −first/last)"]
    C --> SS["Sessions<br/>685"]
    SS --> L["Sessions with λ<br/>522"]

    style E fill:#ffe0cc,stroke:#d57a3a
    style D fill:#ffe9cc,stroke:#d5953a
    style C fill:#fff4cc,stroke:#d5b83a
    style SS fill:#cfe8ff,stroke:#3a7bd5
    style L fill:#d8f5d0,stroke:#4a9d3a
```

The two dominant reductions are **step 4** (events → one row per post) and
**step 6** (dropping test sessions and the first/last position per session).
Everything after that is aggregation (→ sessions) or model-based filtering
(→ λ-fittable sessions), not data loss from cleaning.

---

## 7. Key parameters (all set in `0.wrangle` / λ fit)

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Dwell cap | 120 s | p99 ≈ 31.5 s; guards against idle-screen artefacts |
| Position source | temporal order of first `in_view=True` | ground truth only in pilot; validated Spearman r=0.989 |
| First/last position | excluded | pre-registered technical artefact |
| Test-session rule | max position > 50 → drop | dev/test sessions with impossible feed length |
| λ fit minimum | ≥5 positive-dwell posts | 3-parameter exponential needs enough points |
| Survey dedup rule | earliest submission per session | preserves the genuine pre-resubmission answer |

# Data Definitions
_Last updated: 2026-07-16. Definitions grounded in [2026-05-21_eda-analysis/0.wrangle.py](2026-05-21_eda-analysis/0.wrangle.py); counts verified against the raw files and executed notebooks._

Companion documents: table/field dictionary and ER diagram in [CLAUDE.md](CLAUDE.md) (§ Data Schema & Relationships); step-by-step pipeline in [2026-05-21_eda-analysis/preprocessing_summary.md](2026-05-21_eda-analysis/preprocessing_summary.md).

---

## 1. Wave 1 vs Wave 2 — `df_visibility.csv` vs `testdata.csv`

The two visibility files are **not** "the wave-1 file" and "the wave-2 file." Their real relationship is **curated subset vs raw master log**.

### What each file is

- **`df_visibility.csv` — a curated wave-1 export.** 45,045 rows, **416 sessions**, containing *only* `usm-post-visibility` events, tightly clustered in a single window: **16 sessions in Aug, 400 in Sep 2024**. Clean and single-purpose.
- **`testdata.csv` — the full raw dump of the entire `berlin` PostHog project.** 78,230 rows, **760 sessions**, *all* event types (visibility, engagement, meta, config…), spanning **March 6 → Oct 10 2024**. Despite the name, it is not "test data" — it is *everything*, and it **contains all 416 wave-1 sessions** (0 sessions are unique to `df_visibility`). Formally: `df_visibility ⊂ testdata`.

### What the 344 "new" sessions are

Wave 2 is extracted as "sessions in `testdata` not already in `df_visibility`" (344 sessions). By session-start month:

| Start month | Sessions | Interpretation |
|---|---|---|
| **Oct 2024** | 296 | ✅ genuine wave 2 (~3 weeks after the Sep wave-1 peak, matching the pre-registration) |
| Sep 2024 | 27 | wave-1-window sessions absent from the curated export |
| Aug 2024 | 13 | same |
| **Mar 2024** | 8 | ❌ true pilot, five months before the study |

- **286** of the new-session participants also appear in wave 1 → genuine crossover pairs; only **27** are fresh (single-wave) people.
- **45** of the 344 have `<10` events (abandoned/junk); at least one has a single event.

### Why the split exists (interpretation)

`df_visibility.csv` was most likely an **early intermediate export** — wave 1 only, pre-filtered to visibility events — pulled *before wave 2 ran* and handed to the first analyst. `testdata.csv` is a **later full re-pull** of the whole project once wave 2 existed, given a dev-style name. "Wave 2 lives in `testdata`" is true in spirit; the precise statement is: **`testdata` is the complete log, and wave 2 is its Oct-2024 slice.**

### Does the contamination reach the results?

- The **8 March pilot sessions survive into `wrangled_sessions.csv` (685 rows)**, so they sit in the descriptive/between-person tallies (the `345 original / 340 random` split includes them and 12 total `wave = NaN` sessions).
- But **all 8 have `wave = NaN` and do not pair**, so they **never enter the confirmatory within-person analysis** (which requires a wave label and a partner session). H1/H1b are clean.
- The wave × month crosstab confirms waves track the calendar tightly: wave 1 = Aug/Sep (+19 Oct stragglers), wave 2 = 100% Oct.

### Recommendation

Define waves by **calendar window**, not file membership — it is what the data actually encodes:
- **Wave 1 = Aug–Sep 2024; Wave 2 = Oct 2024**, and explicitly drop the 8 March pilot sessions and the `<10`-event sessions.

Membership-based extraction works only because the curated file happens to be Sep-heavy; the March sessions leaking into descriptive counts are the visible symptom of relying on file membership.

---

## 2. Feed position — definition and measurement

**Definition.** `position` is the **rank order in which a post first became visible** to the participant during a session — an integer `1, 2, 3, …` used as a proxy for the post's displayed slot in the feed (1 = first post reached).

**How it is measured** ([0.wrangle.py:253–264](2026-05-21_eda-analysis/0.wrangle.py#L253-L264)):
1. For each `(session_id, post_id)`, take the timestamp of that post's **first `in_view = True`** event (`first_appear_time = min(time)` over enter events).
2. Within each session, **rank** those first-appearance times ascending (`rank(method="first")`) → integer position.

```mermaid
flowchart LR
    A["all in_view=True events<br/>for a session"] --> B["first-appearance time<br/>per post = min(time)"]
    B --> C["rank ascending<br/>within session"]
    C --> D["position = 1,2,3,…"]
```

**Why temporal rank (not `sortedIds`).** The ground-truth ordered post lists (`sortedIds`) exist only for ~15 pilot sessions (in `data_flat.csv`), not the main dataset. The temporal proxy was validated against that ground truth at **Spearman r = 0.989**.

**Scope and caveats.**
- Only posts with **at least one `in_view = True`** get a position; posts never entered (only exits, or no visibility record) have `position = NaN`.
- Valid for top-to-bottom scrolling. **Backscrolling adds noise**; in practice only adjacent positions near the initial viewport can swap.
- After inference, only **12,129 / 33,282** (session, post) rows carry a position — the rest are zero-dwell/never-entered posts (see §4).

---

## 3. Dwell time — definition and measurement

**Definition.** `dwell_s` is the **total time (seconds) a post spent visible in the viewport** during a session, summed across all times it entered and left view.

**How it is measured** ([0.wrangle.py:98–121](2026-05-21_eda-analysis/0.wrangle.py#L98-L121)):
1. The `time` column is **milliseconds elapsed from session start** (not wall-clock).
2. Within each `(session_id, post_id)`, sort events by `time` and split into enters (`in_view = True`) and exits (`in_view = False`).
3. **Chronologically pair** each enter with the next exit that occurs after it (a pointer walks the exit list, skipping any exit at or before the current enter), and sum `exit − enter` over all matched pairs.
4. Convert ms → s: `dwell_s = dwell_ms / 1000`.

```mermaid
sequenceDiagram
    participant V as Viewport (one post)
    Note over V: events sorted by time
    V->>V: in_view=True  (enter t0)
    V->>V: in_view=False (exit t1)  -> add (t1-t0)
    V->>V: in_view=True  (enter t2)
    V->>V: in_view=False (exit t3)  -> add (t3-t2)
    Note over V: dwell = (t1−t0)+(t3−t2)
```

**Cap.** `dwell_s` is clipped at **120 s** ([0.wrangle.py:300](2026-05-21_eda-analysis/0.wrangle.py#L300)). The 99th percentile is ≈31.5 s (29.07 s in the current wrangled data), so the cap only touches extreme idle-screen artefacts (a post left in a background tab).

**Known limitation.** The chronological pairing slightly **overcounts** when repeated same-state events occur (e.g., two `True`s before a `False`). This affects ~6% of records; a state-machine version correlates at **r = 0.98** and changes no result. Flagged as the one open correctness fix for publication.

---

## 4. Incomplete records — definition, exclusion points, and rationale

"Incomplete" arises at several grains. Each is handled at a specific pipeline step; none is silently ignored.

### 4a. Incomplete *visibility* records (enter/exit not paired)

- **Enter with no exit** — the post was still on screen when the session ended (truncated). Dwell is under-measured or zero.
- **Exit with no enter** — the post's entry was never captured; dwell resolves to **0**.
- **Effect:** **67.3%** of the 33,282 raw (session, post) rows have zero dwell. These are *kept* in `wrangled_dwell` but carry `dwell_s = 0` and usually `position = NaN`, so they naturally drop out of dwell- and position-based analyses. Investigated explicitly in [1.eda.py](2026-05-21_eda-analysis/1.eda.py) § "Zero-dwell investigation."

### 4b. Posts with no inferred position

- Posts never entering view (`in_view = True` absent) get `position = NaN` and are **excluded from every position-based analysis** (H1 slope, H2 curve, λ fit) because there is no x-value to place them on the decay curve.

### 4c. First and last position per session (pre-registered)

- The **first** and **last** inferred position in each session are dropped ([0.wrangle.py:290–296](2026-05-21_eda-analysis/0.wrangle.py#L290-L296)). **Why:** pre-registered technical artefacts — the first post often logs an immediate exit on load, and the last post lingers on screen after the session effectively ends. This removes **22,319** rows (the single largest cut), leaving **9,985**.

### 4d. Sparse sessions (too few points to fit)

- **λ fit:** sessions with **`<5` positive-dwell posts with a position** are skipped ([3.analyses_lambda.py:87–89](2026-05-21_eda-analysis/3.analyses_lambda.py#L87-L89)) — a 3-parameter exponential cannot be estimated from fewer points. **685 → 522** sessions fittable (163 skipped).
- **Linear slope:** sessions with **`<3`** usable points return `slope = NaN` ([2.analyses.py:113–114](2026-05-21_eda-analysis/2.analyses.py#L113-L114)) and drop from the slope models.

### 4e. Test / pilot / out-of-window sessions

- **`max_position > 50`** → dropped as dev/test sessions ([0.wrangle.py:285–288](2026-05-21_eda-analysis/0.wrangle.py#L285-L288)): a real 50-post feed cannot exceed position 50. Removes 11 sessions.
- **March-2024 pilot (8 sessions)** and **`<10`-event sessions (45)** are *not yet* filtered by an explicit rule; they survive into the descriptive `wrangled_sessions` table but fall out of the confirmatory analysis via 4f. Recommended fix in §1: add an explicit date/volume filter.

### 4f. Incomplete *participants* (did not finish the crossover)

- Pre-registration: participants who **did not finish the full experiment** are excluded from confirmatory analysis but **kept for descriptive** analysis. Operationally, the within-person tests require a **wave label and a paired partner session**; sessions with `wave = NaN` (12 sessions, incl. the 8 pilot) or participants with only one usable session **never enter the paired LME**. This is why the confirmatory H1 (`n = 220` slope pairs / `144` λ pairs) is unaffected by the descriptive-level contamination.
- Pre-registration also excludes participants with **no scrolling at all** (stuck at position 1 or jumping straight to the bottom); in this dataset such sessions manifest as sparse/positionless records and are removed by 4b–4d.

### Summary of where each exclusion lives

| Incomplete type | Excluded at | Rows/sessions affected | Why |
|---|---|---|---|
| Unpaired enter/exit (zero dwell) | kept, but `dwell_s=0` / `position=NaN` | 67.3% of 33,282 rows | no valid dwell/position; drop naturally |
| No inferred position | position-based analyses | 21,153 rows lack position | no x-value on decay curve |
| First/last position | `0.wrangle` step 4 | −22,319 rows | pre-registered load/exit artefacts |
| `<5` posts (λ) / `<3` (slope) | λ fit / slope fns | 163 sessions (λ) | cannot estimate the model |
| `max_position > 50` | `0.wrangle` step 4 | 11 sessions | impossible feed length = test session |
| March pilot / `<10` events | *(recommended, not yet coded)* | 8 + 45 sessions | out-of-study / abandoned |
| Unfinished participants (no wave/pair) | confirmatory models | 12 `wave=NaN` sessions | pre-reg: descriptive only |
