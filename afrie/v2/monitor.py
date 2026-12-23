"""The same gate is used for calibration, controlled replay and FX decisions."""

import numpy as np
import pandas as pd

from afrie.simulation import simulate

from .reliability import evidence
from .signals import target


def monitor(r, h):
    return evidence(
        pd.DataFrame(
            {
                "Historical": np.sqrt(252 * r.pow(2).rolling(22).mean()),
                "actual": target(r, h),
            }
        ),
        h,
    )


def gates(z):
    return z.rolling(3).min()


def episode(z, start, limit):
    checks = gates(z).iloc[start : start + 252 : 21]
    if len(checks) != 12 or not np.isfinite(checks).all().all():
        raise ValueError("Incomplete episode")
    active = checks.to_numpy() > limit
    at = np.flatnonzero(active.any(axis=1))
    emitted = []
    for col in active.T:
        last = -3
        for i in np.flatnonzero(col):
            if i - last >= 3:
                emitted.append(int(i))
                last = i
    return {
        "peak": float(checks.max().max()),
        "detected": int(bool(len(at))),
        "delay": int(at[0] * 21) if len(at) else np.nan,
        "alarms": len(set(emitted)),
        "occupancy": active.any(axis=1).mean(),
        "reading": (z.iloc[start : start + 250] > limit).any(axis=1).mean(),
    }


def calibrate(r, h, start):
    def peak(path, i):
        return episode(monitor(path, h), i, np.inf)["peak"]

    stable = [
        peak(simulate("stable", seed)["return"], 350) for seed in range(3000, 3100)
    ]
    historical = [
        peak(r[a].iloc[:start], i)
        for a in r
        for i in range(start - 1500, start - 249, 250)
    ]
    return max(
        float(np.quantile(values, 0.9, method="higher"))
        for values in (stable, historical)
    )
