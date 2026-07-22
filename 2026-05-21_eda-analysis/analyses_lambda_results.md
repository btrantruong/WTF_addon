============================================================
H1 RE-SPECIFICATION — Exponential Rate Parameter λ
============================================================

Total sessions: 685
(session, post) records: 9985

Sessions skipped (< 5 positive-dwell posts): 163
Fit attempted: 522
Fit succeeded: 522
Fit failed (convergence): 0

Sessions with valid λ: 522
  Condition balance: {'original': 261, 'random': 261}
  Wave balance: {1.0: 318, 2.0: 192, nan: 12}

λ distribution (all sessions with valid fit):
  mean=1.1526, median=0.1653, SD=2.9560
  p5=0.0000, p25=0.0253, p75=0.6318, p95=10.2657
  NOTE: right-skewed (median << mean); analyses use log(λ+0.001)
  log(λ+ε): mean=-2.3356, median=-1.7941, SD=2.7702
  R² distribution: mean=0.332, median=0.261, pct R²>0.1: 65.3%

Saved wrangled_lambda.csv: (522, 10)

------------------------------------------------------------
A. Between-person analysis (reference, all valid sessions):
------------------------------------------------------------
  Original: n=261, mean_lam=0.9303, median_lam=0.1368
  Random:   n=261, mean_lam=1.3748, median_lam=0.1956
  Mann-Whitney U=31030, p=0.0787  (raw λ, non-parametric)
  Welch t on log(λ): t=-1.915, p=0.0561

  LME: log(λ) ~ sort_rand + (1|pid), n_sessions=510
  sort_rand: coeff=0.55366, SE=0.24555, z=2.255, p=0.0241
  Intercept (original)=-2.64062
  Interpretation: exp(coeff)=1.7396 = multiplicative change in λ for random vs original

------------------------------------------------------------
B. Pre-registered paired within-person analysis (confirmatory):
------------------------------------------------------------
  Participants with valid λ in both waves: 144
  Sessions in paired analysis: 288
  Condition × wave:
  wave      1.0  2.0
sort_by           
original   70   80
random     74   64

  Original: n=150, mean_lam=1.0350, median_lam=0.1626
  Random:   n=138, mean_lam=1.5822, median_lam=0.1803
  Mann-Whitney (raw λ, ignoring pairing): U=10182, p=0.8125

  PRIMARY: LME: log(λ) ~ sort_rand + wave + (1|pid)
  n_pairs=144, n_sessions=288
  sort_rand: coeff=0.12519, SE=0.32785, z=0.382, p=0.7026
  Interpretation: exp(0.1252)=1.1334 = multiplicative change in λ for random vs original
  wave_c:    coeff=-0.68518, SE=0.32229, z=-2.126, p=0.0335
  Intercept=-1.95650
  Random intercept variance=0.25267, SD=0.50266
  Residual SD=2.72785
  Cohen's d (within-person) ≈ 0.0459

  Paired t-test on log(λ) diff (random − original), n=72:
  mean_diff=0.2769 (= 1.319× on raw scale), SD=3.9188, t=0.600, p=0.5507

------------------------------------------------------------
C. Linear slope (original metric) in same paired sessions (for direct comparison):
------------------------------------------------------------
  LME (linear slope): sort_rand coeff=-0.04140, SE=0.12749, p=0.7454, n_sessions=288
  Random intercept SD=0.40025

Figures saved: fig_lambda_dist.png, fig_lambda_decay_overlay.png