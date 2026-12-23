# Data sources · V3

V3 retains the same ECB digest and orientation. The private archive and predictions remain excluded. Public derivatives include grouped metrics, the worst Extended loss and transformed annualised risk values for each cohort, plus seed summaries. Portfolio FX backtests use reciprocal returns. Controlled shocks are synthetic.

[Protocol](docs/V3_PROTOCOL.md) · [Results and limitations](docs/V3_RESEARCH.md) · [Verification](docs/V3_FINAL_VERIFICATION.md)

---

## Historical record through V2.1

# Provenance and permitted use

## EUR/USD · retrospective
Source: [European Central Bank reference rates](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html). [ECB copyright conditions](https://www.ecb.europa.eu/services/using-our-site/disclaimer/html/index.en.html) permit free use with attribution and disclosure of changes. AFRIE interprets that general permission as covering local statistical modelling. It is not an explicit ML endorsement. All FX charts and findings are modified by AFRIE using consecutive USD per EUR log differences, annualisation and statistical estimation. The ECB provides the original data free of charge. No ECB affiliation. No raw rates or model weights are distributed.

The recorded archive SHA256 is 2886679315f94db40bae4b14f1f958010ecb2caa102caa09bf91cc05ea211238. It contains 7,162 observations, 1999-01-04 through 2026-12-21. Downloads may change. Compare the printed hash before attempting exact reproduction. Local retrieval time comes from archive modification time. Historical publications and revisions are not reconstructed. Sessions follow available observations. Official reference rates are not execution prices.

## Other inputs
The [French library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) daily archive contained 26,360 date rows from 1926-07-01 to 2026-10-30. Columns were Mkt-RF, SMB, HML and RF. Inspection only. Broad US simple return would be (Mkt-RF + RF)/100. Independent ML and downstream distribution are not assumed. No US equity forecasts, NSE, ETFs, macro series or unofficial feeds are included. Macro revision handling is tested on fixtures only.

Simulations use no downloaded data. They are research controls. Portfolio experiments are synthetic, long-only and rebalanced daily in a common currency without fees. The MIT license applies to original software. External data and dependencies retain their respective terms.

## V2
The same ECB archive contains aligned GBP and JPY reference rates in addition to USD. Quotes are foreign currency units per EUR. The retrospective research panel uses consecutive published observations. No official calendar is imputed. Missing weekday diagnostics include holidays. Real-time releases and vintages remain unknown. Archive hashes identify versions. Refresh compares new and revised rows and builds a separate immutable snapshot when bytes change. Refresh downloads a full archive, not a delta feed.

The public resource contains transformed five-origin averages, study statistics, weekly crisis summaries and simulation outputs. It includes no original rate table or fitted parameters. Source: European Central Bank. The numerical transformations are AFRIE's own. Review is pinned to one source digest. Local reruns write only to the private snapshot directory. Official Treasury and BLS candidates are documented in the protocol, but no versioned macro alignment has been approved. No equities are used.
