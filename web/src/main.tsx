import { Monitor } from "./Graphics";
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
  ArrowUpRight,
  Command,
} from "lucide-react";
import "@fontsource-variable/inter";

import "@fontsource/ibm-plex-mono/400.css";
import { PanelLeft, CalendarDays } from "lucide-react";
import "./style.css";
import "./terminal.css";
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
const codes = [
  "FX",
  "VOL",
  "BAND",
  "REG",
  "CRISIS",
  "REL",
  "POL",
  "RISK",
  "TEST",
  "AUD",
];
function App() {
  const [data, set] = useState<Data>(),
    [failed, fail] = useState(false);
  const [page, go] = useState(0),
    [search, open] = useState(false),
    [query, type] = useState("");
  const [theme, mode] = useState(
    localStorage.terminalEdition === "light" ? "light" : "dark",
  );
  const [a, asset] = useState(
    assets.includes(localStorage.pair) ? localStorage.pair : "USD",
  );
  const [h, horizon] = useState(
    horizons.includes(+localStorage.horizon) ? +localStorage.horizon : 5,
  );
  const [compact, collapse] = useState(localStorage.compact === "yes");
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
    localStorage.terminalEdition = theme;
    localStorage.pair = a;
    localStorage.horizon = h;
    if (data) localStorage.forecaster = model;
  }, [a, h, theme, model, data]);
  useEffect(() => {
    const previous = document.activeElement;
    const key = (e: KeyboardEvent) => {
      if (search && ["Tab", "ArrowDown", "ArrowUp"].includes(e.key)) {
        const items = Array.from(
          document.querySelectorAll<HTMLElement>(".modal input,.modal button"),
        );
        const index = items.indexOf(document.activeElement as HTMLElement);
        e.preventDefault();
        items[
          (index +
            items.length +
            (e.shiftKey || e.key === "ArrowUp" ? -1 : 1)) %
            items.length
        ]?.focus();
        return;
      }
      if ((e.ctrlKey || e.metaKey) && e.key === "k") {
        e.preventDefault();
        open((v) => !v);
      }
      if (e.key === "Escape") {
        open(false);
      }
    };
    window.addEventListener("keydown", key);
    return () => {
      window.removeEventListener("keydown", key);
      if (
        search &&
        previous instanceof HTMLElement &&
        previous.tagName !== "INPUT"
      )
        previous.focus();
    };
  }, [search]);
  useEffect(() => {
    document
      .querySelector("nav [aria-current]")
      ?.scrollIntoView({ inline: "nearest", block: "nearest" });
  }, [page, data, compact]);
  function matches(name: string, index: number) {
    const text = query.trim().toLowerCase();
    return (
      name.toLowerCase().includes(text) ||
      codes[index].toLowerCase() === text ||
      Number(text) === index + 1
    );
  }
  function navigate(i: number) {
    go(i);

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
        title={title}
        aria-label={title}
        aria-current={page === i ? "page" : undefined}
        onClick={() => navigate(i)}
      >
        <code>{String(i + 1).padStart(2, "0")}</code>
        <Icon />
        <span>{compact && !search ? codes[i] : title}</span>
      </button>
    );
  };
  return (
    <>
      <main inert={search}>
        <header>
          <strong className="terminalLogo">AFRIE</strong>
          <button
            className="desktop bare"
            aria-label="Toggle workspace codes"
            onClick={() => {
              localStorage.compact = compact ? "no" : "yes";
              collapse(!compact);
            }}
          >
            <PanelLeft />
          </button>
          <button
            className="search"
            aria-label="Search"
            onClick={() => open(true)}
          >
            <Search />
            <span>Workspace name / code / number</span>
            <kbd>⌘ K</kbd>
            <b>GO</b>
          </button>
          <div className="spacer" />
          <span className="snapshot">RESEARCH ONLY · NO LIVE FEED</span>
          <span className="asof">
            <CalendarDays /> {market ? m.series.at(-1)!.date : "V3 study"}
          </span>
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
        <nav aria-label="Workspaces">{pages.map(link)}</nav>
        <article key={page} data-page={page}>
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
          {page === 0 && (
            <Monitor d={data} model={model} h={h} asset={a} choose={asset} />
          )}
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
            aria-modal="true"
            role="dialog"
            aria-label="Jump to workspace"
            onClick={(e) => e.stopPropagation()}
          >
            <label>
              <Command />
              <input
                autoFocus
                aria-label="Find a workspace"
                placeholder="Workspace name, code or number"
                value={query}
                onChange={(e) => type(e.target.value)}
                onKeyDown={(e) => {
                  const i = pages.findIndex(matches);
                  if (e.key === "Enter" && i >= 0) navigate(i);
                }}
              />
            </label>
            {pages.map((k, i) => matches(k, i) && link(k, i))}
            {!pages.some(matches) && <p>No matching workspace</p>}
          </div>
        </div>
      )}
    </>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
