"""Independent detector calibration and a shadow challenger with a rollback window."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from .experiments import detection
from .features import eligible, features, targets
from .models import ridge
from .monitoring import monitor
from .simulation import SCENARIOS, simulate


def baseline(frame):
    x, y = features(frame), targets(frame)
    model = ridge().fit(*eligible(x, y, 200))
    p = pd.Series(
        model.predict(x.loc[200 : y.index[-1]]), index=y.loc[200:].index
    ).clip(lower=1e-6)
    z = monitor(x.rv5, p, y)
    return x, y, p, z


def strength(z):
    return (
        pd.concat([z.input, z.prediction, z.loss], axis=1)
        .max(axis=1)
        .where(z.health != "warming")
    )


def calibrate():
    controls = [
        strength(baseline(simulate("stable", s))[3]).dropna() for s in range(500, 520)
    ]
    return float(pd.concat(controls).quantile(0.95))


def challenger(x, y, p, threshold, cooldown=50):
    p = p.copy()
    events = []
    previous = None
    last_trial = 200
    current = 200
    for t in range(250, p.index[-1] + 1, 10):
        if previous is not None:
            if t - current < 30:
                continue
            span = slice(current, current + 19)
            old, version = previous
            restore = (p.loc[span] - y.loc[span]).abs().mean() > (
                old.loc[span] - y.loc[span]
            ).abs().mean()
            events.append((t, "rollback" if restore else "retain", current, version))
            if restore:
                p.loc[t:] = old.loc[t:]
                current = version
            previous = None
            continue
        if t - last_trial < cooldown:
            continue
        if strength(monitor(x.rv5, p.loc[:t], y)).loc[t] <= threshold:
            continue
        last_trial = t

        def fitted(cut, x=x, y=y):
            a, b = eligible(x, y, cut)
            return ridge().fit(a.tail(120), b.tail(120))

        val = x.loc[t - 24 : t - 5]
        pred = np.maximum(fitted(t - 25).predict(val), 1e-6)
        actual = y.loc[val.index]
        promote = (actual - pred).abs().mean() < (
            actual - p.loc[val.index]
        ).abs().mean()
        events.append((t, "promote" if promote else "reject", current, t - 25))
        if promote:
            previous = p.copy(), current
            p.loc[t:] = np.maximum(fitted(t).predict(x.loc[t : p.index[-1]]), 1e-6)
            current = t
    return p, pd.DataFrame(
        events, columns=["decision", "action", "incumbent", "comparison"]
    )


def study(seeds=range(700, 720), scenarios=SCENARIOS[:5]):
    threshold = calibrate()
    rows = []
    for scenario in scenarios:
        for seed in seeds:
            x, y, p, z = baseline(simulate(scenario, seed))
            z.loc[z.health != "warming", "health"] = "healthy"
            z.loc[strength(z) > threshold, "health"] = "watch"
            row = {
                "scenario": scenario,
                "seed": seed,
                "threshold": threshold,
                **detection(z, scenario),
                "static": float((p - y).abs().mean()),
            }
            for cooldown in (40, 60):
                a, e = challenger(x, y, p, threshold, cooldown)
                row[str(cooldown)] = float((a - y).abs().mean())
                for action in ["promote", "reject", "rollback", "retain"]:
                    row[action + str(cooldown)] = int((e.action == action).sum())
            rows.append(row)
    return rows


if __name__ == "__main__":
    rows = study()
    out = Path("runs/validation-v3.json")
    out.parent.mkdir(exist_ok=True)
    with out.open("x") as file:
        json.dump(rows, file, indent=2, allow_nan=False)
    print(pd.DataFrame(rows).groupby("scenario").mean(numeric_only=True).to_string())
