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
