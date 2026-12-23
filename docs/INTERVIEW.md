# AFRIE · practical interview guide

Start with the question. A risk manager needs a magnitude and an indication of when to distrust it. A near-zero forecast on one unusual day can dominate years of evaluation. Explain the failure before introducing the models. This project used AI assistance. Describe your own decisions and demonstrate the calculations you can reproduce.

## Follow one forecast

Trace a single row from the ECB ZIP through market.parse, panel.ingest, signals.target, forecast.fit_fold and statistics.assess. Find its model in the private Parquet output, show the DuckDB ranking, then find its group of five in the published JSON. The browser validates the schema before React renders it. Source names below refer to afrie/v2 unless otherwise indicated.

|Topic and source|Explanation and reason|Assumption or trap|Interview question and independent exercise|
|---|---|---|---|
|Data · afrie/market.py, panel.py|Hash the ZIP, validate descending common levels, then take log differences to compare proportional moves.|Publication vintage unknown.|Why reject duplicates? Build a three-date panel with one duplicated date and reject it.|
|Magnitude · signals.target|Square returns so either sign counts as movement. Annual variance is 252 times the next h squared returns averaged.|A positive forecast says nothing about direction.|What changes after reversing every sign? Compute both targets for ±1% returns.|
|Information · forecast.forecast|Expanding folds mimic periodic estimation. At t the last labelled origin is t−h.|A feature can be current even when its label is unavailable.|At t=100 and h=20 which label just matured? Shift future data and compare old predictions.|
|Regression · forecast.fit_fold|Standardised Ridge minimises squared errors plus a coefficient penalty. HAR uses multiple realised scales. Trees permit nonlinear effects.|Fitting preprocessing globally leaks future information.|Why use a linear baseline? Fit a scaler on the training slice and contrast a global fit.|
|GARCH · econometrics.recursion|Next variance equals intercept plus alpha times the latest squared innovation plus beta times current variance. It captures clustering parsimoniously.|Zero conditional mean and percentage units.|Why divide final volatility by 100? Hand-calculate the first two variance steps.|
|GJR-t · econometrics.conditional|Add gamma times the squared negative innovation. Student-t handles heavy tails. Scale a t draw by sqrt((ν−2)/ν).|Gamma/2 requires symmetry and unit second moment. Negative EUR moves have quote-specific meaning.|When does persistence fail? Derive alpha+beta+gamma/2 and test asymmetric innovations.|
|Loss · reliability.qlike|Log(f)+v/f rewards truthful conditional variance. Subtract a common reference for readability.|Normalised loss is undefined at zero.|Why is underprediction costly? Compare f=0.5 and f=2 at v=1, then repeat with v=0.|
|Target choice · forecast.scaled, log_fit|Mean(v/f) on mature observations rescales variance. Global training residual ratios correct geometric retransformation.|The square of mean volatility omits dispersion. Global smearing may miss state effects.|Differentiate average loss in the multiplier. Construct two volatilities where squaring their average fails.|
|Failure · analytics.FAILURE|Order per-date losses and divide the largest by their sum. Small positive variance makes v/f enormous.|A clip would hide the extrapolation. The original clip was inactive.|How can one date dominate? Reproduce 5 June using the table in the paper.|
|Intervals · uncertainty.py|Estimate 5th and 95th percentiles. Evaluate hits, width, pinball and score. A mature rolling radius gives a separate benchmark.|Changing width and sample changes interpretation.|Why can 90% cover only 73.8%? Implement both tails and count below-band misses.|
|States · states.filtered|Update prior stress probability with the current return likelihood and a lagged scale. Filtering supports chronological decisions.|Fixed transition and emission choices are assumptions.|Why avoid smoothing? Replace observations after t and recompute the prefix.|
|Inference · statistics.compare|Resample aligned loss differences in circular blocks to retain short dependence. Centre differences under the null.|Long memory and selection can distort intervals.|Why avoid random rows? Generate overlapping targets and compare blocks of 20 and 80.|
|Multiplicity · statistics.holm|Sort p-values, multiply by remaining family size, take running maxima and cap at one.|Valid marginal p-values are essential. Selected leaders lie outside this family.|How many hypotheses? Apply Holm to 0.01, 0.03, 0.04 by hand.|
|Monitoring · reliability.standardise, monitor.episode|Compare 21 recent with 126 earlier sessions. Require three readings at a scheduled check. Calibrate the maximum over both channels.|Constant references are undefined. Alarm probability depends on repeated looks.|Is 6% a daily rate? Trace twelve checks with two persistent signals and channel cooldowns.|
|Stress · stress.study|Compare policies within seeded paths and resample independent paths for uncertainty.|Detected-only delay ignores misses. Reusing seeds pairs scenarios.|How many shocks were missed? Reconstruct the 27/50 detection rate and interpret its Wilson interval.|
|Candidate · management.policies|Train 756 origins, leave 40 mature validation origins and promote the exact lower-loss candidate.|A later refit would change the tested object.|What does t−h−40 represent? Draw the training, validation and activation timeline at h=20.|
|Shadow · management.better|Retain the old estimator for 20 prospective outcomes. Roll back at the first eligible review when it wins.|Cooldown and the 24-attempt budget constrain adaptation.|Can a decision rewrite prior forecasts? Simulate promotion at offset 63 with h=5 and locate the first eligible review.|
|Policy interpretation · bundle.compile_results|Separate matched retraining arms from blending and switching. Performance never updated and matched Static.|Duplicated contrasts offer no extra independent evidence.|Why did a conservative trigger lose to scheduling? Compare GBP and USD without averaging them.|
|Portfolio · portfolio.py|Invert quotes using exp(−r)−1. For annual covariance S and weights w, risk is sqrt(wᵀSw), contributions are wᵢ(Sw)ᵢ/risk.|Daily rebalance has no fees. Shrinkage and EWMA use different estimation assumptions.|Why do components sum? Prove the identity and test a singular matrix.|
|Tails · tails.tails|Positive loss is negative return. Historical VaR uses the 95th percentile and ES averages losses at or above it. Compare analytic normal and simulated t tails.|Ties affect empirical ES. A 252-day window contains little tail evidence.|Why remove Gaussian simulation? Compute historical ES with a repeated threshold.|
|Backtesting · tails.exceptions|Kupiec compares the exception likelihood with a fixed 5% null. Transition likelihoods test dependence.|Small transition groups give unstable inference. Missing p-values are intentional.|What if no exceptions occur? Use zero times log zero equal to zero and explain why independence is unavailable.|
|SQL · analytics.py|Join many forecasts to one outcome by date within quote and horizon. Aggregate event costs before joining. Window functions rank and attribute loss.|An event-by-forecast Cartesian product corrupts means or counts.|How do you prove grain? Insert duplicate dates and recover the expected rejection.|
|Reproduction · publish.py, recheck.py, web/src/data.ts|Pin the archive and reviewed response. Verify scores from private predictions, then validate the public JSON and render grouped data.|Static charts cannot refit. Timing changes and archive revisions affect reproduction.|What can a stranger verify? Run fixtures without Git, then corrupt a cohort in memory and reject it.|

## Personal mastery checklist

Complete each task without AI, then compare against tests. A checked box requires a working calculation or a defensible oral explanation.

- [ ] Derive annual variance, QLIKE scaling and the symmetric GJR expectation on paper.
- [ ] Implement a chronological splitter, prove label maturity and pass a future-mutation test.
- [ ] Reproduce the JPY failure and explain why the log specification still missed.
- [ ] Implement paired blocks, a centred null and Holm correction. Defend the comparison family.
- [ ] Calculate interval score, alarm occupancy, detection delay and misses from small examples.
- [ ] Recreate promotion and rollback without revising past forecasts.
- [ ] Reconcile risk contributions, tail exceptions and one SQL ranking from scratch.
- [ ] Present one negative result and one limitation in 90 seconds. Identify which code you can independently defend.

## Résumé bullets

- Built a Python and React FX risk workstation evaluating 13 volatility specifications on 18,000 overlapping quote–horizon origins with chronological validation.
- Diagnosed a single forecast responsible for 97.4% of EUR/JPY one-session Extended loss and compared positive variance models using paired block inference and 60 Holm-adjusted tests.
- Integrated four DuckDB analyses with Parquet forecasts and evaluated sequential monitoring across 500 seeded scenario paths, including 50 stable controls.
