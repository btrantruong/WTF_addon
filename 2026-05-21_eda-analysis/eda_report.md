======================================================================
EDA REPORT — Facebook Feed Effects
======================================================================

## 1. Raw File Shapes and Missing Data

df_visibility.csv:   45045 rows × 78 cols
df_ordering.csv:       613 rows × 76 cols
df_engagement.csv:      53 rows × 74 cols
df.csv (master):     48075 rows × 17 cols
survey (responses):   1167 rows × 36 cols
wrangled_dwell:       9985 rows × 8 cols
wrangled_sessions:     685 rows × 10 cols

### Missing data (key columns in df_visibility.csv)
  session_id                          null:      0 (0.0%)
  post_id                             null:      0 (0.0%)
  in_view                             null:      0 (0.0%)
  time                                null:      0 (0.0%)
  $feature_flag_payloads              null:      0 (0.0%)
  prolific_prolific_pid               null:  42026 (93.3%)

## 2. Event Type Distribution (df.csv)

  usm-post-visibility                            45045
  getClientConfiguration                           780
  usm-organic-post-engagement                      758
  usm-all-posts-meta                               615
  usm-injected-content:berlin                      612
  usm-organic-post-content                          63
  usm-engagment-post-engagement                     53
  usm-sponsored-posts-engagement                    36
  usm-organic-post-reactions                        27
  usm-Sponsored Post engagement                     26
  usm-sponsored-post-call-to-action                 26
  usm-organic-post-header                           24
  usm-engagement-post-reactions                      4
  usm-sponsored-post-header                          2
  usm-sponsored-post-content                         2
  usm-engagement-post-header                         1
  usm-sponsored-posts-reactions                      1

## 3. Session Coverage Across Files

  Sessions in df_visibility:    416
  Sessions in df_ordering:      429
  Sessions in wrangled_dwell:   685
  Sessions in survey:           1080
  vis ∩ ordering:               416
  vis only (not in ordering):   0
  ordering only (not in vis):   13
  vis ∩ survey:                 416

  Condition balance (session level):
    original: 345
    random: 340

  Unique prolific PIDs in sessions: 421
  Participants with 1 session:  169
  Participants with 2 sessions: 252
  Participants with 3+ sessions: 0

## 4. Dwell Time Distribution

  Total (session, post) pairs: 9985
  Positive dwell (>0s): 9277 (92.9%)
  Zero dwell: 708 (7.1%)
  p25: 0.52s
  p50: 3.13s
  p75: 7.55s
  p90: 13.11s
  p95: 17.61s
  p99: 29.07s

  Max single-post dwell: 120.0s  (session: test)

  Condition=original: n=5126, median=3.29s, mean=5.32s, p95=18.07s

  Condition=random: n=4859, median=2.90s, mean=5.17s, p95=17.24s

  Sessions with >50% zero-dwell posts: 19 / 685

## 5. Position Coverage and Sanity Checks

  Mean posts per session (after first/last exclusion): 14.6
  Mean posts with inferred position: 14.6 (100.0%)
  Sessions with max_position > 50: 0 (expected 0 if feed = 50 posts)
  Sessions with max_position <= 50: 685

  Sessions missing sort_by: 0
  Post IDs in dwell but not in raw_vis: 3711
  Post IDs in raw_vis but not in dwell: 11706

  Wave distribution in session table: {1.0: 421, 2.0: 252, nan: 12}
  NOTE: Only 1 participant has both waves in df_visibility.csv. Data appears to be predominantly wave 1.

## 6. Survey Completeness and Participant Linking

  Survey rows: 1167
  Survey unique PIDs: 45
  Sessions matched to survey: 28 / 685 (4.1%)

  Missing rates for key survey columns:
    gender                    null:     0 (0.0%)
    birth_year                null:     0 (0.0%)
    country                   null:     0 (0.0%)
    education                 null:     0 (0.0%)
    party_id                  null:     0 (0.0%)
    political_ideology        null:     0 (0.0%)
    fb_use_freq               null:     0 (0.0%)
    fb_post_freq              null:     0 (0.0%)
    fb_like_freq              null:     0 (0.0%)
    prolific_pid              null:  1117 (95.7%)

  Facebook use frequency distribution:
    Several times a day                        434
    Once or twice a day                        335
    Once or twice a week                       138
    Every other day                             87
    Once or twice a month                       82
    A few times a year                          59
    Never                                       32

## 7. Zero-Dwell Investigation

  in_view=True rows:  12407
  in_view=False rows: 32638
  Ratio exits/enters: 2.63
  (session, post) pairs with exits only (no enter): 12244 → explain zero dwell
  (session, post) pairs with enters only (no exit): 31 → truncated at session end