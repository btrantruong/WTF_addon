Excluding 0 test sessions with max_position > 50: set()
Analysis dataset: 685 sessions, 9985 (session, post) records
Condition split — original: 354, random: 349
Wave split: {1.0: 434, 2.0: 257, nan: 12}
Participants with 2 sessions (paired design): 253

============================================================
ANALYSIS 1 — H1: Attention Decay Slope (pre-registered)
============================================================
------------------------------------------------------------
Per-session OLS slope of dwell_time ~ position (centred)
  slope (sec/position)
    original: n=319, mean=-1.596, median=-0.508, sd=3.183
    random:   n=318, mean=-1.586, median=-0.605, sd=2.670
    Mann-Whitney U=51868, p=0.6215
    Welch t=-0.042, p=0.9666

  A. Between-person analysis (all sessions, reference only):
  LME: slope ~ sort_rand + (1|prolific_pid), n_sessions=625
  sort_rand: coeff=0.0142, SE=0.2363, z=0.060, p=0.9522
  Intercept (original)=-1.6153

  B. Pre-registered paired analysis (participants with 2 sessions):
  Participants with both waves: 220
  Sessions in paired analysis: 440
  Condition × wave distribution:
  wave      1.0  2.0
sort_by           
original  108  113
random    112  107

  LME: slope ~ sort_rand + wave + (1|prolific_pid)
  sort_rand: coeff=-0.1430, SE=0.2919, z=-0.490, p=0.6243
  wave_c:    coeff=0.0830, SE=0.2826, z=0.294, p=0.7689
  Intercept=-1.6284
  Random intercept variance=0.6059, SD=0.7784

  Computing mean dwell per position...

============================================================
ANALYSIS 2 — H2: Decay Curve Shape
============================================================

  Condition=original
    AIC linear:      63.14
    AIC quadratic:   -4.08
    AIC exponential: -52.30
    Best fit: exponential

  Condition=random
    AIC linear:      60.24
    AIC quadratic:   -25.18
    AIC exponential: -56.03
    Best fit: exponential

============================================================
ANALYSIS 3 — H3: Backscrolling (upscrolls per session)
============================================================
------------------------------------------------------------
  n_upscrolls per session
    original: n=354, mean=37.155, median=22.000, sd=43.819
    random:   n=349, mean=33.926, median=22.000, sd=35.398
    Mann-Whitney U=62546, p=0.7741
    Welch t=1.074, p=0.2831

  up:down scroll ratio
    original: n=354, mean=0.520, median=0.430, sd=0.356
    random:   n=349, mean=0.516, median=0.429, sd=0.344
    Mann-Whitney U=61716, p=0.9834
    Welch t=0.161, p=0.8722

============================================================
ANALYSIS 4 — H4: Feed Depth (max position reached)
============================================================
------------------------------------------------------------
  max_position per session
    original: n=354, mean=16.006, median=11.000, sd=13.337
    random:   n=349, mean=15.367, median=11.000, sd=12.909
    Mann-Whitney U=63321, p=0.5650
    Welch t=0.645, p=0.5190

  n_posts_viewed per session
    original: n=354, mean=15.006, median=10.000, sd=13.337
    random:   n=349, mean=14.367, median=10.000, sd=12.909
    Mann-Whitney U=63321, p=0.5650
    Welch t=0.645, p=0.5190

============================================================
ANALYSIS 5 — H5: Total Session Dwell Time
============================================================
------------------------------------------------------------
  total_dwell_s per session
    original: n=354, mean=78.307, median=74.410, sd=48.538
    random:   n=349, mean=73.471, median=69.630, sd=46.616
    Mann-Whitney U=65452, p=0.1718
    Welch t=1.347, p=0.1784

============================================================
ANALYSIS 6 — H6: Primacy Effect (attention to top positions)
============================================================
------------------------------------------------------------
  % dwell time in positions 1–5
    original: n=340, mean=0.586, median=0.525, sd=0.291
    random:   n=337, mean=0.602, median=0.552, sd=0.299
    Mann-Whitney U=56002, p=0.6109
    Welch t=-0.689, p=0.4911

  Gini coefficient of dwell distribution
    original: n=340, mean=0.403, median=0.381, sd=0.168
    random:   n=337, mean=0.392, median=0.387, sd=0.164
    Mann-Whitney U=58749, p=0.5665
    Welch t=0.868, p=0.3856

============================================================
ANALYSIS 7 — H7: Wave/Order Effects
============================================================
  Wave 2 data now available (testdata.csv). Previously blocked.

  Paired participants: 220
  Wave 1 sessions: 229
  Wave 2 sessions: 224
------------------------------------------------------------

  Total dwell time (s):
    Wave 1: mean=73.31, median=71.91, n=229
    Wave 2: mean=76.54, median=75.09, n=224
    Mann-Whitney p=0.1192

  N posts viewed:
    Wave 1: mean=15.21, median=10.00, n=229
    Wave 2: mean=14.04, median=10.00, n=224
    Mann-Whitney p=0.9375

  Max position reached:
    Wave 1: mean=16.21, median=11.00, n=229
    Wave 2: mean=15.04, median=11.00, n=224
    Mann-Whitney p=0.9375

  Condition assignment by wave (paired participants only):
sort_by  original  random
wave                     
Wave 1        112     117
Wave 2        116     108

============================================================
ANALYSIS 8 — H8: Individual Differences as Moderators
============================================================
  Sessions with survey data: 692 / 703

  OLS: slope ~ sort_rand * fb_use_freq
  sort_rand:   coeff=0.0113, p=0.9610
  fb_c:        coeff=0.1102, p=0.3262
  sort_rand:fb_c: coeff=-0.0039, p=0.9801
  R² = 0.0030, n = 644