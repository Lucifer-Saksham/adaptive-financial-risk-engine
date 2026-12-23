# V3 audit resolution

Baseline c7243ac. Paths below are relative to afrie/v2 unless indicated. Each outcome concerns the fixed study only. The full score tables remain in each release's web/public/research.json.

|ID|Assessment and reproduction|Source and cause|Action, check and disposition|
|---|---|---|---|
|A01|Confirmed · JPY 1 mean 85.69888|forecast.fit_fold · unconstrained Extended Ridge|Preserve diagnostic. LogExtended 1.5758. Independent recheck of predictions passed.|
|A02|Confirmed · JPY 5 and 10 means 3.49809 and 0.88791|forecast.fit_fold · same extrapolation|Transformed means 0.4350 and 0.2983. SQL extreme attribution verified.|
|A03|Confirmed · 5 June 2026 raw 0.00035817|signals.signals and forecast.fit_fold · skew and kurtosis outliers, clip inactive|Replayed raw output, retained loss share and positive variant. See failure plot and paper.|
|A04|Confirmed · squared volatility mean misses dispersion|forecast.fit_fold · objective mismatch|Matched Ridge, Scaled and log estimators. Test recursion_and_scale plus 12-cell recheck passed.|
|A05|Confirmed · twelve V2 leader gaps overlap zero|statistics.bootstrap · original intervals compared historical RMS|Explicit selected pairs, three lengths, 60 separate Holm tests. All twelve still unresolved.|
|A06|Confirmed · 55.79% of eligible prediction scales below 0.01|reliability.evidence · fixed denominator|Removed floor, suppress undefined standardisations. Constant window test passed.|
|A07|Confirmed · daily maximum quantile versus three-reading reviews|old bundle.calibrate · inconsistent event|monitor.episode and gates use review maxima, separate cooldowns and episode union. Stable 3/50. Precision limited.|
|A08|Confirmed · old candidate fit at i−h−40 replaced by fit at i|management.policies · new fit on promotion|Retain exact fitted object. Independent candidate and shadow reconstruction passed.|
|A09|Confirmed · old absolute-error validation|management.better · mismatched selection loss|Use forecast-dependent QLIKE for promotion and rollback. Known loss and lineage tests passed.|
|A10|Partially confirmed · four original arms rolling, blends expanding|management.policies · mixed groups|Separate controlled arms from three combinations. Verify 756 rows, common clocks and versions.|
|A11|Confirmed · simulated and analytic Gaussian share parameters|tails.tails · duplicate assumption|Remove redundant draw. Historical, Gaussian and t retained. Known-answer test passed.|
|A12|Confirmed · weighted linear function of two shocks|bundle.portfolios · JPY was the mean|Remove plane and UI mesh. Preserve actual forecast term structure. Browser checked.|
|A13|Confirmed · 5 of 36 statements originally covered|statistics.assess · integration gap|Numerical regression, alignment and inference tests. Statement coverage now 70/70.|
|A14|Confirmed · original CI lacked end-to-end score fixture|workflow test.yml · artifact check insufficient|Pytest recomputes deterministic scores, queries and paired evidence. Private full run independently checked.|
|A15|Confirmed for V2 · only ingestion persisted a table|panel.ingest · no active report SQL|analytics.analyse and reconcile run four queries per cell. Duplicate-grain and two-event fixture passed.|
|A16|Confirmed · build and lint only|web/package.json · no automated render checks|web/checks.mjs tests contract, selection and rendering. Three passed.|
|A17|Confirmed · test_lab and test_registry failed without .git|afrie/experiments.register · mandatory git lookup|afrie/revision.revision records unversioned. Archive suite passed.|
|A18|Partially confirmed · shared dependencies still required|__main__.main, stress.study · crisis replay and generators|Kept required shared modules and V1 tag. Removed legacy challenger from active stress path. Archive tests passed.|
|A19|Partially confirmed · terse variable names|management.policies, statistics.compare · timing hard to follow|Named cutoffs, shadows, loss reference and paired differences. Lineage exercise and tests document offsets.|
|A20|Partially confirmed · ranking could imply superiority|README and Risk.tsx · descriptive rank given prominence|Report selection, effects, Holm family and misses. Browser and claim recheck passed.|
