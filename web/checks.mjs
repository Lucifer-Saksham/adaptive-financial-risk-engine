import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createServer } from "vite";
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
const server = await createServer({
  server: { middlewareMode: true, ws: false, hmr: false, watch: null },
  appType: "custom",
  optimizeDeps: { noDiscovery: true },
  esbuild: { jsx: "automatic" },
});
try {
  const { validate } = await server.ssrLoadModule("/src/data.ts");
  const { sortedModels, Failure, Evidence, Markets, Tabs } =
    await server.ssrLoadModule("/src/Markets.tsx");
  const snapshot = JSON.parse(readFileSync("public/research.json", "utf8"));
  const d = validate(snapshot),
    m = d.markets["JPY-1"];
  await test("reject missing cohorts, invalid probabilities and unordered dates", () => {
    for (const mutate of [
      (x) => delete x.markets["JPY-1"],
      (x) => (x.markets["USD-5"].zones.All.coverage = 2),
      (x) => x.markets["GBP-5"].series.reverse(),
    ]) {
      const bad = structuredClone(snapshot);
      mutate(bad);
      assert.throws(() => validate(bad));
    }
  });
  await test("selection changes and filtered ranking", () => {
    for (const [zone, k] of [
      ["All", "qlike"],
      ["Stress", "stress"],
      ["Normal", "normal"],
    ]) {
      const sorted = sortedModels(m, zone);
      assert.equal(
        sorted[0][1][k],
        Math.min(...Object.values(m.models).map((v) => v[k])),
      );
    }
    let choice;
    const tabs = Tabs({
      labels: ["Quantiles", "Rolling residuals"],
      active: "Quantiles",
      choose: (v) => (choice = v),
    });
    tabs.props.children[1].props.onClick();
    assert.equal(choice, "Rolling residuals");
  });
  await test("failure evidence and uncertainty render with actual data", () => {
    assert.match(
      renderToStaticMarkup(createElement(Failure, { m })),
      /2026-06-05/,
    );
    assert.match(
      renderToStaticMarkup(createElement(Evidence, { m })),
      /Holm p/,
    );
    assert.match(
      renderToStaticMarkup(
        createElement(Markets, {
          m: d.markets["GBP-20"],
          d,
          a: "GBP",
          h: 20,
          page: 2,
          model: "Ridge",
          pick: () => {},
        }),
      ),
      /73.80%/,
    );
  });
} finally {
  await server.close();
}
