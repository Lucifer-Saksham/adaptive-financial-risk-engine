import { useRef, useState, useEffect, useId } from "react";
import { colors, pct, num, type Point } from "./data";
import { Expand, Minimize } from "lucide-react";

export function Chart({
  rows,
  keys,
  title,
  percent = true,
  band = false,
  compact = false,
  caption,
}: {
  rows: Point[];
  keys: string[];
  title: string;
  percent?: boolean;
  band?: boolean;
  compact?: boolean;
  caption?: string;
}) {
  const id = useId(),
    ref = useRef<HTMLDivElement>(null);
  const [w, width] = useState(680),
    [hover, set] = useState<number | null>(null),
    [full, expand] = useState(false);
  useEffect(() => {
    const ro = new ResizeObserver(([e]) =>
      width(Math.max(220, e.contentRect.width)),
    );
    ro.observe(ref.current!);
    const esc = (e: KeyboardEvent) => {
      if (e.key === "Escape") expand(false);
    };
    window.addEventListener("keydown", esc);
    return () => {
      ro.disconnect();
      window.removeEventListener("keydown", esc);
    };
  }, []);
  const h = full ? innerHeight - 190 : compact ? 175 : w < 500 ? 233 : 290;
  const all = rows
    .flatMap((r) => keys.map((k) => r[k]))
    .filter((v): v is number => typeof v === "number");
  const low = percent ? Math.min(0, ...all) : Math.min(...all) - 0.005,
    high = percent
      ? Math.max(0.00001, ...all) * 1.06
      : Math.max(...all) + 0.005;
  const x = (i: number) => 6 + ((w - 65) * i) / Math.max(1, rows.length - 1),
    y = (v: number) => 8 + ((h - 39) * (high - v)) / (high - low);
  const pts = (k: string) =>
    rows
      .map((r, i) => (r[k] == null ? "" : x(i) + "," + y(+r[k])))
      .filter(Boolean);
  const fmt = (v: number) => (percent ? pct(v, 1) : num(v, 2));
  const j = Math.min(hover ?? rows.length - 1, rows.length - 1);
  return (
    <section className={"chart panel " + (full ? "full" : "")}>
      <div className="line">
        <h2>{title}</h2>
        <button
          className="bare"
          aria-label="Toggle fullscreen"
          onClick={() => expand(!full)}
        >
          {full ? <Minimize /> : <Expand />}
        </button>
      </div>
      <div className="legend">
        {keys.map((k, i) => (
          <span key={k}>
            <i style={{ background: colors[i] }} />
            {k === "actual" ? "Realised" : k.replace("signal_", "")}{" "}
            <b>{rows[j]?.[k] != null ? fmt(+rows[j][k]) : "—"}</b>
          </span>
        ))}
        <time>{rows[j]?.date}</time>
      </div>
      <div ref={ref}>
        <svg
          className="plot"
          width="100%"
          height={h}
          role="img"
          aria-label={title + " · arrow keys inspect values"}
          tabIndex={0}
          onKeyDown={(e) => {
            if (e.key === "ArrowLeft" || e.key === "ArrowRight")
              set(
                Math.max(
                  0,
                  Math.min(
                    rows.length - 1,
                    j + (e.key === "ArrowLeft" ? -1 : 1),
                  ),
                ),
              );
          }}
          onPointerMove={(e) =>
            set(
              Math.max(
                0,
                Math.min(
                  rows.length - 1,
                  Math.round(
                    ((e.clientX -
                      e.currentTarget.getBoundingClientRect().left -
                      6) /
                      (w - 65)) *
                      (rows.length - 1),
                  ),
                ),
              ),
            )
          }
          onPointerLeave={() => set(null)}
        >
          <defs>
            <linearGradient id={id} x1="0" y1="0" x2="0" y2="1">
              <stop stopColor="var(--green)" stopOpacity=".18" />
              <stop offset="100%" stopColor="var(--green)" stopOpacity="0" />
            </linearGradient>
          </defs>
          {Array.from({ length: 5 }, (_, i) => {
            const v = low + ((high - low) * i) / 4;
            return (
              <g key={i}>
                <path
                  d={"M6 " + y(v) + " H" + (w - 58)}
                  stroke="var(--edge)"
                  strokeDasharray="3 3"
                />
                <text x={w - 1} textAnchor="end" y={y(v) + 4}>
                  {fmt(v)}
                </text>
              </g>
            );
          })}
          {Array.from({ length: w < 470 ? 3 : 6 }, (_, i) => {
            const a = Math.round((i * (rows.length - 1)) / (w < 470 ? 2 : 5));
            return (
              <text
                key={i}
                x={x(a)}
                y={h - 5}
                textAnchor={
                  !i ? "start" : a === rows.length - 1 ? "end" : "middle"
                }
              >
                {rows[a]?.date.slice(0, rows.length < 20 ? 10 : 7)}
              </text>
            );
          })}
          {rows.length > 1 && (
            <polygon
              fill={band ? "var(--shade)" : "url(#" + id + ")"}
              points={[
                ...pts(keys[0]),
                ...(band
                  ? pts(keys[1]).reverse()
                  : [x(rows.length - 1) + "," + y(low), "6," + y(low)]),
              ].join(" ")}
            />
          )}
          {keys.map((k, i) => (
            <polyline
              key={k}
              points={pts(k).join(" ")}
              fill="none"
              stroke={colors[i]}
              strokeWidth={i ? 1.4 : 1.9}
              strokeLinejoin="round"
              opacity={i ? 0.86 : 1}
            />
          ))}
          {hover !== null && (
            <path
              d={"M" + x(j) + " 0 V" + (h - 26)}
              stroke="var(--muted)"
              strokeDasharray="4 4"
            />
          )}
          {keys.map(
            (k, i) =>
              rows[j]?.[k] != null && (
                <circle
                  key={k}
                  cx={x(j)}
                  cy={y(+rows[j][k])}
                  r={3.5}
                  fill={colors[i]}
                  stroke="var(--bg)"
                />
              ),
          )}
        </svg>
      </div>
      {caption && <small>{caption}</small>}
    </section>
  );
}
