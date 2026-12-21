import numpy as np
import pandas as pd

from afrie.experiments import detection
from afrie.simulation import SCENARIOS, simulate
from afrie.validation import baseline, calibrate, challenger, strength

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


def study():
    limit = calibrate()
    rows = []
    for seed in range(2000, 2050):
        for kind in SCENARIOS:
            x, y, p, z = baseline(simulate(kind, seed))
            z.loc[z.health != "warming", "health"] = "healthy"
            z.loc[strength(z) > limit, "health"] = "watch"
            a, e = challenger(x, y, p, limit, 40)
            error = (p - y.loc[p.index]).abs()
            radius = error.shift(5).rolling(100).quantile(0.9)
            rows.append(
                {
                    "scenario": kind,
                    "seed": seed,
                    **detection(z, kind),
                    "mae": error.mean(),
                    "gain": error.mean() - (a - y.loc[a.index]).abs().mean(),
                    "coverage": (error[radius.notna()] <= radius.dropna()).mean(),
                    "promotions": (e.action == "promote").sum(),
                    "rollback": (e.action == "rollback").sum(),
                }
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
                values[col] = [float(arr.mean()), float(lo), float(hi)]
        result[name] = values
    return result
