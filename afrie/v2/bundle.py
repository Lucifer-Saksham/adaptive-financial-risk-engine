import json

import numpy as np
import pandas as pd

from afrie.market import WINDOWS
from afrie.models import ridge

from . import HORIZONS
from .management import policies
from .portfolio import budget, covariance, exposures, optimise
from .reliability import evidence
from .signals import CORE, signals, target
from .statistics import assess
from .tails import tails


def calibrate(r, a, h, start):
    x = signals(r, a)[CORE]
    y = target(r[a], h)
    t = start - 1500
    train = x.iloc[t - h - 755 : t - h + 1]
    test = x.iloc[t:start]
    pred = pd.Series(
        ridge().fit(train, y.loc[train.index]).predict(test), index=test.index
    ).clip(lower=1e-6)
    base = pd.DataFrame(
        {
            "input": x.rv22.loc[test.index],
            "prediction": pred,
            "error": (pred - y.loc[test.index]).abs().shift(h),
        }
    )
    ref = base.shift(21).rolling(126)
    z = (base.rolling(21).mean() - ref.mean()) / ref.std().clip(lower=0.01)
    return float(z.abs().max(axis=1).quantile(0.95))


def compile_results(r, root):
    result = {}
    for a in r:
        for h in HORIZONS:
            key = f"{a}-{h}"
            p = pd.read_parquet(root / f"{key}.parquet")
            limit = calibrate(r, a, h, r.index.get_loc(p.index[0]))
            managed, events = policies(r, a, h, p, limit)
            managed.to_parquet(root / f"{key}-policies.parquet")
            stats = assess(p, h, managed, events, limit)
            stats.update(json.loads((root / f"{key}.json").read_text()))
            stats["threshold"] = limit
            # Aggregate consecutive five-origin groups, excluding source observations.
            data = (
                p.join(evidence(p, h).add_prefix("signal_"))
                .join(managed.drop(columns="actual"))
                .drop(columns="correlation")
            )
            grouped = data.groupby(np.arange(len(p)) // 5).mean().round(7)
            grouped["date"] = p.index[4::5].strftime("%Y-%m-%d")
            stats["series"] = json.loads(grouped.to_json(orient="records"))
            result[key] = stats
    return result


def portfolios(r):
    returns = exposures(r[["USD", "GBP", "JPY"]]).iloc[-1500:]
    cov = covariance(returns.iloc[:500])
    weights = {
        "Balanced": np.ones(3) / 3,
        "Minimum variance": optimise(cov),
        "Risk parity": optimise(cov, True),
        "USD tilt": np.array([0.6, 0.2, 0.2]),
        "JPY tilt": np.array([0.2, 0.2, 0.6]),
    }
    obs = returns.iloc[500:]
    result = {}
    for k, w in weights.items():
        item = budget(obs, w)
        item["rolling"] = item["rolling"][::5]
        item.update(tails(obs, w))
        item["surface"] = [
            [
                float(w @ np.array([i, j, (i + j) / 2]))
                for i in np.linspace(-0.1, 0.1, 11)
            ]
            for j in np.linspace(-0.1, 0.1, 11)
        ]
        result[k] = item
    return result


def crises(root):
    p = pd.read_parquet(root / "crisis.parquet")
    return {
        name: json.loads(
            p.loc[a:b]
            .resample("W-FRI")
            .mean()
            .dropna()
            .rename_axis("date")
            .reset_index()
            .assign(date=lambda f: f.date.dt.strftime("%Y-%m-%d"))
            .to_json(orient="records")
        )
        for name, (a, b) in WINDOWS.items()
    }
