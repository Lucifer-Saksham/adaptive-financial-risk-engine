import { z } from "zod";
const n = z.number(),
  key = z.string(),
  list = z.array(n),
  dict = <T extends z.ZodType>(s: T) => z.record(key, s);
const row = z.object({ date: key }).catchall(n.nullable());
const score = z.object({
  qlike: n,
  mae: n,
  rmse: n,
  ci: list,
  stress: n,
  normal: n,
});
const market = z.object({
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
  surface: z.array(list),
});
const schema = z.object({
  version: z.literal(2),
  snapshot: key.length(64),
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
  const d = schema.parse(await response.json());
  for (const a of assets)
    for (const h of horizons)
      if (!d.markets[a + "-" + h]?.models.GARCH)
        throw Error("Missing research cohort");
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
