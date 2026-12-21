# V2 · design and preregistered comparisons

V1 tag v1.0.0 at 69665e1 passed 19 native tests and Linux CI. Recounted 7162 aligned rates, 41436 forecast rows and 210 expanded simulations. Verified browser COVID window (62 origins). V1 uses close-t log returns through t and shifts loss five observations. Policy validation uses eligible outcomes and rollback restores only subsequent predictions. Weaknesses include one fixed horizon, adjacent-window alarms with dependent observations, synthetic-only portfolio, comparison candidates refitted after validation, V1 scenario pairing and no authenticated vintage history. Preserve V1 as a separate benchmark. Its FX adaptive policy made zero promotions.

## Decisions
React, TypeScript and Vite consume a bounded, schema-validated static response built by Python. This avoids a paid server, arbitrary inputs and running fits in the browser. Retain Streamlit. Prefer CSS and native SVG for linked charts, perspective meshes and reduced motion, without GPU or proprietary libraries. Keep existing Python lock. Use archive replay only. Never publish raw levels, dates paired with rates, fitted weights or private manifests. Export separately reviewed transformed research summaries and synthetic demo series. No external equities until use is documented. Treasury interest-rate and BLS inputs require vintage and release reconciliation. French and NSE gates remain closed.

## Protocol
Freeze 2020 onward for descriptive comparisons only. Use latest 1,500 common origins ending 20 observations before the archive end. Horizons 1, 5, 10, 20. Expanding folds every 125 sessions. At origin t train through t−h. Use filtered stress evidence from trailing returns only. Estimate Student-t asymmetric volatility with a symmetric innovation law. Quantile fits target 5% and 95%, sorted to prevent crossing. Empirical calibration updates only with mature errors. Use chronological QLIKE, MAE and paired circular blocks of 40 sessions. No tuning against results. All comparisons exploratory, no familywise discovery claims. Use fresh synthetic seeds 2000–2049 paired by scenario, separate from 500–519 calibration. Statistical unit is a seed.

|Question and hypothesis|Comparator and decision measure|
|---|---|
|1 Forecast rankings vary by horizon|All three ECB quotes, QLIKE vs trailing RMS, paired intervals|
|2 Tails and leverage help during stress|GJR-t vs Gaussian GARCH stress QLIKE|
|3 Causal state improves forecasts|Augmented vs fixed Ridge QLIKE and persistence|
|4 Intervals deteriorate under stress|Coverage vs 90%, width and pinball by state|
|5 Drift precedes deterioration|Alarm precision vs underlying error-event prevalence|
|6 Adaptive refits help|Static vs periodic vs triggered loss and fit count|
|7 Dynamic blending helps|Mature-loss weighting vs simple blend|
|8 Transfer works|Foreign-trained vs local Ridge on identical dates|
|9 Extra features help|Extended vs core Ridge on identical folds|
|10 Shrinkage stabilises risk|Portfolio tail exceptions, independence and stress error|

Lower paired loss is descriptive improvement. Require a paired interval excluding zero before claiming robust improvement for any single prespecified contrast. Shared EUR exposures limit generalisation. Stress is a proxy, not an observed economic label. No claims of formal exchangeability or institutional readiness.

## Sources and feasibility
- [arch asymmetric models](https://arch.readthedocs.io/en/latest/univariate/univariate_volatility_modeling.html)
- [Ledoit–Wolf](https://scikit-learn.org/stable/modules/generated/sklearn.covariance.LedoitWolf.html)
- [Quantile regression](https://scikit-learn.org/stable/auto_examples/ensemble/plot_gradient_boosting_quantile.html)
- [ECB terms](https://www.ecb.europa.eu/services/using-our-site/disclaimer/html/index.en.html)
- [BLS use](https://www.bls.gov/bls/linksite.htm)
- [Treasury data](https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics)
- [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages)
- [Streamlit hosting](https://docs.streamlit.io/deploy/streamlit-community-cloud)

