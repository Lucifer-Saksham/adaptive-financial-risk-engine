import numpy as np
import pandas as pd

from . import HORIZON
from .data import validate


def features(frame):
    validate(frame)
    r = frame["return"].reset_index(drop=True)
    x = pd.DataFrame(
        {f"rv{k}": np.sqrt(252 * r.pow(2).rolling(k).mean()) for k in [1, 5, 22]}
    )
    x["momentum"] = r.rolling(5).sum()
    x["downside"] = np.sqrt(252 * r.clip(upper=0).pow(2).rolling(22).mean())
    return x.dropna()


def targets(frame):
    validate(frame)
    return np.sqrt(
        252
        * frame["return"]
        .reset_index(drop=True)
        .pow(2)
        .rolling(HORIZON)
        .mean()
        .shift(-HORIZON)
    ).dropna()


def eligible(x, y, t):
    idx = x.index.intersection(y.index)
    idx = idx[idx + HORIZON <= t]
    return x.loc[idx], y.loc[idx]


def extended(frame):
    x = features(frame)
    r = frame["return"].reset_index(drop=True)
    x["return_1"] = r
    for n in (10, 63):
        x[f"rv{n}"] = (252 * r.pow(2).rolling(n).mean()) ** 0.5
    x["momentum_22"] = r.rolling(22).sum()
    log = r.cumsum()
    x["drawdown"] = np.expm1(log - log.cummax().clip(lower=0))
    return x.dropna()
