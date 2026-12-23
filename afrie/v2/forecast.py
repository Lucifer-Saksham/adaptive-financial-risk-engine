import json
from time import perf_counter

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from threadpoolctl import threadpool_limits

from afrie.models import ridge

from .econometrics import conditional
from .signals import CORE, signals, target
from .states import filtered
from .uncertainty import calibration, interval


def log_fit(train, truth, test):
    """Global training-only retransformation. Conditional bias can remain."""
    model = ridge().fit(train, np.log(truth**2 + 1e-12))
    factor = np.mean(truth**2 / np.exp(model.predict(train)))
    return np.sqrt(factor * np.exp(model.predict(test)))


def scaled(base, actual, h):
    if (base <= 0).any() or not np.isfinite(base).all():
        raise ValueError("Nonpositive scaling input")
    ratio = (actual / base) ** 2
    return base * np.sqrt(ratio.shift(h).rolling(125).mean())


def fit_fold(panel, asset, h, t, end, x, peer, y, yp, times):
    train = x.iloc[85 : t - h + 1]
    test = x.iloc[t:end]
    truth = y.loc[train.index]
    result = test[["rv22", "ewma"]].rename(
        columns={"rv22": "Historical", "ewma": "EWMA"}
    )
    for label, model, columns in [
        ("Ridge", ridge(), CORE),
        ("HAR", LinearRegression(), CORE[:3]),
        (
            "Boost",
            HistGradientBoostingRegressor(
                max_iter=40, random_state=7, early_stopping=False
            ),
            CORE,
        ),
        ("Extended", ridge(), list(x.columns[:-1])),
        ("Regime", ridge(), CORE + ["stress"]),
        ("Transfer", ridge(), CORE),
    ]:
        start = perf_counter()
        a, b = (
            (peer.loc[train.index], yp.loc[train.index])
            if label == "Transfer"
            else (train, truth)
        )
        result[label] = model.fit(a[columns], b).predict(test[columns])
        times[label] = times.get(label, 0) + perf_counter() - start
    for label, cols in [("LogCore", CORE), ("LogExtended", list(x.columns[:-1]))]:
        start = perf_counter()
        result[label] = log_fit(train[cols], truth, test[cols])
        times[label] = times.get(label, 0) + perf_counter() - start
    for label in ["GARCH", "GJR-t"]:
        start = perf_counter()
        result[label] = conditional(panel[asset], t, end, h, label == "GJR-t")
        times[label] = times.get(label, 0) + perf_counter() - start
    start = perf_counter()
    result["low"], result["high"], result["crossed"] = interval(
        train[CORE], truth, test[CORE], True
    )
    times["Quantiles"] = times.get("Quantiles", 0) + perf_counter() - start
    if not np.isfinite(result).all().all():
        raise ValueError("Invalid model output")
    if (result.drop(columns=["low", "high", "crossed"]) <= 0).any().any():
        raise ValueError("Nonpositive forecast")
    return result.assign(
        actual=y.loc[test.index], stress=test.stress, correlation=test.correlation
    )


def forecast(panel, asset, h, root, n=1500):
    peer_asset = next(a for a in sorted(panel) if a != asset)
    x = signals(panel, asset).assign(stress=filtered(panel[asset]))
    peer = signals(panel, peer_asset)
    y, yp = target(panel[asset], h), target(panel[peer_asset], h)
    end = len(panel) - 20
    times = {}
    parts = []
    if end - n < 300:
        raise ValueError("Short panel")
    with threadpool_limits(limits=1):
        for t in range(end - n, end, 125):
            try:
                parts.append(
                    fit_fold(
                        panel, asset, h, t, min(end, t + 125), x, peer, y, yp, times
                    )
                )
            except (ValueError, RuntimeError, ArithmeticError) as exc:
                (root / f"{asset}-{h}-failed.json").write_text(
                    json.dumps({"session": t, "error": str(exc), "timing": times})
                )
                raise
    p = pd.concat(parts)
    start = perf_counter()
    first = end - n - 125 - h
    train = x.iloc[85 : first - h + 1][CORE]
    if len(train) < 60:
        raise ValueError("Insufficient calibration history")
    pre = x.iloc[first : end - n][CORE]
    previous = pd.Series(
        ridge().fit(train, y.loc[train.index]).predict(pre), index=pre.index
    )
    base = pd.concat([previous, p.Ridge])
    p["Scaled"] = scaled(base, y.loc[base.index], h).loc[p.index]
    if not np.isfinite(p.Scaled).all() or (p.Scaled <= 0).any():
        raise ValueError("Scale failed")
    times["Scaled"] = perf_counter() - start + times["Ridge"]
    p = p.join(calibration(p, h))
    p.to_parquet(root / f"{asset}-{h}.parquet")
    (root / f"{asset}-{h}.json").write_text(
        json.dumps({"transfer": peer_asset, "seconds": times, "rows": len(p)}, indent=2)
    )
    return p
