# AFRIE · Quantitative Risk Workstation

[Open the live workstation](https://lucifer-saksham.github.io/adaptive-financial-risk-engine/) · [Research report](docs/V2_RESEARCH.md) · [Walkthrough](docs/V2_GUIDE.md) · [V1 archive](https://github.com/Lucifer-Saksham/adaptive-financial-risk-engine/tree/v1.0.0)

AFRIE investigates when a volatility forecast is useful, when its uncertainty estimates break down and whether retraining helps. The public workstation runs entirely in the browser using a precomputed research snapshot.

![AFRIE V2 market intelligence, ECB reference rates transformed by AFRIE](docs/v2.1/d0.jpg)

## Explore version 2.1

Select a quote in the market strip, drag over a period of interest and inspect the same date across linked plots. Compare conditional quantiles with rolling residual bands. The distribution counts groups of five forecast origins. The scorecards retain their full evaluation samples.

[Before and after · all ten workspaces](docs/V2_1_DESIGN.md) · [Interview guide and résumé bullets](docs/V2_GUIDE.md#interview-preparation)

## What changed

| |V1|V2|
|---|---|---|
|Research markets|EUR/USD|EUR/USD, EUR/GBP, EUR/JPY|
|Forecasting|6 five-session benchmarks|10 point specifications × 4 horizons, plus conditional quantiles|
|Reliability|Static, scheduled and adaptive|7 policies, filtered regimes, mature signals and shadow rollback|
|Portfolio|Two synthetic assets|Three real currency exposures, contribution breakdown, simulated tails and exception tests|
|Interface|8 Streamlit pages|10 React workspaces, command palette, rotating surfaces, keyboard charts and light/dark modes|

**Results.** GJR-t led nine of twelve asset–horizon comparisons. The 90% quantile band covered only 73.8% of EUR/GBP 20-session observations. Dynamic weighting barely improved on equal weights. The [technical report](docs/V2_RESEARCH.md) preserves failures, effect sizes and limitations. The previously observed USD period is exploratory. No live trading or investment advice.

## Start in under a minute with the included snapshot

With Node 22.20 or compatible and npm, run from the repository root

```sh
cd web
npm ci --ignore-scripts
npm run dev
```

Open the loopback URL printed by Vite. For a production build use `npm run build`. On Mac, double-click **Open AFRIE V2.command** to build if necessary and serve locally. The original **Open AFRIE.command** starts V1 with a Python environment.

## Research reproduction

From the repository root with Python 3.12 and Git

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements.lock
export LOKY_MAX_CPU_COUNT=1
python -m pip check
ruff check afrie tests
python -m pytest -q
python -m afrie.v2.publish
```

To regenerate local results, run `python -m afrie.v2 all`. This can download the approved ECB archive and performs the full CPU study. Individual stages in order are `ingest`, `fit`, `stress`, `report`. The optional `--refresh` checks the current archive for additions and revisions. A full rerun writes under private/v2/&lt;source digest&gt; and does not update the website. A changed source hash, environment or clock can change results and timing. To reproduce the same financial dates, supply the matching archive at private/ecb.zip. Neither private files nor trained artifacts are required to explore the published results.

## Architecture

```mermaid
flowchart LR
  A[ECB archive] --> B[Validated quote panel]
  B --> C[DuckDB and Parquet]
  C --> D[Causal features and h-session targets]
  D --> E[Purged chronological fits]
  E --> F[Quantiles and policy replay]
  B --> G[EUR portfolio and tail risk]
  H[Paired synthetic shocks] --> I[Research report]
  F --> I
  G --> I
  I --> J[Reviewed aggregate snapshot]
  J --> K[Zod contract]
  K --> L[React workstation]
```

Python owns the research calculations. The client selects and visualises results. Static hosting avoids public model execution, data credentials and always-on compute. The Python package lives in afrie/v2, browser source in web/src and scientific tests in tests. The GitHub Actions workflow checks the environment, export structure, numerical invariants and production build. The public branch gh-pages contains only the compiled application and approved data.

[Research design](docs/V2_PROTOCOL.md) · [Compliance and limitations](docs/V2_ACCEPTANCE.md) · [Data provenance](DATA_SOURCES.md) · [Model card](MODEL_CARD.md) · [Technical interview guide](docs/V2_GUIDE.md) · [V1 results](RESULTS.md)

## Attribution

Source: [European Central Bank](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html). AFRIE modifies the freely available reference rates using log differences, annualisation, statistical models and reciprocal currency exposure. Results and images are retrospective and are not endorsed by the ECB. See [terms](https://www.ecb.europa.eu/services/using-our-site/disclaimer/html/index.en.html). Original software is MIT licensed. Third-party assets retain their own [notices](web/public/NOTICES.txt).
