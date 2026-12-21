import numpy as np
import pandas as pd

from . import HORIZON
from .features import eligible, features, targets
from .models import ridge


def paired_interval(p, model, block=20, seed=7):
    d = ((p.historical - p.actual).abs() - (p[model] - p.actual).abs()).to_numpy()
    n = len(d)
    if not HORIZON <= block <= n:
        raise ValueError("Invalid block length")
    starts = np.random.default_rng(seed).integers(
        n, size=(1000, int(np.ceil(n / block)))
    )
    indices = ((starts[:, :, None] + np.arange(block)) % n).reshape(1000, -1)[:, :n]
    return np.quantile(d[indices].mean(axis=1), [0.025, 0.975])


def bands(p, model):
    radius = (p.actual - p[model]).abs().shift(HORIZON).rolling(100).quantile(0.9)
    return pd.DataFrame(
        {"lower": (p[model] - radius).clip(lower=0), "upper": p[model] + radius}
    )


def ablation(frame):
    x, y = features(frame), targets(frame)
    rows = []
    for t in range(200, len(y), 50):
        a, b = eligible(x, y, t)
        test = x.loc[t : min(t + 49, y.index.max())]
        out = pd.DataFrame(index=test.index)
        for key, columns in [("full", list(x)), ("rv_only", list(x)[:3])]:
            out[key] = np.maximum(
                ridge().fit(a[columns], b).predict(test[columns]), 1e-6
            )
        rows.append(out)
    return pd.concat(rows).assign(actual=y)


def sensitivity(frame):
    """Block permutation on out-of-fold data. No refits on perturbed test observations."""
    x, y = features(frame), targets(frame)
    rows = []
    for t in range(200, len(y), 50):
        test = x.loc[t : min(t + 49, y.index[-1])]
        reg = ridge().fit(*eligible(x, y, t))
        actual = y.loc[test.index]
        error = abs(actual - np.maximum(reg.predict(test), 1e-6))
        for col in test:
            shifted = test.copy()
            shifted[col] = np.roll(test[col].to_numpy(), 10)
            change = abs(actual - np.maximum(reg.predict(shifted), 1e-6)) - error
            rows.append(pd.DataFrame({"feature": col, "mae_change": change}))
    return (
        pd.concat(rows)
        .groupby("feature")
        .mean()
        .sort_values("mae_change", ascending=False)
    )
