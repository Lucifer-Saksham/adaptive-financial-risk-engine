# When does a more complex volatility model earn its cost?

## Abstract

We compare ten specifications for future realised volatility at four horizons on three ECB currency quotes. Asymmetric Student-t GARCH achieved the lowest variance loss in nine of twelve comparisons. Conditional quantiles substantially undercovered at long horizons. Simple averaging was nearly indistinguishable from adaptive blending. These findings are retrospective and exploratory. The three quotes share EUR exposure, and the time windows overlap.

## Design

Source: European Central Bank. AFRIE transformed 7,162 daily published reference observations into 7,161 log differences (foreign units per euro). No forward filling. The latest 1,500 common origins, ending 23 November 2026, leave 20 sessions for scoring. All historical releases may have revisions. The V1 USD sample was already observed. See [frozen protocol](V2_PROTOCOL.md) for hypotheses and selection rules. A fit at t sees labels only through t−h. Twelve expanding folds per cell refit every 125 observations. We use 252 times the forward mean of squared log returns for variance. QLIKE is u − log(u) − 1, with u equal to realised over forecast variance. Error comparisons use identical origins. A floor of 1e-12 applies to variance.

## RQ1–4 · Forecasts and uncertainty

|Quote per EUR|1 session|5 sessions|10 sessions|20 sessions|
|---|---:|---:|---:|---:|
|USD|GJR-t 1.676|GJR-t 0.391|GJR-t 0.242|Extended 0.150|
|GBP|GJR-t 1.589|GJR-t 0.387|GJR-t 0.245|EWMA 0.171|
|JPY|GJR-t 1.575|GJR-t 0.438|GJR-t 0.299|GARCH 0.219|

GJR-t beat Gaussian GARCH on overall QLIKE in 11 cells and stress QLIKE in 10. It changes both the shock response and innovation law, so the comparison cannot isolate asymmetry. USD five-session GJR-t improved QLIKE by about 0.075 versus historical RMS. The interface reports 1,000 circular-block resamples of length 40 for each model against historical RMS. These unadjusted intervals do not establish superiority over the second-ranked model. No multiple-testing adjustment or untouched replication supports a discovery claim.

The forward-only filter uses two zero-mean Gaussian emission scales (0.8 and 1.8 times lagged trailing standard deviation), with transition probabilities 0.02 into stress and 0.08 out. The stress threshold is 0.65. Regime-augmented Ridge improved over base Ridge in only four cells. State labels are interpretable assumptions, not externally verified regimes.

Nominal 90% quantile coverage ranged from 73.8% to 89.3%. GBP at 20 sessions was weakest. The rolling 125-mature-error Ridge band reached 87.6% there, after warmup. The comparison changes both estimator and sample and is not a controlled recalibration effect. See Probability bands for width, pinball loss, state-specific coverage and tail misses. These intervals concern future realised volatility, not parameter uncertainty. No conformal guarantee is asserted.

## RQ5–7 · Reliability and management

Compare 21 sessions with the prior 126 in standard deviation units. A separate 1,500-origin pre-evaluation period calibrates the 95th percentile of the largest absolute input, prediction and matured-error signal. Apply the threshold to other signals as a diagnostic. A deterioration event means the next 21-origin Ridge QLIKE mean exceeds 1.5 times the current mature 126-origin mean. Missing-band alerts preceded 67 events in 123 flagged origins, compared with 203 in 819 for input alerts and 26 in 124 for error alerts. Average base prevalence was 20.4%. Flagged origins cluster and may be duplicated across markets and horizons. Treat this as a lead for validation.

|Policy|Mean QLIKE across 12 cells|Policy promotions|
|---|---:|---:|
|Static Ridge|0.74001|0|
|63-session schedule|0.68341|276|
|Input drift|0.74712|12|
|Mature error|0.74026|5|
|State switch|0.64609|0|
|Equal blend|0.61793|0|
|Dynamic blend|0.61769|0|

The first four start with identical 756-label Ridge fits. Every 21 sessions a trigger needs three elevated readings, at least 63 sessions since the prior trial and remaining trial budget (24). A candidate is fit through the cutoff immediately before 40 validation origins. Its final training label matures at that cutoff. Promotion requires strictly lower held-out MAE, followed by refitting at the decision date. A frozen shadow can replace it prospectively after 20 new outcomes mature. Late trials can be pending. The triggers monitor the common expanding Ridge benchmark, not each incumbent. The last three policies reuse expanding benchmark predictions, so their zero promotions do not mean free training. Dynamic blending uses exponential weights from 63 mature losses. Its mean advantage of 0.00024 over equal weighting is too small to justify a strong claim. One-session losses dominate pooled levels. See each cell before comparing policies.

## RQ8–10 · Transfer, ablation and portfolio tails

A Ridge fit on another EUR quote (GBP for USD, JPY for GBP and GBP for JPY, using the alphabetically first other currency) beat the local model once. Extended Ridge improved six times. The controlled feature group adds persistence, skew, kurtosis, EWMA, tail rates, drawdown, longer volatility and peer-correlation features. Attribution is predictive only.

The EUR investor holds hypothetical foreign cash. Per-asset simple return is exp(−log difference) − 1. No interest, fees, slippage or financing. Rebalance daily at fixed weights. Minimum variance and equal risk contribution use 500 earlier observations and long-only simplex constraints. Evaluate on the next 1,000. Annualised shrinkage covariance gives portfolio volatility and Euler allocations. Risk decomposition uses the evaluation sample descriptively. Gaussian VaR uses trailing 252-day windows refreshed every 21 days. In 748 balanced-portfolio tests, sample, shrinkage and EWMA covariance yielded 34, 35 and 30 breaches (5% target). Coverage likelihood-ratio p-values were 0.563, 0.684 and 0.199. First-order independence p-values were 0.072, 0.064 and 0.113. Failure to reject does not certify tail safety. The 2,000 simulated paths use scaled t(6) shocks. No allocation is a recommendation.

## Simulation and cost

50 independent seed identifiers per scenario, shared across scenarios. 350 univariate paths plus 150 joint paths. Abrupt shocks were missed in 10% of paths. Mean delay conditional on detection was 12.31 sessions. Mean MAE gain for cooldown 40 was 0.01453 (seed bootstrap interval 0.00486–0.02446). Stable-control gain was −0.00039 (−0.00154–0.00112). Stable alert occupancy was 6.45%. Recovery and shock paths coincide through the detection window. Contagion generated a 9.19% historical VaR breach rate after the change. The portfolio shock surface independently varies USD and GBP with JPY set to their mean. These synthetic experiments do not verify historical causality.

The recorded sum of timed fit/predict sections was 20.46 seconds on the native Mac. Excludes ingestion, feature construction, simulations, policy work and rendering. No GPU, paid data or hosted training. Results are available in [the reviewed snapshot](../web/public/research.json).
