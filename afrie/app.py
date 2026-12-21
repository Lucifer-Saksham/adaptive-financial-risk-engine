from pathlib import Path

import pandas as pd
import streamlit as st

from afrie.analytics import diagnostics, distances, horizon_study, portfolio
from afrie.evaluation import scores
from afrie.experiments import detection, run
from afrie.features import features
from afrie.market import WINDOWS, replay
from afrie.research import ablation, bands, paired_interval, sensitivity
from afrie.simulation import SCENARIOS
from afrie.ui import chart, metrics, skin, table

st.set_page_config(
    page_title="AFRIE · Research workstation",
    layout="wide",
    initial_sidebar_state="auto",
)
skin()
pages = [
    "Market Overview",
    "Forecasting Lab",
    "Historical Crisis Replay",
    "Model Health",
    "Adaptive Learning",
    "Synthetic Laboratory",
    "Research & Data Audit",
    "Portfolio Risk",
]
available = Path("private/active.txt").is_file()
with st.sidebar:
    st.markdown(
        '<div class="brand"><span class="bars">▂▅▇</span>AFRIE</div>',
        unsafe_allow_html=True,
    )
    st.caption("WORKSPACE")
    page = st.radio("Workspace", pages, label_visibility="collapsed")
    i = pages.index(page)
    st.divider()
    st.caption("RESEARCH SETTINGS")
    real = i == 2 or (i in (0, 1) and available and st.toggle("ECB · EUR/USD", True))
    if not real:
        scenario = st.selectbox("Market scenario", SCENARIOS, disabled=i == 7)
        seed = st.selectbox("Random seed", [107, 117, 127])
    if i in (0, 1, 2):
        model = st.selectbox(
            "Forecaster",
            ["garch", "ridge", "har", "boost", "ewma", "historical"],
            format_func=lambda s: s.upper(),
        )
    else:
        model = ["", "", "", "Static Ridge", "Ridge", "Ridge", "Ridge", "Two assets"][i]
    st.caption("Local research   /   No live feeds")
if real and not available:
    st.title(page)
    st.info(
        "ECB history is absent. Run python -m afrie.market locally to enable retrospective crisis replay. No synthetic substitution."
    )
    st.stop()
try:
    if real:
        p = replay()
    else:
        with st.spinner("Fitting models on eligible sessions…"):
            f, p, q, e, z = st.cache_data(run)(scenario, seed)
except (OSError, ValueError, RuntimeError, PermissionError) as exc:
    st.error(
        f"Research run stopped ({type(exc).__name__}). Verify the local snapshot or change the scenario. No results substituted."
    )
    st.stop()
source = (
    "ECB  /  EUR–USD  ·  RETROSPECTIVE"
    if real
    else "AFRIE  /  SYNTHETIC  ·  "
    + ("CORRELATION SHIFT" if i == 7 else scenario.upper())
    + f"  /  {seed}"
)
st.markdown(
    f'<div class="desk"><span class="eyebrow">{source}</span><span>{model.upper()} &nbsp; / &nbsp; '
    + (
        "DAILY RETURNS"
        if i == 7
        else "5 SESSIONS &nbsp; / &nbsp; ANNUALISED VOLATILITY"
    )
    + "</span></div>",
    unsafe_allow_html=True,
)
st.title(page)
if i <= 2:
    if i == 2:
        window = st.selectbox("Event window", list(WINDOWS), index=2)
        a, b = WINDOWS[window]
        p = p.loc[a:b]
    elif real:
        dates = st.date_input(
            "Forecast origins",
            (
                p.index[-1].date().replace(day=1) - pd.Timedelta(days=365),
                p.index[-1].date(),
            ),
            min_value=p.index[0].date(),
            max_value=p.index[-1].date(),
        )
        if len(dates) != 2:
            st.info("Select an end date.")
            st.stop()
        p = p.loc[str(dates[0]) : str(dates[1])]
    else:
        lo, hi = st.slider("Origin sessions", 200, 594, (200, 594))
        p = p.loc[lo:hi]
    if len(p) < 2:
        st.info("Choose at least two observed sessions.")
        st.stop()
    s = scores(p).sort_values("qlike")
    m = s.loc[model]
    metrics(
        {
            "Latest estimate": f"{p[model].iloc[-1]:.2%}",
            "Mean absolute error": f"{m.mae:.2%}",
            "Variance QLIKE": f"{m.qlike:.4f}",
            "Forecast origins": f"{len(p):,}",
        }
    )
    compare = (
        st.multiselect(
            "Compare models",
            [k for k in s.index if k != model],
            default=[] if model == "historical" else ["historical"],
        )
        if i == 1
        else []
    )
    chart(
        p[["actual", model, *compare]].rename(columns={"actual": "Realised"}),
        "Realised vs forecast volatility",
    )
    st.caption(
        "Source: European Central Bank · AFRIE calculations from modified reference rates (log differences). FX only, no equity or live trading claims."
        if real
        else "Seeded simulation · outcomes shown retrospectively. No observed prices."
    )
    st.subheader("Model ranking  /  lower QLIKE is better")
    table(s)
    if i == 1 and len(p) > 105:
        chart(
            bands(p, model).assign(actual=p.actual),
            "90% empirical band · 100 matured errors",
        )
        low, high = paired_interval(p, model)
        info = diagnostics(p, model)
        metrics(
            {
                "Observed coverage": f"{info['Coverage']:.1%}",
                "Average width": f"{info['Mean width']:.2%}",
                "MAE gain · 95% interval": f"{low:.2%} to {high:.2%}",
            }
        )
        st.caption(
            "Paired circular block bootstrap against historical volatility. Coverage excludes warmup origins."
        )
elif i == 3:
    st.caption(
        "Static Ridge · 20-session windows. Drift is evidence to investigate, not proof of failure."
    )
    metrics(
        {
            "Latest state": z.health.iloc[-1].title(),
            "Matured labels": int(z.matured.iloc[-1]),
            "Alert occupancy": f"{detection(z, scenario)['false_alarm_fraction']:.1%}",
        }
    )
    chart(
        z[["input", "prediction", "loss"]],
        "Standardised changes · loss delayed five sessions",
        False,
        scenario != "stable",
    )
    table(
        pd.DataFrame(
            {
                "Input": distances(features(f).rv5.loc[:594]),
                "Forecast": distances(q.static),
            }
        ).T
    )
    st.caption("Distances compare the last 63 origins to the preceding 252.")
elif i == 4:
    metrics(
        {
            "Reviews": len(e),
            "Promotions": int(e.promote.sum()),
            "Rejected": int((~e.promote).sum()),
        }
    )
    chart(
        q.drop(columns="actual").sub(q.actual, axis=0).abs().rolling(30).mean(),
        "Rolling absolute error · 30 origins",
        True,
        scenario != "stable",
    )
    table(scores(q))
    st.subheader("Decision ledger · simulated v2 policies")
    table(e)
elif i == 5:
    st.caption(
        "Ground truth · "
        + ("No change" if scenario == "stable" else "Shift at session 350")
        + " · heavy-tailed innovations"
    )
    chart(f[["return"]], "Daily log returns", True, scenario != "stable")
    d = detection(z, scenario)
    delay = (
        "Control"
        if scenario == "stable"
        else ("Missed" if d["miss"] else f"{d['delay']} sessions")
    )
    metrics(
        {
            "New alert after shift": delay,
            "Control alert occupancy": f"{d['false_alarm_fraction']:.1%}",
            "Detection window": "60 sessions",
        }
    )
    st.subheader("Historical volatility · horizon sensitivity")
    table(horizon_study(f))
elif i == 6:
    st.caption(
        "Simulation only · no raw market data, credentials or trained model files in this view."
    )
    metrics({"Sessions": len(f), "Origins": len(p), "Models": len(p.columns) - 1})
    st.subheader("Ridge feature ablation")
    table(scores(ablation(f)))
    with st.expander("Feature sensitivity · out-of-fold Ridge"):
        st.caption(
            "MAE increase after circularly shifting one feature by ten sessions in each test fold. Diagnostic only."
        )
        table(sensitivity(f))
    st.subheader("Data permissions")
    table(
        pd.DataFrame(
            {
                "Source": [
                    "AFRIE generator",
                    "ECB reference rates",
                    "French factors",
                    "NSE / ETF",
                ],
                "Mode": ["Simulation", "Retrospective", "Schema only", "Blocked"],
                "Model export": ["Denied"] * 4,
            }
        )
    )
    st.download_button(
        "Download synthetic metrics",
        scores(p).to_csv(),
        file_name="afrie-simulation.csv",
    )
else:
    w = st.slider("Growth allocation · remainder defensive", 0, 100, 60)
    shock = st.slider("Growth stress (%)", -40, 0, -15)
    nav, assets, stats = portfolio(seed, w / 100, shock / 100)
    metrics({k: f"{v:.2%}" for k, v in stats.items()})
    chart(nav, "Hypothetical wealth · initial value 1", False, True)
    st.caption(
        "Synthetic assets in one currency, rebalanced daily without fees. Correlation rises at 350. Defensive shock equals 35% of growth shock. Historical one-day tail losses."
    )
    table(assets.corr())
    table(assets.cov() * 252)
