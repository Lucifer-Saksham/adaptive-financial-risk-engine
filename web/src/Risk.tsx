import { Matrix } from "./Graphics";
import { useState } from "react";
import { num, pct, assets, type Data } from "./data";
import { Stats, Table, Tabs } from "./Markets";
import { Chart } from "./Chart";

export function Risk({ d, page }: { d: Data; page: number }) {
  const [allocation, change] = useState("Balanced"),
    [matrix, show] = useState("Correlation"),
    [scenario, scenarioSet] = useState("shock");
  const p = d.portfolios[allocation],
    s = d.stress[scenario];
  if (page === 9)
    return (
      <>
        <Stats
          values={{
            "Target cohorts": Object.keys(d.markets).length,
            "Origins per cohort": 1500,
            "Seeded paths": 500,
            Snapshot: d.snapshot.slice(0, 9),
          }}
        />
        <section className="panel">
          <div className="line">
            <h2>Cross-market results</h2>
            <a href="./research.json" download="afrie-research.json">
              Export JSON ↓
            </a>
          </div>
          <Table
            headers={[
              "Pair · horizon",
              "Lowest observed",
              "Loss",
              "Band coverage",
              "Transfer MAE",
              "Local Ridge MAE",
            ]}
            rows={Object.entries(d.markets).map(([k, m]) => [
              k,
              Object.keys(m.models)[0],
              num(Object.values(m.models)[0].qlike),
              pct(m.zones.All.coverage),
              pct(m.models.Transfer.mae),
              pct(m.models.Ridge.mae),
            ])}
          />
        </section>
        <section className="panel">
          <h2>Exploratory results · V3</h2>
          <p>
            All 12 first-versus-second loss intervals include zero. EUR/JPY
            exposed a near-zero Extended prediction. Performance never triggered
            on FX and reproduced Static.
          </p>
          <p>
            ECB reference rates, modified by AFRIE. All tests are retrospective
            and exploratory. No historical release vintage, executable quote or
            trading signal is implied.
          </p>
          <p>
            Forecast targets use annualised RMS log returns. Models train on
            fully observed labels only. Currency exposure uses reciprocal rates.
            Stress paths are simulated and share seeds across scenarios.
          </p>
          <a href="https://github.com/Lucifer-Saksham/adaptive-financial-risk-engine">
            Methods, limitations and code ↗
          </a>
        </section>
      </>
    );
  return (
    <>
      <div className="tools">
        <select
          aria-label="Allocation"
          value={allocation}
          onChange={(e) => change(e.target.value)}
        >
          {Object.keys(d.portfolios).map((k) => (
            <option key={k}>{k}</option>
          ))}
        </select>
        <small>EUR investor · daily rebalance · zero fees</small>
      </div>
      {page === 7 ? (
        <>
          <Stats
            values={{
              Volatility: pct(p.vol),
              "Max drawdown": pct(p.drawdown.portfolio),
              "Daily VaR 95%": pct(p.tail.Historical[0]),
              "Expected shortfall": pct(p.tail.Historical[1]),
              Concentration: num(p.concentration, 3),
            }}
          />
          <div className="split">
            <Chart
              rows={p.rolling.map((v, i) => ({
                date: "G" + (i + 1),
                volatility: v,
              }))}
              keys={["volatility"]}
              title="Rolling risk · 63 sessions"
              caption="Every fifth observation. Optimised weights fitted on the first 500 sessions, then evaluated over 1,000."
            />
            <section className="panel">
              <h2>Risk attribution</h2>
              {assets.map((a, i) => (
                <div className="budget" key={a}>
                  <div className="line">
                    <b>
                      {a} · {pct(p.weights[i], 1)}
                    </b>
                    <code>{pct(p.contribution[i])}</code>
                  </div>
                  <div className="meter">
                    <i style={{ width: pct(p.contribution[i] / p.vol) }} />
                  </div>
                </div>
              ))}
              <small>
                Component volatility · annualised shrinkage covariance
              </small>
            </section>
          </div>
          <div className="split">
            <section className="panel">
              <h2>One-day loss · 95%</h2>
              <Table
                headers={["Estimator", "VaR", "ES"]}
                rows={Object.entries(p.tail).map(([k, v]) => [
                  k,
                  pct(v[0]),
                  pct(v[1]),
                ])}
              />
            </section>
            <section className="panel">
              <Tabs
                labels={["Correlation", "Covariance"]}
                active={matrix}
                choose={show}
              />
              <Matrix
                correlation={matrix === "Correlation"}
                values={matrix === "Correlation" ? p.correlation : p.covariance}
              />
              <small>
                Positive values in ink blue · negative in rust. Intensity shows
                magnitude.
              </small>
            </section>
          </div>
          <section className="panel">
            <h2>Gaussian VaR backtest</h2>
            <Table
              headers={[
                "Covariance",
                "Outcomes",
                "Exceptions",
                "Rate",
                "Coverage p",
                "Independence p",
              ]}
              rows={Object.entries(p.backtest).map(([k, v]) => [
                k,
                v.n!,
                v.breaches!,
                pct(v.rate!),
                num(v.coverage_p),
                num(v.independence_p),
              ])}
            />
          </section>
        </>
      ) : (
        <>
          <section className="panel">
            <div className="line">
              <h2>Controlled scenarios</h2>
              <select
                aria-label="Scenario"
                value={scenario}
                onChange={(e) => scenarioSet(e.target.value)}
              >
                {Object.keys(d.stress).map((k) => (
                  <option key={k}>{k}</option>
                ))}
              </select>
            </div>
            <Table
              headers={["Outcome", "Mean", "95% lower", "95% upper"]}
              rows={Object.entries(s).map(([k, v]) => [
                k.replaceAll("_", " "),
                ...v.map((x) => num(x)),
              ])}
            />
            <small>
              50 paths per scenario · change at 350 except stable. Wilson
              intervals for detection and misses, path bootstrap otherwise.
              Detection means either gate fired during 12 reviews. Delay counts
              sessions among detections only. Lower and higher triggers use 80%
              and 120% of threshold. Gain is Scheduled minus Performance QLIKE
              at five sessions. Breach is a loss frequency.
            </small>
          </section>
          <Chart
            title="Student-t scenarios · cumulative wealth"
            percent={false}
            rows={p.paths[0].map((_, i) => ({
              date: "Day " + (i + 1),
              P05: p.paths[0][i],
              P95: p.paths[4][i],
              Median: p.paths[2][i],
            }))}
            keys={["P05", "P95", "Median"]}
            band
            caption="2,000 hypothetical 63-session paths, starting wealth 1. Calibrated to the selected allocation."
          />
        </>
      )}
    </>
  );
}
