import { useEffect, useState } from "react";
import { num, pct, type Data, type Market } from "./data";
import { Chart } from "./Chart";
import { Stats, Table, Evidence } from "./Markets";
export function Reliability({
  d,
  page,
  m,
}: {
  d: Data;
  page: number;
  m: Market;
}) {
  const [event, select] = useState("COVID disruption"),
    [playing, play] = useState(false),
    [progress, seek] = useState(100);
  const [signal, set] = useState("error");
  const rows = d.crises[event];
  useEffect(() => {
    if (!playing) return;
    const id = setInterval(
      () => seek((v) => Math.min(100, v + 100 / rows.length)),
      300,
    );
    return () => clearInterval(id);
  }, [playing, event]);
  useEffect(() => {
    if (progress >= 100) play(false);
  }, [progress]);
  if (page === 4)
    return (
      <>
        <div className="tools">
          <select
            aria-label="Historical event"
            value={event}
            onChange={(e) => {
              select(e.target.value);
              seek(100);
              play(false);
            }}
          >
            {Object.keys(d.crises).map((v) => (
              <option key={v}>{v}</option>
            ))}
          </select>
          <button
            onClick={() => {
              if (progress >= 100) seek(0);
              play(!playing);
            }}
          >
            {playing ? "Pause" : "Play"}
          </button>
          <input
            type="range"
            aria-label="Timeline"
            value={progress}
            onChange={(e) => seek(+e.target.value)}
          />
        </div>
        <Chart
          title={event + " · EUR/USD"}
          rows={rows.slice(
            0,
            Math.max(2, Math.ceil((rows.length * progress) / 100)),
          )}
          keys={["garch", "actual", "ridge"]}
          caption="Historical ECB reference-rate replay. Weekly averages labelled by week end. Equity event dates provide context only."
        />
        <section className="panel">
          <h2>Event ledger · weekly means</h2>
          <Table
            headers={[
              "Week ending",
              "Realised",
              "GARCH",
              "Ridge",
              "Historical",
              "EWMA",
            ]}
            rows={rows
              .slice(0, Math.max(2, Math.ceil((rows.length * progress) / 100)))
              .slice(-6)
              .map((r) => [
                r.date,
                ...["actual", "garch", "ridge", "historical", "ewma"].map((k) =>
                  pct(+r[k]!),
                ),
              ])}
          />
        </section>
      </>
    );
  if (page === 5)
    return (
      <>
        <Stats
          values={{
            "Alert threshold": num(m.threshold, 2),
            "Baseline event rate": pct(m.prevalence),
            Signal: signal,
            "Flagged reviews": m.alerts[signal].count ?? 0,
          }}
        />
        <div className="tools">
          <select
            aria-label="Monitoring signal"
            value={signal}
            onChange={(e) => set(e.target.value)}
          >
            {Object.keys(m.alerts).map((k) => (
              <option key={k}>{k}</option>
            ))}
          </select>
          <small>21 vs 126 sessions · standard deviation units</small>
        </div>
        <Chart
          title="Drift evidence · 22-session RMS"
          percent={false}
          rows={m.series}
          keys={["signal_" + signal]}
          caption="Outcomes enter only after maturity. A distribution change is not necessarily forecast deterioration."
        />
        <section className="panel">
          <h2>Alert precision</h2>
          <Table
            headers={["Signal", "Flagged reviews", "Subsequent deterioration"]}
            rows={Object.entries(m.alerts).map(([k, v]) => [
              k,
              v.count!,
              v.precision == null ? "No alerts" : pct(v.precision),
            ])}
          />
          <small>
            Event: next 21-origin average Ridge QLIKE exceeds 1.5× the previous
            126 mature mean. Three consecutive readings at 21-session reviews,
            before cooldown. Input monitors RMS and error monitors its mature
            absolute error. A high score alone does not establish deterioration.
          </small>
        </section>
      </>
    );
  return (
    <>
      <Chart
        title="Management policies · annualised forecast"
        rows={m.series}
        keys={["Dynamic", "Scheduled", "Static", "Performance"]}
        caption="Dynamic weights favour lower QLIKE over the previous 63 mature forecasts. Switcher selects GJR-t above the stress threshold."
      />
      <section className="panel">
        <h2>Accuracy and cost · 1,500 origins</h2>
        <Table
          headers={[
            "Policy",
            "QLIKE",
            "MAE",
            "Promotions",
            "Rejected",
            "Rollbacks",
            "Review time",
          ]}
          rows={Object.entries(m.policies).map(([k, v]) => [
            k,
            num(v.qlike),
            pct(v.mae),
            v.updates,
            v.reject,
            v.rollback,
            v.seconds ? num(v.seconds, 3) + " s" : "—",
          ])}
        />
        <small>
          Static, Scheduled, Drift and Performance share a 756-origin
          log-variance Ridge fit. The other policies combine forecasts. Review
          time excludes shared fits. Dynamic and Switcher reuse walk-forward
          predictions.
        </small>
      </section>
      <Evidence m={m} policies />
      <section className="panel">
        <h2>Decision trail</h2>
        <Table
          headers={[
            "Decision date",
            "Policy",
            "Action",
            "Version offset",
            "Signal",
            "Budget left",
          ]}
          rows={[...m.events]
            .reverse()
            .map((v) => [
              v.date,
              v.policy,
              v.decision,
              v.version,
              num(v.score, 2),
              v.remaining,
            ])}
        />
        <small>
          Scheduled refresh every 63 sessions. Triggered candidates need three
          elevated readings and lower validation QLIKE on 40 mature origins.
          Shadow comparison may restore the incumbent.
        </small>
      </section>
    </>
  );
}
