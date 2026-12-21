"""Retrospective reliability study with a prospective shadow evaluation."""

import json
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

from .analytics import diagnostics
from .evaluation import scores
from .features import eligible, features, targets
from .market import replay
from .models import ridge
from .monitoring import monitor, persistent_health
from .research import paired_interval
from .validation import strength


def compare(frame, start, threshold=None):
    x, y = features(frame), targets(frame)
    idx = y.loc[start:].index
    out = pd.DataFrame(index=idx)
    log = []

    def fit(t):
        a, b = eligible(x, y, t)
        if len(a) < 756:
            raise ValueError("Need 756 eligible labels")
        return ridge().fit(a.tail(756), b.tail(756))

    initial = fit(start)
    for name in ["static", "scheduled", "adaptive"]:
        out[name] = np.maximum(initial.predict(x.loc[idx]), 1e-6)
        if name == "static":
            continue
        last = start
        active = start
        previous = None
        for t in range(start + 63, idx[-1] + 1, 63 if name == "scheduled" else 21):
            before = perf_counter()
            if name == "adaptive":
                if previous is not None:
                    old, prior = previous
                    span = slice(active, active + 14)
                    restore = (old.loc[span] - y.loc[span]).abs().mean() < (
                        out.loc[span, name] - y.loc[span]
                    ).abs().mean()
                    log.append(
                        [
                            name,
                            t,
                            active,
                            prior,
                            "rollback" if restore else "retain",
                            perf_counter() - before,
                        ]
                    )
                    if restore:
                        out.loc[t:, name] = old.loc[t:]
                        active = prior
                    previous = None
                    continue
                h = monitor(x.rv5, out.loc[:t, name], y, 63)
                if (
                    t - last < 63
                    or persistent_health(h, threshold).iloc[-1]
                    != "Adaptation candidate"
                ):
                    continue
                last = t
                validation = x.loc[t - 46 : t - 5]
                trial = fit(t - 47)
                truth = y.loc[validation.index]
                if (
                    truth - np.maximum(trial.predict(validation), 1e-6)
                ).abs().mean() >= (
                    truth - out.loc[validation.index, name]
                ).abs().mean():
                    log.append(
                        [name, t, active, t - 47, "reject", perf_counter() - before]
                    )
                    continue
                previous = out[name].copy(), active
            m = fit(t)
            out.loc[t:, name] = np.maximum(m.predict(x.loc[t : idx[-1]]), 1e-6)
            log.append([name, t, active, t, "promote", perf_counter() - before])
            active = t
    return out.assign(actual=y.loc[idx]), pd.DataFrame(
        log,
        columns=["policy", "decision", "incumbent", "candidate", "action", "seconds"],
    )


def study():
    p = replay()
    root = Path("private")
    folder = root / (root / "active.txt").read_text()
    rates = pd.read_parquet(folder / "rates.parquet")
    r = np.log(rates.USD).diff().dropna()
    frame = pd.DataFrame({"session": range(len(r)), "return": r.values})
    x, y = features(frame), targets(frame)
    train = r.index.searchsorted("2005-01-01")
    start = r.index.searchsorted("2020-01-01")
    a, b = eligible(x, y, train)
    calibration = x.loc[train : start - 1]
    pred = pd.Series(
        ridge().fit(a.tail(756), b.tail(756)).predict(calibration),
        index=calibration.index,
    ).clip(lower=1e-6)
    threshold = float(strength(monitor(x.rv5, pred, y, 63)).quantile(0.95))
    result, events = compare(frame, start, threshold)
    result.index = r.index[result.index]
    events.to_parquet(folder / "policy-events.parquet")
    result.to_parquet(folder / "policy-fx.parquet")
    metrics = scores(result)
    print(threshold, metrics.to_string(), events.groupby(["policy", "action"]).size())
    test = p.loc["2020":]
    stats = {
        m: {**diagnostics(test, m), "mae_gain_ci": paired_interval(test, m).tolist()}
        for m in test.columns[:-1]
    }
    (folder / "fx-analysis.json").write_text(
        json.dumps(
            {"threshold": threshold, "metrics": metrics.to_dict(), "intervals": stats},
            indent=2,
        )
    )
    print(stats["garch"])


if __name__ == "__main__":
    study()
