import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor


def interval(x, y, test, diagnostics=False):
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
    bounds = np.maximum(np.sort(fits, axis=0), 0)
    return (*bounds, fits[0] > fits[1]) if diagnostics else bounds


def calibration(p, h):
    if (
        (p.low < 0).any()
        or (p.low > p.high).any()
        or not np.isfinite(p[["low", "high", "Ridge"]]).all().all()
    ):
        raise ValueError("Invalid interval")
    residual = (p.actual - p.Ridge).abs().shift(h)
    radius = residual.rolling(125).quantile(0.9)
    score = pd.DataFrame(index=p.index)
    score["coverage"] = (
        p.actual.between(p.low, p.high).astype(float).where(p.actual.notna())
    )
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
    score["interval_score"] = score.width + 20 * (
        (p.low - p.actual).clip(lower=0) + (p.actual - p.high).clip(lower=0)
    )
    score["rolling_width"] = score.upper - score.lower
    score.loc[p.actual.isna(), "rolling_coverage"] = np.nan
    return score
