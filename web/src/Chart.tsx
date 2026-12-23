import { useEffect, useRef, useState } from "react";
import { ticks } from "d3-array";
import { Expand, Minimize, ZoomIn, ZoomOut, RotateCcw } from "lucide-react";
import { colors, num, pct, type Point } from "./data";

type Props = {
  rows: Point[];
  keys: string[];
  title: string;
  percent?: boolean;
  band?: boolean;
  compact?: boolean;
  caption?: string;
};
export function Chart(props: Props) {
  const rows = props.rows;
  return (
    <Plot
      key={[rows[0]?.date, rows.at(-1)?.date, props.title].join("/")}
      {...props}
    />
  );
}
function Plot({
  rows: all,
  keys,
  title,
  percent = true,
  band = false,
  compact = false,
  caption,
}: Props) {
  const ref = useRef<HTMLDivElement>(null);
  const [width, resize] = useState(650),
    [focus, set] = useState<string | null>(null),
    [full, expand] = useState(false);
  const [range, select] = useState([0, all.length - 1]),
    [anchor, drag] = useState<number | null>(null);
  const [start, end] = range;
  const rows = all.slice(start, end + 1);
  const dates = /^\d{4}-/.test(all[0]?.date);
  function cursor(date: string | null) {
    window.dispatchEvent(new CustomEvent("afrie-cursor", { detail: date }));
  }
  useEffect(() => {
    const obs = new ResizeObserver(([box]) =>
      resize(Math.max(180, box.contentRect.width)),
    );
    obs.observe(ref.current!);
    function link(e: Event) {
      set((e as CustomEvent<string | null>).detail);
    }
    function escape(e: KeyboardEvent) {
      if (e.key === "Escape") {
        expand(false);
        drag(null);
        cursor(null);
      }
    }
    window.addEventListener("afrie-cursor", link);
    window.addEventListener("keydown", escape);
    return () => {
      obs.disconnect();
      window.removeEventListener("afrie-cursor", link);
      window.removeEventListener("keydown", escape);
    };
  }, []);
  const height = full
    ? Math.max(230, innerHeight - 245)
    : compact
      ? 120
      : width < 420
        ? 230
        : 179;
  const values = rows
    .flatMap((r) => keys.map((k) => r[k]))
    .filter((v): v is number => typeof v === "number");
  const min = Math.min(...values),
    max = Math.max(...values),
    pad = (max - min || 0.01) * 0.12;
  const lo = min >= 0 ? Math.max(0, min - pad) : min - pad,
    hi = max + pad;
  const x = (i: number) =>
    5 + (i * (width - 65)) / Math.max(1, rows.length - 1);
  const y = (v: number) => 10 + ((height - 43) * (hi - v)) / (hi - lo);
  const fmt = (v: number) =>
    percent ? pct(v, Math.abs(v) < 0.01 ? 2 : 1) : num(v, 3);
  const points = (k: string) =>
    rows
      .map((r, i) => (r[k] == null ? "" : x(i) + "," + y(+r[k])))
      .filter(Boolean);
  const j = rows.findIndex((r) => r.date === focus),
    active = j < 0 ? rows.length - 1 : j;
  const index = (e: React.PointerEvent<SVGSVGElement>) =>
    Math.max(
      0,
      Math.min(
        rows.length - 1,
        Math.round(
          ((e.clientX - e.currentTarget.getBoundingClientRect().left - 5) /
            (width - 65)) *
            (rows.length - 1),
        ),
      ),
    );
  const zoom = (factor: number) => {
    const count = Math.min(
      all.length,
      Math.max(2, Math.round(rows.length * factor)),
    );
    const left = Math.max(
      0,
      Math.min(
        all.length - count,
        Math.round(start + (j < 0 ? (end - start) / 2 : j) - (count - 1) / 2),
      ),
    );
    select([left, left + count - 1]);
    cursor(null);
  };
  const label = (k: string) =>
    k === "actual"
      ? "Realised"
      : k.replace("signal_", "").replace(/^./, (s) => s.toUpperCase());
  const n = Math.min(
    rows.length,
    Math.max(2, Math.min(7, Math.floor((width - 60) / 85))),
  );
  return (
    <section className={"chart panel " + (full ? "full" : "")}>
      <div className="line">
        <h2>{title}</h2>
        <div className="instruments">
          <button
            title="Zoom in"
            aria-label="Zoom in"
            disabled={rows.length <= 2}
            onClick={() => zoom(0.6)}
          >
            <ZoomIn />
          </button>
          <button
            title="Zoom out"
            aria-label="Zoom out"
            disabled={rows.length === all.length}
            onClick={() => zoom(1.65)}
          >
            <ZoomOut />
          </button>
          <button
            title="Reset range"
            aria-label="Reset range"
            onClick={() => select([0, all.length - 1])}
          >
            <RotateCcw />
          </button>
          <button aria-label="Toggle fullscreen" onClick={() => expand(!full)}>
            {full ? <Minimize /> : <Expand />}
          </button>
        </div>
      </div>
      <div className="legend">
        <time className="plotDate">{rows[active].date}</time>
        {keys.map((k, i) => (
          <span key={k}>
            <i
              style={{
                borderColor: colors[i],
                borderTopStyle: band && i < 2 ? "dashed" : "solid",
              }}
            />
            {label(k)}{" "}
            <b>{rows[active]?.[k] != null ? fmt(+rows[active][k]) : "—"}</b>
          </span>
        ))}
      </div>
      <div ref={ref} className="canvas">
        <svg
          className="plot"
          width="100%"
          height={height}
          tabIndex={0}
          role="slider"
          aria-label={
            title + " · inspect with arrows, zoom with plus and minus"
          }
          aria-valuemin={1}
          aria-valuemax={rows.length}
          aria-valuenow={active + 1}
          aria-valuetext={
            rows[active].date +
            " " +
            keys
              .map(
                (k) =>
                  label(k) +
                  " " +
                  (rows[active][k] == null
                    ? "unavailable"
                    : fmt(Number(rows[active][k]))),
              )
              .join(", ")
          }
          onKeyDown={(e) => {
            if (e.key === "+" || e.key === "=") zoom(0.6);
            if (e.key === "-") zoom(1.65);
            if (["ArrowLeft", "ArrowRight", "Home", "End"].includes(e.key)) {
              e.preventDefault();
              cursor(
                rows[
                  e.key === "Home"
                    ? 0
                    : e.key === "End"
                      ? rows.length - 1
                      : Math.max(
                          0,
                          Math.min(
                            rows.length - 1,
                            active + (e.key === "ArrowLeft" ? -1 : 1),
                          ),
                        )
                ].date,
              );
            }
          }}
          onBlur={() => cursor(null)}
          onPointerDown={(e) => {
            drag(index(e));
            cursor(rows[index(e)].date);
            e.currentTarget.setPointerCapture(e.pointerId);
          }}
          onPointerMove={(e) => cursor(rows[index(e)].date)}
          onPointerUp={(e) => {
            const b = index(e);
            if (anchor !== null && Math.abs(anchor - b) > 2) {
              select([
                start + Math.min(anchor, b),
                start + Math.max(anchor, b),
              ]);
              cursor(null);
            }
            drag(null);
          }}
          onPointerCancel={() => drag(null)}
          onPointerLeave={() => {
            if (anchor === null) cursor(null);
          }}
          onDoubleClick={() => select([0, all.length - 1])}
        >
          {ticks(lo, hi, height < 150 ? 3 : 5).map((v) => (
            <g key={v}>
              <path
                d={"M5 " + y(v) + "H" + (width - 58)}
                stroke="var(--edge)"
                strokeDasharray="2 3"
              />
              <text x={width - 1} y={y(v) + 4} textAnchor="end">
                {fmt(v)}
              </text>
            </g>
          ))}
          {Array.from({ length: n }, (_, i) => {
            const a = Math.round((i * (rows.length - 1)) / (n - 1));
            return (
              <g key={a}>
                <path
                  d={"M" + x(a) + " 4V" + (height - 31)}
                  stroke="var(--edge)"
                  strokeDasharray="2 3"
                />
                <text
                  x={x(a)}
                  y={height - 6}
                  textAnchor={!i ? "start" : i === n - 1 ? "end" : "middle"}
                >
                  {rows[a].date.slice(0, rows.length < 20 ? 10 : 7)}
                </text>
              </g>
            );
          })}
          <polygon
            fill="var(--shade)"
            fillOpacity={band ? 1 : 0.48}
            points={[
              ...points(keys[0]),
              ...(band
                ? points(keys[1]).reverse()
                : [x(rows.length - 1) + "," + y(lo), "5," + y(lo)]),
            ].join(" ")}
          />
          {keys.map((k, i) => (
            <polyline
              key={k}
              points={points(k).join(" ")}
              fill="none"
              stroke={colors[i]}
              strokeWidth={band && i < 2 ? 1.2 : i ? 1.35 : 1.65}
              strokeDasharray={band && i < 2 ? "5 3" : undefined}
              strokeLinejoin="round"
            />
          ))}
          {j >= 0 && (
            <>
              <path
                stroke="var(--muted)"
                strokeDasharray="3 3"
                d={
                  "M" +
                  x(j) +
                  " 0 V" +
                  (height - 25) +
                  " M5 " +
                  y(+rows[j][keys[0]]!) +
                  "H" +
                  (width - 55)
                }
              />
              {anchor !== null && (
                <rect
                  x={x(Math.min(j, anchor))}
                  y="0"
                  width={Math.abs(x(j) - x(anchor))}
                  height={height - 25}
                  fill="var(--shade)"
                />
              )}
            </>
          )}
          {keys.map(
            (k, i) =>
              rows[active][k] != null && (
                <circle
                  key={k}
                  cx={x(active)}
                  cy={y(+rows[active][k]!)}
                  r="3.6"
                  stroke="var(--paper)"
                  fill={colors[i]}
                />
              ),
          )}
        </svg>
        {j >= 0 && (
          <div
            className="tip"
            style={
              x(j) > width / 2
                ? { right: width - x(j) + 8 }
                : { left: x(j) + 8 }
            }
          >
            {focus}
            {keys.map((k, i) => (
              <div key={k}>
                <i
                  style={{
                    borderColor: colors[i],
                    borderTopStyle: band && i < 2 ? "dashed" : "solid",
                  }}
                />
                {label(k)}{" "}
                <strong>{rows[j][k] == null ? "—" : fmt(+rows[j][k])}</strong>
              </div>
            ))}
          </div>
        )}
      </div>
      {dates && (
        <div className="axisDates">
          <input
            type="date"
            aria-label={title + " start"}
            value={rows[0].date}
            min={all[0].date}
            max={all[end - 1].date}
            onChange={(e) => {
              const i = all.findIndex((r) => r.date >= e.target.value);
              if (i >= 0 && i < end) select([i, end]);
            }}
          />{" "}
          —{" "}
          <input
            type="date"
            aria-label={title + " end"}
            value={rows.at(-1)!.date}
            min={all[start + 1].date}
            max={all.at(-1)!.date}
            onChange={(e) => {
              const i = all.filter((r) => r.date <= e.target.value).length - 1;
              if (i > start) select([start, i]);
            }}
          />
          <span>Drag to zoom</span>
        </div>
      )}
      {caption && <small>{caption}</small>}
    </section>
  );
}
