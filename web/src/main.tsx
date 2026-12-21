import { createRoot } from "react-dom/client";
import { useEffect, useState } from "react";
import {
  Activity,
  ChartCandlestick,
  ChartNoAxesCombined,
  Layers3,
  History,
  ShieldCheck,
  Workflow,
  ChartPie,
  FlaskConical,
  BookOpen,
  Sun,
  Moon,
  Search,
  Menu,
  X,
  ChevronRight,
  ArrowUpRight,
  Database,
  Command,
} from "lucide-react";
import "@fontsource-variable/inter";
import "./style.css";
import { load, assets, horizons, type Data } from "./data";
import { Markets, Tabs } from "./Markets";
import { Reliability } from "./Reliability";
import { Risk } from "./Risk";

const pages = [
  "Market intelligence",
  "Volatility forecasts",
  "Probability bands",
  "Market regimes",
  "Crisis replay",
  "Model reliability",
  "Adaptive policies",
  "Portfolio risk",
  "Stress testing",
  "Research audit",
];
const icons = [
  Activity,
  ChartCandlestick,
  ChartNoAxesCombined,
  Layers3,
  History,
  ShieldCheck,
  Workflow,
  ChartPie,
  FlaskConical,
  BookOpen,
];
const groups: Record<number, string> = {
  0: "Markets",
  5: "Model operations",
  7: "Portfolio",
  9: "Research",
};
function App() {
  const [data, set] = useState<Data>(),
    [failed, fail] = useState(false);
  const [page, go] = useState(0),
    [menu, toggle] = useState(false),
    [search, open] = useState(false),
    [query, type] = useState("");
  const [theme, mode] = useState(
    localStorage.theme === "light" ? "light" : "dark",
  );
  const [a, asset] = useState(
    assets.includes(localStorage.pair) ? localStorage.pair : "USD",
  );
  const [h, horizon] = useState(
    horizons.includes(+localStorage.horizon) ? +localStorage.horizon : 5,
  );
  const [model, pick] = useState("GARCH");
  useEffect(() => {
    load()
      .then((d) => {
        set(d);
        if (
          Object.keys(d.markets["USD-5"].models).includes(
            localStorage.forecaster,
          )
        )
          pick(localStorage.forecaster);
      })
      .catch(() => fail(true));
  }, []);
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.theme = theme;
    localStorage.pair = a;
    localStorage.horizon = h;
    if (data) localStorage.forecaster = model;
  }, [a, h, theme, model, data]);
  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key === "k") {
        e.preventDefault();
        open((v) => !v);
      }
      if (e.key === "Escape") {
        toggle(false);
        open(false);
      }
    };
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  }, []);
  function navigate(i: number) {
    go(i);
    toggle(false);
    open(false);
    type("");
    scrollTo(0, 0);
  }
  if (failed)
    return (
      <div className="loading">
        Research snapshot failed validation.{" "}
        <button onClick={() => location.reload()}>Retry</button>
      </div>
    );
  if (!data)
    return (
      <div className="loading">
        AFRIE &nbsp; / &nbsp; Validating research snapshot…
        <div className="skeleton" />
      </div>
    );
  const m = data.markets[a + "-" + h],
    market = page < 7 && page !== 4;
  const link = (title: string, i: number) => {
    const Icon = icons[i];
    return (
      <button
        key={i}
        aria-current={page === i ? "page" : undefined}
        onClick={() => navigate(i)}
      >
        <Icon />
        {title}
      </button>
    );
  };
  return (
    <>
      <div className={menu ? "veil" : ""} onClick={() => toggle(false)} />
      <aside className={menu ? "open" : ""}>
        <div className="brand">
          <svg width="29" height="29" viewBox="0 0 30 30">
            <path
              fill="currentColor"
              d="M1 25 13 3h6L7 25zm10 0 9-16 3 6-6 10zm10 0 4-7 4 7z"
            />
          </svg>
          AFRIE <sup>V2</sup>
          <button
            aria-label="Close"
            className="mobile"
            onClick={() => toggle(false)}
          >
            <X />
          </button>
        </div>
        <nav>
          {pages.map((title, i) => (
            <div key={i}>
              {groups[i] && <small>{groups[i]}</small>}
              {link(title, i)}
            </div>
          ))}
        </nav>
        <div className="foot">
          <Database />{" "}
          <div>
            Research snapshot<small>ECB / Retrospective</small>
          </div>
        </div>
      </aside>
      <main>
        <header>
          <button
            aria-label="Menu"
            className="mobile"
            onClick={() => toggle(true)}
          >
            <Menu />
          </button>
          <span className="crumb">
            Workspace <ChevronRight />
          </span>
          {pages[page]}
          <div className="spacer" />
          <button
            className="search"
            aria-label="Search"
            onClick={() => open(true)}
          >
            <Search />
            <span>Jump to…</span>
            <kbd>⌘ K</kbd>
          </button>
          <button
            aria-label="Switch theme"
            className="bare"
            onClick={() => mode(theme === "dark" ? "light" : "dark")}
          >
            {theme === "dark" ? <Sun /> : <Moon />}
          </button>
          <a
            className="source"
            href="https://github.com/Lucifer-Saksham/adaptive-financial-risk-engine"
          >
            Code <ArrowUpRight />
          </a>
        </header>
        <article key={page}>
          <div className="heading">
            <div>
              <div className="kicker">
                <i />
                {page === 8
                  ? "SIMULATED STRESS"
                  : page === 9
                    ? "METHODS & EVIDENCE"
                    : "ECB REFERENCE RATES"}{" "}
                <span>/</span> {page === 8 ? "50 SEEDS" : "RETROSPECTIVE"}
              </div>
              <h1>{pages[page]}</h1>
            </div>
            {market && (
              <div className="filters">
                <select
                  aria-label="Currency pair"
                  value={a}
                  onChange={(e) => asset(e.target.value)}
                >
                  {assets.map((x) => (
                    <option key={x} value={x}>
                      EUR / {x}
                    </option>
                  ))}
                </select>
                <Tabs
                  labels={horizons.map((x) => x + "D")}
                  active={h + "D"}
                  choose={(x) => horizon(parseInt(x))}
                />
                {page < 2 && (
                  <select
                    aria-label="Forecast model"
                    value={model}
                    onChange={(e) => pick(e.target.value)}
                  >
                    {Object.keys(m.models).map((x) => (
                      <option key={x}>{x}</option>
                    ))}
                  </select>
                )}
              </div>
            )}
          </div>
          {page < 4 ? (
            <Markets
              d={data}
              a={a}
              h={h}
              m={m}
              model={model}
              pick={pick}
              page={page}
            />
          ) : page < 7 ? (
            <Reliability d={data} m={m} page={page} />
          ) : (
            <Risk d={data} page={page} />
          )}
          <footer>
            AFRIE &nbsp; / &nbsp; Research only · European Central Bank
            reference rates transformed by AFRIE · D = observed sessions · No
            live feed
          </footer>
        </article>
      </main>
      {search && (
        <div className="modal" onClick={() => open(false)}>
          <div
            role="dialog"
            aria-label="Jump to workspace"
            onClick={(e) => e.stopPropagation()}
          >
            <label>
              <Command />
              <input
                autoFocus
                placeholder="Find a workspace"
                value={query}
                onChange={(e) => type(e.target.value)}
                onKeyDown={(e) => {
                  const i = pages.findIndex((x) =>
                    x.toLowerCase().includes(query.toLowerCase()),
                  );
                  if (e.key === "Enter" && i >= 0) navigate(i);
                }}
              />
            </label>
            {pages.map(
              (k, i) =>
                k.toLowerCase().includes(query.toLowerCase()) && link(k, i),
            )}
            {!pages.some((k) =>
              k.toLowerCase().includes(query.toLowerCase()),
            ) && <p>No matching workspace</p>}
          </div>
        </div>
      )}
    </>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
