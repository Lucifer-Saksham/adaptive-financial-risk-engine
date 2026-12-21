from time import perf_counter

import numpy as np
import pandas as pd

from afrie.models import ridge

from .reliability import evidence, losses
from .signals import CORE, signals, target


def policies(panel, asset, h, p, threshold):
    x = signals(panel, asset)[CORE]
    y = target(panel[asset], h)
    start = panel.index.get_loc(p.index[0])

    def fit(i):
        a = x.iloc[i - h - 755 : i - h + 1]
        if len(a) != 756:
            raise ValueError("Training window unavailable")
        return ridge().fit(a, y.loc[a.index])

    def predict(m, idx):
        return np.maximum(m.predict(x.loc[idx]), 1e-6)

    out = pd.DataFrame(index=p.index)
    z = evidence(p, h)
    audit = []
    initial = fit(start)
    out["Static"] = predict(initial, p.index)
    for policy, key in [
        ("Scheduled", None),
        ("Drift", "input"),
        ("Performance", "error"),
    ]:
        out[policy] = out.Static
        pending = None
        version = 0
        last = 0
        budget = 24
        for j in range(63, len(p), 21):
            now = perf_counter()
            decision = "skip"
            score = 0.0
            i = start + j
            if pending is not None:
                if j - version < 20 + h:
                    continue
                old, previous = pending
                idx = p.index[version : version + 20]
                decision = "retain"
                if (old.loc[idx] - p.actual.loc[idx]).abs().mean() < (
                    out.loc[idx, policy] - p.actual.loc[idx]
                ).abs().mean():
                    out.loc[p.index[j] :, policy] = old.iloc[j:]
                    version = previous
                    decision = "rollback"
                pending = None
            elif j - last >= 63 and budget:
                if key:
                    score = z[key].iloc[j - 2 : j + 1].min(skipna=False)
                    if not score > threshold:
                        continue
                decision = "promote"
                last = j
                budget -= 1
                if key:
                    val = p.index[j - h - 39 : j - h + 1]
                    candidate = fit(i - h - 40)
                    if (p.actual.loc[val] - predict(candidate, val)).abs().mean() >= (
                        p.actual.loc[val] - out.loc[val, policy]
                    ).abs().mean():
                        decision = "reject"
                    else:
                        pending = out[policy].copy(), version
                if decision == "promote":
                    out.loc[p.index[j] :, policy] = predict(fit(i), p.index[j:])
                    version = j
            if decision != "skip":
                audit.append(
                    {
                        "date": str(p.index[j].date()),
                        "policy": policy,
                        "decision": decision,
                        "version": version,
                        "score": float(score),
                        "remaining": budget,
                        "seconds": perf_counter() - now,
                    }
                )
    members = ["Ridge", "GARCH", "EWMA"]
    cost = losses(p)[members].shift(h).rolling(63).mean()
    weights = np.exp(-cost.clip(upper=20)).fillna(1.0)
    out["Dynamic"] = (p[members] * weights).sum(axis=1) / weights.sum(axis=1)
    out["Equal"] = p[members].mean(axis=1)
    out["Switcher"] = p.Ridge.where(p.stress < 0.65, p["GJR-t"])
    return out.assign(actual=p.actual), audit
