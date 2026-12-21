import numpy as np
import pandas as pd

from .features import features, targets
from .models import predict


def walk(frame, start=200, step=50):
    x, y = features(frame), targets(frame)
    if start > y.index.max() or step < 1:
        raise ValueError("Invalid folds")
    p = pd.concat(
        [
            predict(frame, x, y, t, min(t + step - 1, y.index.max()))
            for t in range(start, len(y), step)
        ]
    )
    return p.assign(actual=y.loc[p.index])


def scores(p, start=None, end=None):
    s = p.loc[start:end]
    if s.empty or not np.isfinite(s).all().all() or (s < 0).any().any():
        raise ValueError("Invalid replay")
    pred = s.drop(columns="actual")
    err = pred.sub(s.actual, axis=0)
    ratio = (
        pred.pow(2).clip(lower=1e-12).rdiv(s.actual.pow(2).clip(lower=1e-12), axis=0)
    )
    result = pd.DataFrame(
        {
            "mae": err.abs().mean(),
            "rmse": np.sqrt(err.pow(2).mean()),
            "qlike": (ratio - np.log(ratio) - 1).mean(),
            "n": len(s),
        }
    )
    if "historical" in result.index:
        result["mae_gain"] = result.loc["historical", "mae"] - result.mae
    return result
