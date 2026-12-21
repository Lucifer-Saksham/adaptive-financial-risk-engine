import numpy as np
import pandas as pd
from scipy.stats import ks_2samp, wasserstein_distance

from .research import bands


def portfolio(seed, weight, shock):
    if not 0 <= weight <= 1:
        raise ValueError("Invalid allocation")
    rng = np.random.default_rng(seed)
    a, b = rng.standard_t(7, (2, 600)) * 0.008
    rho = np.where(np.arange(600) < 350, 0.15, 0.85)
    assets = pd.DataFrame(
        {"Growth": a, "Defensive": 0.65 * (a * rho + b * np.sqrt(1 - rho**2))}
    )
    weights = np.array([weight, 1 - weight])
    daily = assets @ weights
    nav = (1 + daily).cumprod()
    loss = -daily
    var = loss.quantile(0.95)
    return (
        pd.DataFrame(
            {
                "Portfolio": nav,
                "Growth": (1 + a).cumprod(),
                "Defensive": (1 + assets.Defensive).cumprod(),
            }
        ),
        assets,
        {
            "Annual volatility": daily.std() * np.sqrt(252),
            "Daily VaR · 95%": var,
            "Expected shortfall": loss[loss >= var].mean(),
            "Max drawdown": (nav / nav.cummax().clip(lower=1) - 1).min(),
            "Stress return": weight * shock + (1 - weight) * shock * 0.35,
        },
    )


def diagnostics(p, model):
    b = bands(p, model).dropna()
    actual = p.actual.loc[b.index]
    return {
        "Coverage": actual.between(b.lower, b.upper).mean(),
        "Mean width": (b.upper - b.lower).mean(),
    }


def distances(series):
    a, b = series.iloc[-315:-63], series.iloc[-63:]
    return {
        "KS distance": ks_2samp(a, b).statistic,
        "Wasserstein": wasserstein_distance(a, b),
    }


def horizon_study(f):
    r = f["return"].pow(2)
    pred = np.sqrt(252 * r.rolling(22).mean())
    return pd.DataFrame(
        [
            {
                "Sessions": h,
                "MAE": (pred - np.sqrt(252 * r.rolling(h).mean().shift(-h)))
                .abs()
                .iloc[200:-22]
                .mean(),
            }
            for h in [1, 5, 10, 22]
        ]
    )
