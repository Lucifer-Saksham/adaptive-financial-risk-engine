import numpy as np
import pandas as pd
from scipy.stats import binomtest

from afrie.simulation import SCENARIOS, simulate

from .management import policies
from .monitor import episode, monitor
from .reliability import scores
from .signals import target
from .tails import exceptions


def stress(kind, seed):
    rng = np.random.default_rng(seed)
    a, b, c = rng.standard_t(6, (3, 600)) * 0.008
    rho = np.full(600, 0.4)
    if kind == "convergence":
        rho[350:] = 0.95
    elif kind == "breakdown":
        rho[350:] = -0.65
    elif kind == "contagion":
        b[351:] += 2 * a[350:-1]
        c[352:] += 2 * b[351:-1]
    else:
        raise ValueError(kind)
    return pd.DataFrame({"A": a, "B": rho * a + np.sqrt(1 - rho * rho) * b, "C": c})


def study(limit):
    rows = []
    for seed in range(2000, 2050):
        prefix = [
            simulate("stable", seed + offset)["return"] for offset in (2000, 3000)
        ]
        for kind in SCENARIOS:
            path = simulate(kind, seed)["return"]
            z = monitor(path, 5)
            result = episode(z, 350, limit)
            del result["peak"]
            panel = pd.concat([*prefix, path], ignore_index=True).to_frame("A")
            panel.index = pd.bdate_range("2000", periods=len(panel))
            # Peer features are unused by controlled Ridge.
            forecasts = target(panel.A, 5).iloc[-313:-5].to_frame("actual")
            m, _events = policies(panel, "A", 5, forecasts, limit, True)
            risk = scores(m.iloc[63:]).qlike
            rows.append(
                dict(
                    scenario=kind,
                    seed=seed,
                    **result,
                    missed=1 - result["detected"],
                    lower_trigger=episode(z, 350, 0.8 * limit)["detected"],
                    higher_trigger=episode(z, 350, 1.2 * limit)["detected"],
                    gain=risk.Scheduled - risk.Performance,
                    static=risk.Static,
                    scheduled=risk.Scheduled,
                    performance=risk.Performance,
                    drift=risk.Drift,
                )
            )
        for kind in ["convergence", "breakdown", "contagion"]:
            r = stress(kind, seed)
            loss = -r.mean(axis=1)
            var = loss.rolling(125).quantile(0.95).shift()
            rows.append(
                {
                    "scenario": kind,
                    "seed": seed,
                    "breach": exceptions((loss > var).iloc[350:])["rate"],
                    "correlation": r.iloc[350:].corr().iloc[0, 1],
                }
            )
    return pd.DataFrame(rows)


def summary(frame):
    rng = np.random.default_rng(71)
    result = {}
    for name, group in frame.groupby("scenario"):
        values = {}
        for col in group.drop(columns=["scenario", "seed"]):
            arr = group[col].dropna().to_numpy(dtype=float)
            if len(arr):
                lo, hi = np.quantile(
                    rng.choice(arr, (1000, len(arr))).mean(axis=1), [0.025, 0.975]
                )
                if col in {"detected", "missed", "lower_trigger", "higher_trigger"}:
                    lo, hi = binomtest(int(arr.sum()), len(arr)).proportion_ci(
                        method="wilson"
                    )
                values[col] = [float(arr.mean()), float(lo), float(hi)]
        result[name] = values
    return result
