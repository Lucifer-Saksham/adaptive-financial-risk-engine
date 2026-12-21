# Interview guide

Suggested résumé bullets, scoped to this release

- Built a Python volatility research workstation comparing six models on 1,782 retrospective EUR/USD forecast origins with purged walk-forward evaluation, DuckDB, Parquet and Plotly.
- Evaluated drift alarms across seven synthetic scenarios and 30 seeds per scenario, including shadow-model rollback and explicit missed detections.

## Questions to prepare

**Why can GARCH win QLIKE and lose MAE?** The former scores variance ratios and penalises underestimated spikes strongly. The latter measures absolute volatility deviations.

**Why delay labels?** A close-t forecast uses outcomes through t+5. At decision t only origins through t−5 are eligible. Test this by changing later returns and verifying earlier predictions.

**Why did adaptation fail to improve FX?** No review passed the persistence gate. Reporting equality with static is essential. A lower threshold might increase false alarms and would require a new validation design.

**What would you improve?** Pre-register another untouched period, audit missing sessions against publication calendars, add verified vintage data and estimate sensitivity to block length and cooldown.
