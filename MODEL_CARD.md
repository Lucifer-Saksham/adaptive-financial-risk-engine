# Model card · V3

Research use only. Compare volatility forecasts and management decisions on three related retrospective FX series. Use GARCH, EWMA and Ridge as references. Original Extended is a failure diagnostic. LogExtended remains vulnerable to extreme inputs. Bands undercovered and the performance gate made no FX updates. Human review is required before reusing the data or changing the snapshot. No automated investment decisions.

[Protocol](docs/V3_PROTOCOL.md) · [Results and limitations](docs/V3_RESEARCH.md) · [Verification](docs/V3_FINAL_VERIFICATION.md)

---

## Historical record through V2.1

# Model card · five-session volatility

Intended use is forecast comparison and reliability research. The outcome is annualised root mean squared daily return over the next five observed sessions. The proxy omits intraday movements. Decimal 0.10 means 10%. Results do not estimate expected returns.

Historical RMS uses 22 observations. EWMA uses 0.94 decay. Zero-mean GARCH(1,1) fits percentage returns, then converts the average conditional variance forecast back to decimal volatility. OLS uses 1/5/22-session RMS. Standardised Ridge uses alpha 10. Histogram boosting uses 40 iterations, seed 7, no early stopping. The latter two add five-session momentum and downside RMS. Extended feature snapshots are separate. Model fits exclude immature labels. Recursive variance updates are distinct from parameter refits.

Volatility predictions are clipped at 1e-6. QLIKE uses a 1e-12 variance floor. Nonconvergence stops the run. Empirical bands use past absolute errors. Coverage is measured, never guaranteed. Serial dependence, heavy tails, selection, source revisions and repeated alerts limit inference. The simulated policy engine cannot deploy models or execute trades. See SCIENTIFIC_PROTOCOL.md and RESULTS.md.

## V2
The ten point specifications are Historical, EWMA, GARCH, GJR-t, HAR, Ridge, Boost, Extended, Regime and Transfer. See docs/V2_RESEARCH.md for outcomes. Model definitions are in afrie/v2/forecast.py and econometrics.py. V2 adds a Student-t negative-shock term, extended Ridge predictors, state-augmented Ridge and foreign-trained Ridge. Core RMS windows and alpha remain fixed. EWMA uses pandas adjust=False. Conditional percentiles are separate gradient-boosting fits with 45 iterations, 10 leaves, no random validation split. All models train on the same eligible dates after an 85-row feature warmup. No hyperparameter search was conducted. The transfer source is alphabetical among the other two currencies. Common evaluation endpoints keep hanging labels out of the comparison.

Error drift and state-conditioned performance are retrospective. Forecast origin filters never relabel a trained model. No production retraining, order submission or financial account access is supported.
