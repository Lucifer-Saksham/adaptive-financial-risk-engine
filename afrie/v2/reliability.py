import numpy as np
import pandas as pd


def loss(z):
    return z - np.log(z) - 1


def losses(p):
    ratio = p.actual.pow(2).clip(lower=1e-12)
    return pd.DataFrame(
        {
            m: loss(ratio / p[m].pow(2).clip(lower=1e-12))
            for m in p
            if m
            in [
                "Ridge",
                "GARCH",
                "HAR",
                "Historical",
                "EWMA",
                "GJR-t",
                "Extended",
                "Boost",
                "Regime",
                "Transfer",
            ]
        }
    )


def evidence(p, h):
    observed = (p.actual - p.Ridge).shift(h)
    raw = pd.DataFrame(
        {
            "input": p.Historical,
            "prediction": p.Ridge,
            "error": observed.abs(),
            "residual": observed,
            "miss": 1 - p.coverage.shift(h),
            "stress": p.stress,
            "correlation": p.correlation,
        }
    )
    ref = raw.shift(21).rolling(126)
    z = (raw.rolling(21).mean() - ref.mean()) / ref.std().clip(lower=0.01)
    z[["input", "prediction", "residual", "correlation"]] = z[
        ["input", "prediction", "residual", "correlation"]
    ].abs()
    return z
