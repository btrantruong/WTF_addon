============================================================
SURVEY DEDUPLICATION
============================================================
Raw rows: 1167, unique sessions: 1080
Sessions with 1 response:   1020
Sessions with 2+ responses: 60  (69 extra rows)

After deduplication: 1081 rows
Rows removed: 86
  fb_use_freq null after dedup: 0
  political_ideology null after dedup: 0

Saved wrangled_survey_dedup.csv: (1081, 36)

============================================================
H8 RE-ANALYSIS — Deduplicated Survey
============================================================
Slope sessions matched to survey: 674 / 685
Lambda sessions matched to survey: 511 / 522

------------------------------------------------------------
H8a: Linear slope ~ sort_rand × fb_use_freq (deduplicated survey)
------------------------------------------------------------
N sessions: 626
  sort_rand:      coeff=0.0120, p=0.9596
  fb_c:           coeff=0.0998, p=0.3930
  sort_rand:fb_c: coeff=0.0041, p=0.9799
  R² = 0.0026, adj-R² = -0.0023

------------------------------------------------------------
H8b: log(λ) ~ sort_rand × fb_use_freq (new outcome, deduplicated)
------------------------------------------------------------
N sessions: 511
  sort_rand:      coeff=0.5361, p=0.0292
  fb_c:           coeff=0.1526, p=0.2043
  sort_rand:fb_c: coeff=-0.0632, p=0.7018
  R² = 0.0141, adj-R² = 0.0083

------------------------------------------------------------
Deduplication impact check (22 sessions with conflicting fb_use_freq)
------------------------------------------------------------
  Sessions with conflicting fb_use_freq: 22
  These 22 sessions now use their earliest submission.

Figures saved: fig_h8_dedup_slope.png, fig_h8_dedup_lambda.png