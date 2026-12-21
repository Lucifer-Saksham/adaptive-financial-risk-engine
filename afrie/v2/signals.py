import numpy as np
import pandas as pd

from . import HORIZONS

CORE = ["rv1", "rv5", "rv22", "momentum", "downside"]


def target(r: pd.Series, h: int):
    if h not in HORIZONS:
        raise ValueError("Unsupported horizon")
    return np.sqrt(252 * r.pow(2).rolling(h).mean().shift(-h))


def signals(panel: pd.DataFrame, asset: str):
    r = panel[asset]
    sq = r**2
    x = pd.DataFrame(
        {f"rv{n}": np.sqrt(252 * sq.rolling(n).mean()) for n in (1, 5, 22, 63)}
    )
    x["momentum"] = r.rolling(5).sum()
    x["downside"] = np.sqrt(252 * r.clip(upper=0).pow(2).rolling(22).mean())
    x["ewma"] = np.sqrt(252 * sq.ewm(alpha=0.06, adjust=False).mean())
    x["persistence"] = sq.rolling(63).corr(sq.shift())
    x["skew"] = r.rolling(63).skew()
    x["kurtosis"] = r.rolling(63).kurt()
    x["drawdown"] = np.expm1(r.cumsum() - r.cumsum().cummax())
    peer = panel.drop(columns=asset).mean(axis=1)
    x["correlation"] = r.rolling(63).corr(peer)
    x["instability"] = x.correlation.diff(21).abs()
    x["tail"] = (r.abs() > 2 * r.rolling(63).std().shift()).rolling(22).mean()
    return x.replace([np.inf, -np.inf], np.nan)
