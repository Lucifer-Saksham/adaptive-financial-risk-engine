# AFRIE 3 · When does a more complex risk model help?

**One EUR/JPY forecast accounted for 97.4% of a model's one-session loss.** A positive variance specification reduced the mean from 85.70 to 1.58, yet none of twelve observed leaders clearly separated from the runner-up. A performance alarm made no updates on the FX sample. Both results matter when deciding whether extra complexity is worth maintaining.

[Open the workstation](https://lucifer-saksham.github.io/adaptive-financial-risk-engine/) · [Paper](docs/V3_RESEARCH.md) · [Protocol](docs/V3_PROTOCOL.md) · [Audit matrix](docs/V3_AUDIT_RESOLUTION.md) · [Verification](docs/V3_FINAL_VERIFICATION.md) · [Interview exercises](docs/INTERVIEW.md)

## Inspect the evidence

1. In Volatility forecasts select EUR/JPY and 1D. Compare Extended and LogExtended at the worst origin. The main chart averages five origins. The failure panel uses the individual forecast.
2. In Probability bands select EUR/GBP and 20D. Compare 73.8% empirical coverage with the nominal 90% and read the interval widths.
3. In Adaptive policies inspect the event ledger. In Stress testing switch between stable and shock. Compare misses and conditional delay before interpreting the improvement in loss.

## Architecture and methods

The Python pipeline checks the ECB archive, writes private Parquet tables, fits chronological models and scores mature outcomes. DuckDB independently joins predictions and targets, ranks losses, attributes extremes, checks regime coverage and reconciles policy costs. A reviewed JSON file drives ten React/TypeScript views on GitHub Pages. No server performs public model fitting.

Three foreign-currency quotes per euro share 1,500 dates at four observed-session horizons. These 18,000 quote–horizon origins overlap. Annualised variance is 252 times the forward mean squared decimal log return. Loss differences use log forecast variance plus realised variance divided by forecast variance. Block intervals and Holm adjustment address dependence and multiple comparisons subject to the assumptions in the paper.

## Reproduction

Use Python 3.12 and Node 22.20.0 in a clean checkout. The fixture tests and demo need no data download.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements.lock
export LOKY_MAX_CPU_COUNT=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -m pip check
ruff check afrie tests
python -m pytest -q
python -m afrie.v2.publish
(cd web && npm ci --ignore-scripts && npm test && npm run lint && npm run build)
python -m http.server 8000 --bind 127.0.0.1 --directory web/dist
```

Open [localhost](http://127.0.0.1:8000). The original Mac launcher also serves the compiled project. For a full study put an authorised matching ECB ZIP at private/ecb.zip. The historical package name remains afrie.v2 for compatibility. From the repository root run

```sh
python -m afrie.v2 all
python -m afrie.v2.recheck
```

The full run uses the exact [source digest](DATA_SOURCES.md), rejects changed snapshots and writes private/v3 under that digest. The recheck compares private predictions to the committed publication. Runtime measurements can change. The public checksum pins the reviewed file only. A new download may differ and cannot reproduce this study without the original archive.

## Scope

ECB reference information is available free from the [European Central Bank](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html) and was transformed by AFRIE. Historical publication times are unknown. No live prices, trading signals, execution, external holdout, investment advice or institutional validation. This is AI-assisted research software. See the [model card](MODEL_CARD.md), [V2 study](docs/V2_RESEARCH.md) and [release history](https://github.com/Lucifer-Saksham/adaptive-financial-risk-engine/releases).
