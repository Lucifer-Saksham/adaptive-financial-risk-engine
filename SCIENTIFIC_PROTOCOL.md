# Scientific protocol · V3

The active protocol freezes the retrospective sample, causal cutoffs, inference family and monitoring objective. The run amendment records the aborted management fit and subsequent positive link.

[Protocol](docs/V3_PROTOCOL.md) · [Results and limitations](docs/V3_RESEARCH.md) · [Verification](docs/V3_FINAL_VERIFICATION.md)

---

## Historical record through V2.1

# Provisional executable protocol
At session t close use decimal log returns through t. Target sqrt(252 × mean squared returns over t+1…t+5). Withhold final five origins. Use expanding history, train only labels mature by decision time. Never shuffle. Fix model parameters before evaluation. Compare identical origins against historical volatility using MAE, RMSE and variance QLIKE (ratio − log ratio − 1, floor variance 1e-12). Report counts and paired block bootstrap uncertainty for overlapping outcomes. Separate validation from final holdout. No tuning on test. Report failures and negative results.
Compare frozen, periodic and drift-triggered Ridge using only matured errors and chronological candidate validation. Log every decision. Use stable controls and known shocks across seeds. Measure false alarms before changes, misses and first detection delay. Replay dated crises only on licensed series. Revised history is retrospective. Point-in-time claims require verified availability timestamps and vintages. Synthetic simulations support neither historical nor investment claims.

## Synthetic v2 · fixed before fresh seeds
Exploration v1 (7,17,27) generated excess alerts at 1 reference standard deviation. Freeze v2 at 2.5 before seeds 107,117,127. Compare adjacent 20-session means scaled by earlier sample standard deviation (floor 1e-8). Watch absolute RV5 or prediction changes, degrade on rising absolute error. Require a new alarm onset in sessions 350–409. Stable false alarm fraction counts alerted sessions after warmup. Detection concerns static Ridge. Controls share innovations across scenarios within seed. These are exploratory runs.
600 sessions, Student t(7) innovations standardized to unit variance, conditional variance intercept .05, ARCH .10 and persistence .85. Shock triples scale, reversal ends shock after 100 sessions, gradual ramps over 150, mean adds .008. Forecast origins 200–594. Refit models every 50 sessions on expanding data, update conditional volatility daily. Policy comparison uses 120 training rows, scheduled every 50, adaptive checks every 10 from session 250 with 30-session cooldown. Validate candidate trained at t−25 over origins t−24…t−5, promote by lower MAE then refit at t. Intervals use 1000 circular resamples of 20 origins, seed 7. No independent financial holdout.

## V3 independent evaluation
Before evaluation, fix one threshold at the pooled 95th percentile of the maximum of input, prediction and loss scores from 20 stable controls (500–519). Evaluate 700–719 across five scenarios. Pair scenarios by seed. Alarm onset must be new within 60 sessions. Compare 40 and 60 session cooldowns without choosing a winner. Space attempts from the last trial, including rejections. A promotion has a shadow incumbent. At day 30 compare the first 20 mature paired errors and restore the incumbent prospectively if the challenger is worse. A late promotion may remain pending. No operational models are changed. V2 remains a separate historical protocol.

## ECB FX protocol fixed before first performance run
Use consecutive published USD per EUR observations, natural log differences and a conventional 252 annualisation. Start exploratory forecasts at return 250 to include part of the dot-com period. Use expanding fits every 63 observed sessions including matured labels at close. 1999–2004 development, 2005–2019 validation, 2020 onward fixed prequential test (earlier test outcomes may train subsequent folds). No selection on test. QLIKE primary. Crisis windows by origin March 2000–October 2002, calendar 2008, February–April 2020 and calendar 2022. These describe FX during equity/macro events. No point-in-time, tradable price or equity interpretation.

## Exploratory FX policy extension
The six-model test scores were already observed. The following comparison is exploratory. Freeze the 95th percentile of maximum alert strength on pre-2020 forecasts from a 2005 static fit. Use 63-session adjacent windows, require three consecutive elevated mature-loss readings, inspect every 21 sessions with a 63-session trial cooldown. Compare static, 63-session scheduled and adaptive Ridge initialized identically on 756 eligible rows. Train a challenger at t−47, compare on 42 origins ending t−5, refit lower-MAE winner at t. After 21 sessions restore the shadow model prospectively if better on the first 15 matured outcomes. No model export.

## Expanded replication
The report module uses seeds 900–929 across seven scenarios with the same separate stable calibration cohort. At session 350 clustering changes the conditional variance coefficients to .35 and .60. Leverage uses .28 for negative and .02 for positive squared innovations with persistence .80. Recovery reverts at 450. Reported delays are conditional on a new alert within 60 sessions. Stable occupancy counts eligible alerted sessions. The dashboard labels and displays the original v2 comparison separately from the expanded rollback study.
