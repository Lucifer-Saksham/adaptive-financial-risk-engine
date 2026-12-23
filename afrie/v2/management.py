from time import perf_counter

import numpy as np
import pandas as pd

from afrie.models import ridge

from .monitor import gates, monitor
from .reliability import losses, qlike
from .signals import CORE, signals, target


def better(actual, new, old):
    return (
        qlike(actual**2, new**2, False).mean() < qlike(actual**2, old**2, False).mean()
    )


def policies(panel, asset, h, p, threshold, controlled=False):
    x = signals(panel, asset)[CORE]
    y = target(panel[asset], h)
    start = panel.index.get_loc(p.index[0])
    if not p.index.equals(panel.index[start : start + len(p)]) or not np.allclose(
        y.loc[p.index], p.actual
    ):
        raise ValueError("Unaligned outcomes")

    def fit(cut):
        train = x.iloc[cut - h - 755 : cut - h + 1]
        if len(train) != 756 or train.isna().any().any():
            raise ValueError("Training window unavailable")
        variance = y.loc[train.index] ** 2
        model = ridge().fit(train, np.log(variance + 1e-12))
        return model, float(np.mean(variance / np.exp(model.predict(train))))

    def predict(model, dates):
        estimator, factor = model
        values = np.sqrt(factor * np.exp(estimator.predict(x.loc[dates])))
        if not np.isfinite(values).all() or min(values) <= 0:
            raise ValueError("Invalid management forecast")
        return values

    out = pd.DataFrame(index=p.index)
    checks = gates(monitor(panel[asset], h)).loc[p.index]
    audit = []
    initial = fit(start)
    out["Static"] = predict(initial, p.index)
    for policy, key in [
        ("Scheduled", None),
        ("Drift", "input"),
        ("Performance", "error"),
    ]:
        out[policy] = out.Static
        incumbent = initial
        pending = None
        version = last = 0
        budget = 24
        for j in range(63, len(p), 21):
            now = perf_counter()
            score = 0.0
            cut = start + j
            dates = p.index[j:]
            before = version
            if pending is not None:
                if j - version < 20 + h:
                    continue
                shadow, previous = pending
                idx = p.index[version : version + 20]
                decision = "retain"
                if better(
                    p.actual.loc[idx], predict(shadow, idx), out.loc[idx, policy]
                ):
                    incumbent, version = shadow, previous
                    out.loc[dates, policy] = predict(incumbent, dates)
                    decision = "rollback"
                pending = None
                cut = None
            elif j - last >= 63 and budget:
                if key:
                    score = checks[key].iloc[j]
                    if not score > threshold:
                        continue
                    cut -= h + 40
                candidate = fit(cut)
                budget -= 1
                last = j
                decision = "promote"
                if key:
                    val = p.index[j - h - 39 : j - h + 1]
                    if not better(
                        p.actual.loc[val],
                        predict(candidate, val),
                        predict(incumbent, val),
                    ):
                        decision = "reject"
                    else:
                        pending = incumbent, version
                if decision == "promote":
                    incumbent, version = candidate, j
                    out.loc[dates, policy] = predict(incumbent, dates)
            else:
                continue
            audit.append(
                {
                    "date": str(p.index[j].date()),
                    "policy": policy,
                    "decision": decision,
                    "version": version,
                    "previous": before,
                    "fit_cut": cut,
                    "score": float(score),
                    "remaining": budget,
                    "seconds": perf_counter() - now,
                }
            )
    if not controlled:
        members = ["Ridge", "GARCH", "EWMA"]
        cost = losses(p)[members].shift(h).rolling(63).mean()
        weights = np.exp(-cost.clip(upper=20)).fillna(1.0)
        out["Dynamic"] = (p[members] * weights).sum(axis=1) / weights.sum(axis=1)
        out["Equal"] = p[members].mean(axis=1)
        out["Switcher"] = p.Ridge.where(p.stress < 0.65, p["GJR-t"])
    return out.assign(actual=p.actual), audit
