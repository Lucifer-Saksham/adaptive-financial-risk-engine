import json

import numpy as np
import pandas as pd

from afrie.market import WINDOWS

from . import HORIZONS
from .analytics import reconcile
from .management import policies
from .monitor import monitor
from .portfolio import budget, covariance, exposures, optimise
from .statistics import assess, holm
from .tails import tails


def compile_results(r, root, limits):
    result = {}
    for a in r:
        for h in HORIZONS:
            key = f"{a}-{h}"
            p = pd.read_parquet(root / f"{key}.parquet")
            limit = limits[h]
            z = monitor(r[a], h).loc[p.index]
            managed, events = policies(r, a, h, p, limit)
            managed.to_parquet(root / f"{key}-policies.parquet")
            stats = assess(p, h, managed, events, limit, z)
            stats.update(json.loads((root / f"{key}.json").read_text()))
            stats["threshold"] = limit
            reconcile(p, managed, stats)
            # Aggregate consecutive five-origin groups, excluding source observations.
            data = (
                p.drop(columns=["interval_score", "rolling_width", "crossed"])
                .join(z.add_prefix("signal_"))
                .join(managed.drop(columns="actual"))
                .drop(columns="correlation")
            )
            grouped = data.groupby(np.arange(len(p)) // 5).mean().round(7)
            grouped["date"] = p.index[4::5].strftime("%Y-%m-%d")
            stats["series"] = json.loads(grouped.to_json(orient="records"))
            result[key] = stats
    holm([row for m in result.values() for row in m["comparisons"].values()])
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
