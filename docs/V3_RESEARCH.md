# When does complexity improve an FX risk forecast?

## Abstract

A model can look competitive for years and still give an implausibly small risk estimate when conditions move outside its usual range. In a retrospective replay of European Central Bank reference rates, one EUR/JPY forecast accounted for 97.4% of a linear model’s one-session variance loss. A positive log-variance model with training-sample retransformation reduced that cell’s mean loss from 85.70 to 1.58. Yet the interval for its lead over asymmetric GARCH included zero. Across three related currency quotes and four horizons, none of the twelve observed leaders separated clearly from the runner-up. Performance-triggered retraining made no changes in the FX sample. Periodic refitting helped on sterling but hurt on dollar quotes. The most reproducible lesson is that the target, failure behaviour and decision clock deserve as much scrutiny as average rank.

## Questions and design

The central question is when additional complexity earns a measurable reduction in forecast loss. We ask whether flexible models beat simple benchmarks, whether changing the target changes rankings, and whether differences survive uncertainty and multiplicity. We also ask how well intervals cover, how often a monitor detects known changes, whether its actions improve on scheduled management, and how forecast errors and stress affect risk estimates. A negative result on the last questions is useful because monitoring and model replacement consume resources and can introduce errors.

The source is the European Central Bank’s historical reference archive, transformed by AFRIE. The fixed snapshot contains 7,162 dates from 4 January 1999 to 21 December 2026. USD, GBP and JPY are foreign units per EUR. Shared EUR exposure, common dates and overlapping outcomes preclude treating the cells as independent replications. The parser requires strictly descending, unique source dates and complete positive finite prices. We reverse into chronological order. The 134 absent weekdays include holidays. No prices were filled, and no assertion is made about which absent weekdays should have traded.

We observe each decimal log difference through session t, ignoring the time between the reference fixing and publication. This is a retrospective information convention. Historical vintages, revisions and executable prices are unavailable. V2 outcomes were known before the [protocol](V3_PROTOCOL.md) was written. Both the intervention and its evaluation are exploratory. No untouched FX test set or external replication is implied.

## Forecasting and mathematical conventions

For h observed sessions define v as 252/h times the sum of squared log returns from t+1 through t+h. Its square root is the annualised realised volatility. This is a second-moment proxy that includes any nonzero conditional mean. The common 1,500 origins run from 18 January 2021 through 23 November 2026. The remaining 20 sessions allow all labels to mature. Each training fold starts at feature row 85 and ends at most at origin t−h. Scalers are fitted inside the fold. We refit every 125 observations. Forecast inputs continue to update inside a fold.

Comparators include 22-session RMS, exponentially weighted RMS, linear HAR, Ridge, histogram boosting, a larger Ridge feature set, state-augmented Ridge and a peer-trained transfer model. The peer is the alphabetically first other quote. Conditional variance models use zero-mean percentage returns. For the asymmetric model, the next variance is omega plus beta times the current conditional variance plus (alpha + gamma times the negative-return indicator) times the squared current return. For later steps we substitute the expected innovation contribution. Standardised symmetric Student-t innovations with more than two degrees of freedom allocate half their second moment to each sign, giving persistence alpha + beta + gamma/2. Gaussian GARCH omits gamma. One cannot attribute differences solely to asymmetry because the innovation law changes too.

We average predicted variances over the horizon, annualise, take the square root and divide by 100. We check convergence, admissible shock coefficients and persistence below one. The initial test exposed a negative coefficient sum of approximately −6.4 × 10⁻¹⁵ from optimisation roundoff. Violations within 10⁻¹⁰ at the nonnegativity boundary are projected to zero. Larger violations or invalid forecasts stop the run. No failed cell was silently substituted.

## Loss and objective choice

For positive forecast variance f the primary loss is log(f)+v/f. The displayed loss subtracts log(b)+v/b with b=max(v,10⁻¹²). For ordinary positive targets this gives v/f−log(v/f)−1. At zero the usual normalised expression is undefined. Subtraction leaves log(f/b), with no replacement of the observed zero in the forecast-dependent term. Any common reference cancels from paired differences. The 14 USD, 7 JPY and 11 GBP zero targets all occurred at one session. Relative to the V2 replacement of zero with a tiny positive number the mean score rises by approximately 0.00933, 0.00467 and 0.00733 respectively, with a small forecast-dependent correction of −10⁻¹²/f per zero. These shifts explain the small differences between unchanged predictions across releases.

A squared-error volatility fit estimates a conditional mean of the square root. Squaring that estimate omits conditional volatility dispersion. To examine the mismatch, Scaled multiplies Ridge variance by the mean of v/f over the last 125 matured forecasts, minimising historical QLIKE over positive constant multipliers. Earlier out-of-sample predictions initialise the window. LogCore and LogExtended instead regress log(v+10⁻¹²) and multiply exponentiated estimates by the mean training ratio of variance to exponentiated fitted value. This global correction allows dispersion but cannot guarantee an unbiased conditional mean under changing residual distributions.

### One-session outcomes

|Quote|Ridge|Scaled|LogCore|Extended|LogExtended|GJR-t|
|---|---:|---:|---:|---:|---:|---:|
|USD|1.8071|1.7117|1.7179|1.8881|1.6805|1.6855|
|GBP|1.6354|1.5923|1.6584|1.6695|1.6251|1.5965|
|JPY|1.7113|1.5924|1.5872|85.7035|1.5758|1.5797|

### Longer horizons and failure attribution

Scaled improved on Ridge in all three one-session cells but only three of nine longer cells. LogCore improved in two of twelve overall. LogExtended improved on Extended in eight, losing on USD at 20 sessions and GBP at all three longer horizons. No target dominates. The workstation also reports annualised volatility MAE, RMSE, fit times, sample counts and individual loss comparisons. Timing depends on the machine and includes shared Ridge work in Scaled.

The largest Extended losses across all JPY horizons occurred on 5 June 2026. Replaying the fitted scaler and linear model produced the original one-session output of 0.00035817, above the old 0.000001 bound. Rolling kurtosis and skewness lay about 8.41 and 5.22 training standard deviations from their respective means in absolute terms. The unconstrained linear extrapolation drove the forecast close to zero. There was no evidence of overflow or an active clip. Loss grew through the reciprocal forecast term. This identifies a failure mechanism without assigning causality to one correlated predictor.

|JPY horizon|Original forecast|LogExtended|Realised|Original loss share|Loss above 10, original → transformed|
|---|---:|---:|---:|---:|---:|
|1|0.0358%|3.5314%|12.6764%|97.43%|43 → 18|
|5|0.1278%|4.1747%|6.3972%|47.57%|21 → 2|
|10|0.4591%|4.4821%|6.2373%|13.39%|15 → 0|
|20|1.0789%|4.8932%|5.9796%|4.41%|6 → 0|

The forecast page plots all three values at the worst origin for each cohort. Even the transformed one-session forecast substantially underestimated the outcome. The original Extended model remains a diagnostic comparator and is unsuitable as a default risk estimate.

## Paired inference

We resample differences on identical dates with circular blocks of 40 observations, twice the longest horizon, retaining local dependence from overlap and persistent estimation error. Two thousand draws give marginal percentile intervals. Two-sided null tests centre differences before resampling and add one to numerator and denominator. For fewer than 20 exceedances we extend to 19,999 draws. Holm adjusts all 60 planned tests together, allowing dependence across cells subject to valid marginal tests. Blocks cannot guarantee validity under arbitrary structural change. We do not pool 18,000 quote–horizon rows as independent draws.

|First minus second|Negative mean cells|Holm p below .05|Direction in those cells|
|---|---:|---:|---|
|GJR-t vs GARCH|11|3|GJR-t lower on GBP 5, 10, 20|
|GJR-t vs Ridge|11|3|GJR-t lower on USD 1, JPY 1, GBP 20|
|GJR-t vs EWMA|11|0|Unresolved|
|Scheduled vs Static|8|4|Scheduled lower on all GBP horizons|
|Performance vs Scheduled|4|4|Performance higher on all GBP horizons|

Fourteen rejections include four mirrored policy contrasts because Performance reproduced Static. They are not fourteen independent discoveries. In JPY at one session the observed LogExtended minus GJR-t gap was −0.00386 with marginal interval [−0.04109, 0.02771]. Every selected first-versus-second interval included zero using 20, 40 and 80 observations per block. Post-selection intervals are descriptive and do not establish equivalence. The larger reduction against a failing model is easier to interpret than the small differences between leaders. Loss changes have no direct monetary interpretation.

## Intervals and market states

Two boosted regressions estimate 5th and 95th volatility percentiles. We count crossings before sorting and observe none. Coverage ranges from 73.8% to 89.33% against 90% nominal. GBP at 20 sessions has a 95% block interval of 66.2–81.2%. Below-band misses account for 23.73% of all outcomes and above-band misses 2.47%. The mean width is 5.05 volatility percentage points, mean two-tail pinball loss 0.00188 and interval score 0.07508. The latter adds twenty times the distance outside the band to its width.

A rolling 90th percentile of 125 mature absolute Ridge residuals covers 87.61% over 1,356 eligible origins with width 5.44 points. This changes estimator and sample. Wider bands alone do not imply better forecasting. A forward two-state filter scales returns by lagged volatility and uses fixed emission scales 0.8 and 1.8, transition probabilities 0.02 into stress and 0.08 out, and stress cutoff 0.65. GBP twenty-session coverage was 74.29% in stress and 73.76% otherwise. The state definition is an assumption. Neither smoothing nor a distribution-free guarantee enters the analysis.

## Monitoring, management and stress

The old 0.01 floor overrode 27.05% of input, 55.79% of prediction and 17.91% of error reference deviations. We now compare recent 21-session means against the preceding 126 sessions for RMS and its matured absolute error. Numerically constant references give unavailable scores. We require three consecutive readings on one channel and review every 21 sessions. The threshold 5.679 is the larger empirical 90th percentile of episode maxima on 100 stable controls and historical calibration windows. Cooldown lasts 63 sessions per channel. The target concerns at least one alarm in twelve reviews. It is distinct from average run length.

Across 50 separate stable paths, three signalled (6%, Wilson interval 2.06–16.22%). Daily exceedance frequency was 0.8%, review occupancy 0.5% and mean alarm count 0.06. The interval includes the 10% target. For a threefold shock, 27 of 50 signalled, leaving 23 misses. Mean delay among detections was 35.8 sessions. Moving the threshold to 80% or 120% changed detection to 70% or 38% and stable false alarms to 14% or 4%. Reversal detection reached 50%, gradual change 30% and clustering 16%. A conservative trigger misses many changes. A distribution change alone does not establish degradation.

Unconstrained management Ridge produced an invalid prediction in the first simulation. We documented the abort and used identical positive log-variance Ridge fits across four controlled arms. Each uses 756 training origins. Every triggered attempt validates the exact candidate against the incumbent on 40 subsequent mature outcomes with QLIKE. A shadow retains the old fit and can replace the candidate after 20 mature prospective outcomes. The budget allows 24 attempts. Scheduled refitting made 276 updates across cells. Input drift produced four promotions and four reversals. Performance never triggered. Its GBP twenty-session loss exceeded Scheduled by 0.21847 [0.13498, 0.30163]. Simulated shock paths also favoured Scheduled by 0.1988 on average. Dynamic weighting, equal averaging and state switching use distinct models and histories, so they answer a separate question.

## Portfolio implications

EUR investor returns are exp(−r)−1. Five daily rebalanced portfolios use weights fixed after 500 estimation observations and 1,000 later observations for diagnostics. Annualised component contributions sum to portfolio volatility. The Gaussian backtest uses 252 prior sessions and updates every 21. The balanced shrinkage specification recorded 35 exceptions in 748 forecasts at a 5% nominal rate. Coverage and independence p-values were 0.684 and 0.064. Neither proves correct tails. Historical and unit-variance Student-t simulations complement the analytic Gaussian estimate. Synthetic contagion raised mean historical VaR breaches to 9.19% versus 4.2% under correlation breakdown. These comparisons concern different costless synthetic exposures. No trading execution or direct benefit from deploying a volatility model was tested.

## Conclusion and reproduction

V2.1 ranked GJR-t first in nine of twelve cells among ten models. Adding three target variants yields seven LogExtended, four Scaled and one original Extended first places. The strongest findings concern failure concentration, undercoverage and the inactivity of a conservative policy. They do not justify universal model selection. Use the [reproduction instructions](../README.md#reproduction) and matching archive, run the study and then the independent check. The [verification record](V3_FINAL_VERIFICATION.md) distinguishes local regeneration from public fixture testing.

## Methodological context

[Patton (2011)](https://doi.org/10.1016/j.jeconom.2010.03.034) discusses loss choice under imperfect volatility proxies. [Oh and Patton (2024)](https://doi.org/10.1016/j.jeconom.2024.105767) examine imperfect models and conditional improvement. [Grant, Mrazik and Satchell (2026)](https://doi.org/10.1002/for.70150) discuss multi-horizon comparisons. [NIST’s average run length discussion](https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc3131.htm) motivates precise monitoring definitions. AFRIE uses its own block bootstrap and episode design, without claiming replication of those procedures.
