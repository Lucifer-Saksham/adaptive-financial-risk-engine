import { bin, extent } from "d3-array";
import { useState, useEffect } from "react";
import { pct, num, type Point, type Data, assets } from "./data";
export function Monitor({
  d,
  h,
  model,
  asset,
  choose,
}: {
  d: Data;
  h: number;
  model: string;
  asset: string;
  choose: (x: string) => void;
}) {
  return (
    <div className="monitor">
      {assets.map((a) => {
        const rows = d.markets[a + "-" + h].series.slice(-36);
        const v = rows.map((r) => +r[model]!);
        const [lo, hi] = extent(v) as [number, number];
        const path = v
          .map((p, i) => i * 3 + "," + (31 - ((p - lo) * 28) / (hi - lo || 1)))
          .join(" ");
        return (
          <button key={a} aria-pressed={a === asset} onClick={() => choose(a)}>
            <span>
              EUR<span className="slash">/</span>
              {a}
              <small>
                {h}D · {model}
              </small>
            </span>
            <svg
              width="106"
              height="34"
              viewBox="0 0 106 34"
              aria-label={"Last 36 " + a + " groups"}
            >
              <polyline
                points={path}
                fill="none"
                stroke="currentColor"
                strokeWidth="1.5"
              />
            </svg>
            <b>{pct(v.at(-1)!)}</b>
          </button>
        );
      })}
    </div>
  );
}
export function Distribution({ rows }: { rows: Point[] }) {
  const bins = bin().thresholds(24)(rows.map((r) => +r.actual!));
  const [i, show] = useState(0);
  const peak = Math.max(...bins.map((b) => b.length));
  return (
    <section className="panel">
      <div className="line">
        <h2>Realised volatility distribution</h2>
        <code>
          {pct(bins[i]?.x0 ?? 0, 1)} – {pct(bins[i]?.x1 ?? 0, 1)} ·{" "}
          {bins[i]?.length ?? 0} groups
        </code>
      </div>
      <div className="hist">
        {bins.map((b, j) => (
          <button
            key={j}
            className={i === j ? "selected" : ""}
            onPointerEnter={() => show(j)}
            onFocus={() => show(j)}
            onClick={() => show(j)}
            aria-label={
              pct(b.x0!) +
              " to " +
              pct(b.x1!) +
              ", " +
              b.length +
              " observations"
            }
          >
            <i style={{ height: pct(b.length / peak) }} />
          </button>
        ))}
      </div>
      <div className="line">
        <small>{pct(bins[0].x0!)}</small>
        <small>{pct(bins.at(-1)!.x1!)}</small>
      </div>
      <small>
        Observed distribution of 300 five-origin means, not a predictive
        density. Select a bar to inspect its count.
      </small>
    </section>
  );
}
export function StateStrip({ rows }: { rows: Point[] }) {
  const [focus, set] = useState("");
  useEffect(() => {
    const cb = (e: Event) => set((e as CustomEvent).detail || "");
    window.addEventListener("afrie-cursor", cb);
    return () => window.removeEventListener("afrie-cursor", cb);
  }, []);
  const active = rows.find((r) => r.date === focus) ?? rows.at(-1)!;
  return (
    <section className="panel">
      <div className="line">
        <h2>Stress timeline</h2>
        <code>
          {active.date} · {pct(+active.stress!)}
        </code>
      </div>
      <div
        className="strip"
        onPointerLeave={() =>
          window.dispatchEvent(
            new CustomEvent("afrie-cursor", { detail: null }),
          )
        }
      >
        {rows.map((r) => (
          <i
            key={r.date}
            onPointerEnter={() =>
              window.dispatchEvent(
                new CustomEvent("afrie-cursor", { detail: r.date }),
              )
            }
            style={{
              opacity: 0.12 + 0.88 * +r.stress!,
              outline: r.date === focus ? "1px solid var(--text)" : "",
            }}
          />
        ))}
      </div>
      <small>
        Darker intensity indicates higher average stress probability across five
        origins. Inspect either chart to link dates.
      </small>
    </section>
  );
}
export function Matrix({
  values,
  correlation,
}: {
  values: number[][];
  correlation: boolean;
}) {
  const top = correlation ? 1 : Math.max(...values.flat().map(Math.abs));
  return (
    <table className="matrix">
      <thead>
        <tr>
          <th />
          {assets.map((a) => (
            <th key={a}>{a}</th>
          ))}
        </tr>
      </thead>
      <tbody>
        {values.map((row, i) => (
          <tr key={i}>
            <th>{assets[i]}</th>
            {row.map((v, j) => (
              <td
                key={j}
                style={{
                  background:
                    "color-mix(in srgb, " +
                    (v < 0 ? "var(--gold)" : "var(--green)") +
                    " " +
                    (Math.abs(v) * 45) / top +
                    "%, var(--paper))",
                }}
              >
                {num(v, correlation ? 2 : 4)}
              </td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
}
