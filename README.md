# AFRIE · Adaptive Financial Risk Intelligence Engine

How well can six models forecast the next five sessions of volatility, and when does retraining help? AFRIE is a local Python research workstation for retrospective EUR/USD analysis and controlled experiments with known distribution shifts.

![Market overview based on European Central Bank reference rates, transformed by AFRIE](docs/screens/0.jpg)

**Key result.** Across 1,782 retrospective EUR/USD origins from 2020, GARCH produced the lowest variance QLIKE (0.3791). EWMA produced the lowest volatility MAE (0.0240). The experimental adaptive gate never triggered on that period. [Full results and limitations](RESULTS.md)

## Run locally

Use Python 3.12 and Git. From the repository root on macOS or Linux run

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements.lock
export LOKY_MAX_CPU_COUNT=1
python -m streamlit run afrie/app.py --server.address=127.0.0.1
```

The default installation runs offline simulations. On macOS the included launcher uses the same environment. For historical views run the following from a second activated terminal and reload the dashboard.

```sh
python -m afrie.market
python -m afrie.fx_study
```

The first command retrieves the [ECB archive](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html) once. Source: European Central Bank. All FX results and screenshots are modified by AFRIE using log differences and volatility models. The original rates are freely available. Reference rates are retrospective, with no verified historical vintage or execution-price guarantee. [Source terms](DATA_SOURCES.md)

## Workstation

[Forecasting lab](docs/screens/1.jpg) · [Crisis replay](docs/screens/2.jpg) · [Health](docs/screens/3.jpg) · [Adaptive learning](docs/screens/4.jpg) · [Simulations](docs/screens/5.jpg) · [Data audit](docs/screens/6.jpg) · [Portfolio risk](docs/screens/7.jpg)

Compare models and dates, inspect delayed errors, replay crisis windows and test hypothetical allocations. Health, adaptation and portfolio screens use simulations. FX policy results are generated separately. No trading functions.

## Architecture

```mermaid
flowchart LR
  A[ECB archive] --> B[Validated rates]
  S[Seeded simulation] --> C[Causal features and separate targets]
  B --> C
  C --> D[Walk-forward forecasts]
  D --> E[Losses and model health]
  E --> F[Policy comparison and rollback]
  D --> G[Local research workstation]
  F --> G
  D --> H[DuckDB and Parquet]
```

The afrie package holds data governance, independent models and evaluation, monitoring, experiments and presentation. Tests live under tests. Local data and run stores are ignored. The dashboard never needs a trained model download.

## Reproduction and checks

```sh
python -m pip check
ruff check afrie tests
python -m pytest -q
python -m afrie.experiments
python -m afrie.report
```

The experiment command creates 15 registered runs. The report runs 210 paired simulation paths and writes runs/research.md. Full five-session labels must mature before training. Overlapping forecast errors use paired circular blocks. [Protocol](SCIENTIFIC_PROTOCOL.md) · [Model card](MODEL_CARD.md) · [Interview notes](docs/INTERVIEW.md)

## Limits and roadmap

The ECB archive evolves. Exact results require the documented checksum. US equities, Indian equities, verified historical macro vintages and a public hosted instance are outside this release. Next priorities are a new untouched evaluation period, verified publication calendars and source-specific permissions. The MIT license covers original software only. See [data provenance](DATA_SOURCES.md).
