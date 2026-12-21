# Model card · five-session volatility

Intended use is forecast comparison and reliability research. The outcome is annualised root mean squared daily return over the next five observed sessions. The proxy omits intraday movements. Decimal 0.10 means 10%. Results do not estimate expected returns.

Historical RMS uses 22 observations. EWMA uses 0.94 decay. Zero-mean GARCH(1,1) fits percentage returns, then converts the average conditional variance forecast back to decimal volatility. OLS uses 1/5/22-session RMS. Standardised Ridge uses alpha 10. Histogram boosting uses 40 iterations, seed 7, no early stopping. The latter two add five-session momentum and downside RMS. Extended feature snapshots are separate. Model fits exclude immature labels. Recursive variance updates are distinct from parameter refits.

Volatility predictions are clipped at 1e-6. QLIKE uses a 1e-12 variance floor. Nonconvergence stops the run. Empirical bands use past absolute errors. Coverage is measured, never guaranteed. Serial dependence, heavy tails, selection, source revisions and repeated alerts limit inference. The simulated policy engine cannot deploy models or execute trades. See SCIENTIFIC_PROTOCOL.md and RESULTS.md.
