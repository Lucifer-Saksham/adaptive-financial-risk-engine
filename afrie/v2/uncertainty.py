import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor


def interval(x, y, test):
    fits = [
        HistGradientBoostingRegressor(
            loss="quantile",
            quantile=q,
            max_iter=45,
            max_leaf_nodes=10,
            early_stopping=False,
            random_state=7,
        )
        .fit(x, y)
        .predict(test)
        for q in (0.05, 0.95)
    ]
    return np.maximum(np.sort(fits, axis=0), 0)


def calibration(p, h):
    residual = (p.actual - p.Ridge).abs().shift(h)
    radius = residual.rolling(125).quantile(0.9)
    score = pd.DataFrame(index=p.index)
    score["coverage"] = p.actual.between(p.low, p.high).astype(float)
    score["width"] = p.high - p.low
    score["pinball"] = (
        sum(
            np.maximum(q * (p.actual - b), (q - 1) * (p.actual - b))
            for q, b in [(0.05, p.low), (0.95, p.high)]
        )
        / 2
    )
    score["rolling_coverage"] = (
        ((p.actual - p.Ridge).abs() <= radius).where(radius.notna()).astype(float)
    )
    score["lower"] = (p.Ridge - radius).clip(lower=0)
    score["upper"] = p.Ridge + radius
    return score
