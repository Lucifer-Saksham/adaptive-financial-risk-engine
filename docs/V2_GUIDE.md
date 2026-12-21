# Five-minute analyst walkthrough

1. [Market intelligence](v2.1/d0.jpg). Select EUR/JPY, 20D, GARCH. Switch between six months and the full display. Drag to zoom or enter dates to narrow a plot. Reset range restores its initial window. The time buttons affect the chart only. Full-sample scores always cover 1,500 forecast origins. A plotted date is the final date in a group of five, not a live forecast.
2. [Volatility forecasts](v2.1/d1.jpg). Select GJR-t and compare against Ridge. Filter the ranking to stress. Open the surface and drag horizontally or use Rotate. Its four rows are horizons, with equal row spacing, and columns are sequential five-origin groups. Use the numeric table for precise values.
3. [Probability bands](v2.1/d2.jpg). Compare GBP 20D observed coverage against the nominal 90%. Toggle Rolling residuals and inspect the histogram of grouped realisations. Check upper misses and width before drawing conclusions.
4. [Market regimes](v2.1/d3.jpg). Inspect the forward-only probability series. Compare Ridge with and without a state input.
5. [Crisis replay](v2.1/d4.jpg). Pick the 2008 window and press Play. The event timeline is a separate V1 five-session EUR/USD replay.
6. [Model reliability](v2.1/d5.jpg). Choose the miss signal. Alert precision is a retrospective diagnostic, not a probability of future failure.
7. [Adaptive policies](v2.1/d6.jpg). Find a rejected challenger or rollback in the ledger. Compare the equal and dynamic blend losses. No alert guarantee is implied.
8. [Portfolio risk](v2.1/d7.jpg). Select Risk parity and compare the fitted weights with subsequent component risk. Switch the matrix from correlation to covariance. Inspect breach counts.
9. [Stress testing](v2.1/d8.jpg). Select contagion. Compare historical exception rates against the synthetic shock, then inspect the wealth fan and the portfolio stress surface. The return grid is a separate deterministic scenario.
10. [Research audit](v2.1/d9.jpg). Download the exact reviewed research response. Use Cmd/Ctrl+K to jump to another workspace. Theme and market choices persist locally. Arrow keys inspect focused time series. Escape exits chart fullscreen.

[Dark tablet layout](v2.1/l0.jpg) · [Mobile layout](v2.1/m0.jpg)

## Interview preparation

**Plain-language introduction.** I built a system that estimates how much exchange rates may move, measures when those estimates become less trustworthy and tests whether model updates improve them. A forecast of volatility says nothing about direction.

**Why not forecast prices?** The experiment has a measurable forward risk target and established variance baselines. Its purpose is reliability, not simulated profit.

**How do you avoid leakage?** At the close of t, outcomes ending after t are unavailable. The latest eligible training origin for horizon h is t−h. A fitted scaler belongs inside each training fold. Tests perturb all later returns and compare earlier classifications, quantiles, forecasts and decisions.

**What is QLIKE?** Let u be observed variance divided by predicted variance. The score u−log(u)−1 has minimum zero at one. It penalises large underpredictions strongly. MAE instead compares volatility in decimal units. A model can win QLIKE without winning MAE.

**Why asymmetric GARCH?** The next variance is ω + (α + γ I[r<0]) r² + βv. Symmetric standardised t innovations give expected persistence α+γ/2+β. Average h conditional variances before taking the annualised square root. A negative EUR return is quote-specific, so avoid interpreting this as equity leverage.

**What makes regime probabilities causal?** Update a predicted two-state prior using only today's standardised return likelihood. Smoothing would use future observations. A filtered probability can still be poorly calibrated if the fixed transition prior is wrong.

**How does uncertainty fail?** Conditional quantiles can cross, so we order them. Dependence and changing volatility can erode empirical coverage. A very wide interval can cover almost everything. Inspect width, pinball loss and both miss directions. Rolling bands have no distribution-free promise here.

**Why a challenger and a shadow?** Validation can reject an unsuitable fit before deployment. A shadow continues the prior model after a promotion to support prospective rollback. Never replace historical forecasts with those of the eventual winner.

**How do contributions add up?** For annual covariance Σ and weights w, volatility is √(wᵀΣw). Its gradient is Σw/σ. Multiply each component by its weight and sum to recover σ. Equal contributions on the estimation sample need not stay equal later.

**How do you evaluate tails?** Historical VaR is a loss quantile. ES is the average loss at or beyond that threshold. Test exception frequency and first-order dependence separately. A high p-value alone is weak evidence in small tail samples.

**Why a static frontend?** Python owns all modelling. A reviewed, typed JSON snapshot lets visitors inspect the same results without remote code execution, cloud compute or data credentials. Tradeoffs include no arbitrary refitting or live feed. Every updated snapshot needs review.

**What is your contribution?** The data contracts, aligned comparisons, model governance, stress experiments and interactive presentation. GARCH, boosting and shrinkage are established methods. Explain the negative transfer and adaptation findings before making claims about generalisation.

## Evidence-based résumé language

- Built a React/TypeScript and Python research platform evaluating 10 volatility specifications across three ECB FX quotes, four horizons and 18,000 asset–horizon origins using purged walk-forward evaluation.
- Tested seven model-management policies and 500 seeded stress paths, with prospective rollback, empirical coverage diagnostics and Gaussian VaR exception backtests. Published a reproducible interactive demo with automated Linux checks.
