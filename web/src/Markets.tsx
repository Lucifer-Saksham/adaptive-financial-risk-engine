import { Distribution, StateStrip } from "./Graphics";
import { lazy, Suspense, useState } from "react";
import { assets, horizons, pct, num, type Data, type Market } from "./data";
import { Chart } from "./Chart";
const Surface = lazy(() => import("./Surface"));

export function Stats({ values }: { values: Record<string, string | number> }) {
  return (
    <div className="stats">
      {Object.entries(values).map(([k, v]) => (
        <div key={k}>
          <small>{k}</small>
          <strong>{v}</strong>
        </div>
      ))}
    </div>
  );
}
export function Table({
  headers,
  rows,
}: {
  headers: string[];
  rows: (number | string)[][];
}) {
  return (
    <div className="scroll">
      <table>
        <thead>
          <tr>
            {headers.map((k) => (
              <th key={k}>{k}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              {r.map((v, j) => (
                <td key={j}>{v}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
export function Tabs({
  labels,
  active,
  choose,
}: {
  labels: string[];
  active: string;
  choose: (x: string) => void;
}) {
  return (
    <div className="tabs">
      {labels.map((k) => (
        <button aria-pressed={active === k} key={k} onClick={() => choose(k)}>
          {k}
        </button>
      ))}
    </div>
  );
}
function Ranking({
  m,
  model,
  pick,
}: {
  m: Market;
  model: string;
  pick: (s: string) => void;
}) {
  const [zone, set] = useState("All");
  const key =
    zone === "All" ? "qlike" : zone === "Normal" ? "normal" : "stress";
  const list = Object.entries(m.models).sort((a, b) => a[1][key] - b[1][key]);
  return (
    <section className="panel ranks">
      <div className="line">
        <h2>Model ranking</h2>
        <select
          aria-label="Regime"
          value={zone}
          onChange={(e) => set(e.target.value)}
        >
          {Object.keys(m.zones).map((v) => (
            <option key={v}>{v}</option>
          ))}
        </select>
      </div>
      <div className="line">
        <small>
          {zone} · {m.zones[zone].n} origins
        </small>
        <small>QLIKE ↓</small>
      </div>
      {list.map(([k, v], i) => (
        <button
          className={"rank " + (model === k ? "active" : "")}
          key={k}
          onClick={() => pick(k)}
        >
          <span>{String(i + 1).padStart(2, "0")}</span>
          {k}
          <i>
            <b style={{ width: (100 * v[key]) / list.at(-1)![1][key] + "%" }} />
          </i>
          <code>{num(v[key])}</code>
        </button>
      ))}
    </section>
  );
}
export function Markets({
  d,
  a,
  h,
  m,
  model,
  pick,
  page,
}: {
  d: Data;
  a: string;
  h: number;
  m: Market;
  model: string;
  pick: (x: string) => void;
  page: number;
}) {
  const [span, range] = useState("1Y"),
    [other, set] = useState("Historical");
  const [bandMode, bandChoice] = useState("Quantiles");
  const visible =
    span === "All" ? 300 : span === "3Y" ? 156 : span === "1Y" ? 52 : 26;
  const rows = m.series.slice(-visible),
    end = rows.at(-1)!,
    score = m.models[model];
  const zone = m.zones.All;
  if (page === 2)
    return (
      <>
        <Stats
          values={{
            "Nominal band": "90%",
            "Observed coverage": pct(zone.coverage),
            "Rolling coverage": pct(zone.rolling_coverage),
            "Pinball loss": num(zone.pinball),
          }}
        />
        <Tabs
          labels={["Quantiles", "Rolling residuals"]}
          active={bandMode}
          choose={bandChoice}
        />
        <Chart
          rows={
            bandMode === "Quantiles"
              ? m.series
              : m.series.filter((r) => r.lower !== null)
          }
          keys={
            bandMode === "Quantiles"
              ? ["low", "high", "actual"]
              : ["lower", "upper", "actual"]
          }
          title={
            bandMode === "Quantiles"
              ? "Conditional 5th–95th percentiles"
              : "Mature residual interval"
          }
          band
          caption="Five-origin means for display. Nominal coverage is not guaranteed."
        />
        <Distribution rows={m.series} />
        <section className="panel">
          <h2>Calibration by filtered state</h2>
          <Table
            headers={[
              "Regime",
              "Origins",
              "Coverage",
              "Width",
              "Lower miss",
              "Upper miss",
              "Rolling band",
            ]}
            rows={Object.entries(m.zones).map(([k, v]) => [
              k,
              v.n,
              ...[
                v.coverage,
                v.width,
                v.below,
                v.above,
                v.rolling_coverage,
              ].map((x) => pct(x)),
            ])}
          />
          <small>
            Rolling bands use the last 125 matured absolute Ridge errors.
            Initial warmup excluded.
          </small>
        </section>
      </>
    );
  if (page === 3)
    return (
      <>
        <Stats
          values={{
            "Latest mean stress": pct(+end.stress!),
            "Stress origins": m.zones.Stress.n,
            "State changes": m.transitions,
            Persistence: pct(m.persistence),
          }}
        />
        <StateStrip rows={m.series} />
        <Chart
          rows={m.series}
          keys={["stress"]}
          title="Filtered stress probability"
          caption="Forward filter only · two Gaussian scales, trailing 252-session normalisation and a fixed transition prior. Stress threshold 65%."
        />
        <Chart
          rows={m.series}
          keys={["Regime", "Ridge"]}
          title="State-augmented vs base Ridge"
          compact
        />
      </>
    );
  return (
    <>
      <Stats
        values={{
          [model + " forecast"]: pct(+end[model]!),
          Realised: pct(+end.actual!),
          "Full QLIKE": num(score.qlike),
          "Full MAE": pct(score.mae),
          "Stress probability": pct(+end.stress!, 1),
        }}
      />
      <div className="tools">
        <Tabs labels={["6M", "1Y", "3Y", "All"]} active={span} choose={range} />
        <small>Chart window · five-origin means</small>
        {page === 1 && (
          <select
            aria-label="Comparison model"
            value={other}
            onChange={(e) => set(e.target.value)}
          >
            {Object.keys(m.models).map((k) => (
              <option key={k}>{k}</option>
            ))}
          </select>
        )}
      </div>
      <div className="split">
        <Chart
          title={"EUR/" + a + "  ·  Annualised volatility"}
          rows={rows}
          keys={
            page === 1 && other !== model
              ? [model, "actual", other]
              : [model, "actual"]
          }
          caption="Each point averages five consecutive forecast origins. Hover or use arrow keys to inspect."
        />
        <Ranking m={m} model={model} pick={pick} />
      </div>
      {page === 0 ? (
        <section className="panel">
          <div className="line">
            <h2>Currency monitor</h2>
            <small>Last five origins · EUR base</small>
          </div>
          <Table
            headers={[
              "Instrument",
              model,
              "Realised",
              "Stress",
              "Full QLIKE",
              "Lowest loss",
            ]}
            rows={assets.map((asset) => {
              const b = d.markets[asset + "-" + h],
                r = b.series.at(-1)!;
              return [
                "EUR / " + asset,
                pct(+r[model]!),
                pct(+r.actual!),
                pct(+r.stress!),
                num(b.models[model].qlike),
                Object.keys(b.models)[0],
              ];
            })}
          />
        </section>
      ) : (
        <>
          <section className="panel">
            <h2>Paired evidence · full cohort</h2>
            <Table
              headers={[
                "Model",
                "MAE",
                "RMSE",
                "QLIKE gain 95% interval",
                "Fit + predict",
              ]}
              rows={Object.entries(m.models).map(([k, v]) => [
                k,
                pct(v.mae),
                pct(v.rmse),
                v.ci.map((x) => num(x)).join(" to "),
                m.seconds[k] ? num(m.seconds[k], 3) + " s" : "Recursive",
              ])}
            />
            <small>
              Gain over historical RMS. Circular blocks of 40 sessions. Transfer
              training quote: EUR/{m.transfer}.
            </small>
          </section>
          <Suspense fallback={<p>Preparing surface…</p>}>
            <Surface
              matrix={horizons.map((n) =>
                d.markets[a + "-" + n].series
                  .slice(-visible)
                  .map((v) => +v[model]!),
              )}
              labels={horizons.map(String)}
              title="Forecast term structure"
              axis="Rows: 1, 5, 10, 20 sessions · columns: chronological groups · height: annualised forecast"
            />
          </Suspense>
        </>
      )}
    </>
  );
}
