# Release evidence and limits

|Phase|Evidence|Scope|
|---|---|---|
|0 Audit|V1 tag, docs/V2_PROTOCOL.md|Original incomplete planning text preserved privately|
|1 Data|panel.py, test_ingest|Three aligned ECB quotes. Full download with incremental comparison. Publication calendar gaps include holidays|
|2 Forecasting|signals.py, forecast.py, econometrics.py|12 cohorts, 1500 common origins each, 10 forecasts per origin. Failures abort with a diagnostic|
|3 Probability|uncertainty.py, test_horizon|Conditional and empirical bands. No exchangeability claim|
|4 States|states.py, test_causal|Fixed forward filter. No smoothed states|
|5 Management|management.py, reliability.py, test_future_invariance and V1 rollback tests|Simulated decisions. Shared proxy alarms, review costs exclude upstream fitting|
|6 Risk|portfolio.py, tails.py, test_portfolio|Long-only FX allocations, 21-session refresh. No interest, leverage, fees or trading|
|7 Stress|stress.py, 500 scenario paths|Paired seeds. Synthetic portfolio shocks distinct from observed outcomes|
|8 Statistics|statistics.py, docs/V2_RESEARCH.md|Exploratory comparisons, block and seed intervals. No multiplicity-adjusted winner claims|
|9 Product|web/src, docs/v2|Desktop 1440×960, laptop 1100×768 and mobile 390×844. All ten views inspected. Controls checked for horizon, model, currency, rotation, 2D fallback, fullscreen, playback, palette, scenario and allocation|
|10 Release|.github/workflows/test.yml, publish.py|Client-only GitHub Pages. Manual content and source-rights review plus digest and schema checks|

## Boundaries
V2 retains the original research engine. No new always-on API, deep networks, public training endpoint or arbitrary asset uploads. A client-side response contract suffices for these bounded results. The surface uses projected SVG polygons with user rotation and a tabular alternative. Charts aggregate five origins, while metrics use individual forecasts. Risk controls present fixed researched portfolios rather than custom security selection.

No independent equity rights were established. Treasury closing rates and BLS series need separate release-time and vintage treatment before an FX close. No fabricated historical values. No verified point-in-time dataset. Static evidence must be reviewed again before a refreshed snapshot can be published. The publication verifier is a safeguard and cannot independently determine licensing.

## Verification
Native Apple Silicon CPython 3.12.15, Node 22.20.0. The local suite passed 30 tests, Ruff and pip check. npm audit reported zero known vulnerabilities at build time. Vite reports nonfatal client-directive warnings from Lucide on this client-only build. Retain checks when upgrading. The snapshot command is not a general-purpose public export endpoint.
