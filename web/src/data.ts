import { z } from "zod";
const n = z.number(),
  key = z.string(),
  list = z.array(n),
  dict = <T extends z.ZodType>(s: T) => z.record(key, s);
const row = z.object({ date: key }).catchall(n.nullable());
const score = z.object({
  qlike: n,
  extreme: n,
  rank: n,
  n: z.literal(1500),
  mae: n,
  rmse: n,
  ci: list,
  stress: n,
  normal: n,
});
const contrast = z.object({
  ci: list.length(2),
  delta: n,
  n: z.literal(1500),
  adjusted: n.min(0).max(1).optional(),
});
const market = z.object({
  failure: z.object({
    date: key,
    forecast: n.positive(),
    actual: n.nonnegative(),
    corrected: n.positive(),
    loss: n,
    share: n.min(0).max(1),
  }),
  lead: contrast.extend({ pair: key }),
  coverage_ci: list.length(2),
  comparisons: dict(contrast.extend({ adjusted: n.min(0).max(1) })),
  crossings: n,
  series: z.array(row).length(300),
  models: dict(score),
  policies: dict(dict(n)),
  zones: dict(dict(n)),
  alerts: dict(dict(n.nullable())),
  events: z.array(
    z.object({
      policy: key,
      decision: key,
      date: key,
      score: n,
      version: n,
      remaining: n,
      seconds: n,
    }),
  ),
  prevalence: n,
  threshold: n,
  transitions: n,
  persistence: n,
  seconds: dict(n),
  transfer: key,
});
const portfolio = z.object({
  weights: list,
  vol: n,
  contribution: list,
  marginal: list,
  drawdown: dict(n),
  correlation: z.array(list),
  covariance: z.array(list),
  rolling: list,
  concentration: n,
  tail: dict(list),
  backtest: dict(dict(n.nullable())),
  paths: z.array(list),
});
const schema = z.object({
  version: z.literal(3),
  snapshot: z.literal(
    "2886679315f94db40bae4b14f1f958010ecb2caa102caa09bf91cc05ea211238",
  ),
  markets: dict(market),
  portfolios: dict(portfolio),
  stress: dict(dict(list)),
  crises: dict(z.array(row)),
});
export type Data = z.infer<typeof schema>;
export type Market = z.infer<typeof market>;
export type Point = { date: string; [key: string]: number | string | null };
export const assets = ["USD", "GBP", "JPY"],
  horizons = [1, 5, 10, 20];
export async function load() {
  const response = await fetch("./research.json");
  if (!response.ok) throw Error("Snapshot unavailable");
  return validate(await response.json());
}
export function validate(value: unknown) {
  const d = schema.parse(value);
  for (const a of assets)
    for (const h of horizons) {
      const m = d.markets[a + "-" + h];
      if (
        !m?.models.GARCH ||
        Object.keys(m.models).length !== 13 ||
        !m.zones.All ||
        !(m.zones.All.coverage >= 0 && m.zones.All.coverage <= 1) ||
        Object.keys(m.comparisons).length !== 5 ||
        m.series.some(
          (r, i) =>
            (i > 0 && r.date <= m.series[i - 1].date) ||
            Object.keys(m.models).some((k) => !(Number(r[k]) > 0)),
        )
      )
        throw Error("Invalid research cohort");
    }
  return d;
}
export const pct = (x: number, d = 2) => (x * 100).toFixed(d) + "%";
export const num = (x: number | null | undefined, d = 4) =>
  x == null ? "—" : x.toFixed(d);
export const colors = [
  "var(--green)",
  "var(--gold)",
  "var(--blue)",
  "var(--rose)",
  "var(--text)",
];
