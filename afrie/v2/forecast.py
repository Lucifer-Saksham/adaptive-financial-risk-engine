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
    for label in ["GARCH", "GJR-t"]:
        start = perf_counter()
        result[label] = conditional(panel[asset], t, end, h, label == "GJR-t")
        times[label] = times.get(label, 0) + perf_counter() - start
    start = perf_counter()
    result["low"], result["high"] = interval(train[CORE], truth, test[CORE])
    times["Quantiles"] = times.get("Quantiles", 0) + perf_counter() - start
    if not np.isfinite(result).all().all():
        raise ValueError("Invalid model output")
    return result.clip(lower=1e-6).assign(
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
    p = p.join(calibration(p, h))
    p.to_parquet(root / f"{asset}-{h}.parquet")
    (root / f"{asset}-{h}.json").write_text(
        json.dumps({"transfer": peer_asset, "seconds": times, "rows": len(p)}, indent=2)
    )
    return p
