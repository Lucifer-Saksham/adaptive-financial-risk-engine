import numpy as np
import pandas as pd

from .monitor import gates
from .reliability import losses, qlike, scores


def draws(d, block=40, replications=2000):
    """Circular block sums with exact final partial block."""
    x = np.asarray(d, float)
    n = len(x)
    if n < block or block < 1 or x.ndim != 1 or not np.isfinite(x).all():
        raise ValueError("Incomplete pairs")
    starts = np.random.default_rng(42).integers(
        n, size=(replications, (n + block - 1) // block)
    )
    sizes = np.minimum(block, n - np.arange(0, n, block))
    total = np.r_[0, np.cumsum(np.tile(x, 2))]
    return (total[starts + sizes] - total[starts]).sum(axis=1) / n


def bootstrap(d, block=40):
    return np.quantile(draws(d, block), [0.025, 0.975]).tolist()


def compare(left, right):
    if (
        not left.index.equals(right.index)
        or left.index.has_duplicates
        or not left.index.is_monotonic_increasing
    ):
        raise ValueError("Unaligned dates")
    diff = left - right
    mean = float(diff.mean())
    null = draws(diff - mean)
    if np.count_nonzero(abs(null) >= abs(mean)) < 20:
        null = draws(diff - mean, replications=19999)
    return {
        "delta": mean,
        "ci": bootstrap(diff),
        "short": bootstrap(diff, 20),
        "long": bootstrap(diff, 80),
        "n": len(diff),
        "missing": 0,
        "p": float((1 + sum(abs(null) >= abs(mean))) / (len(null) + 1)),
    }


def holm(rows):
    peak = 0.0
    for i, row in enumerate(sorted(rows, key=lambda r: r["p"])):
        peak = max(peak, (len(rows) - i) * row["p"])
        row["adjusted"] = min(1.0, peak)


def assess(p, h, managed, events, threshold, z):
    loss = losses(p)
    ranks = scores(p[[*loss, "actual"]]).sort_values("qlike")
    ranks["ci"] = [bootstrap(loss.Historical - loss[m]) for m in ranks.index]
    stress = p.stress >= 0.65
    ranks["stress"] = loss[stress].mean()
    ranks["normal"] = loss[~stress].mean()
    zones = {}
    for label, mask in [
        ("All", p.actual.notna()),
        ("Stress", stress),
        ("Normal", ~stress),
    ]:
        s = p.loc[mask]
        zones[label] = {
            **s[
                [
                    "coverage",
                    "width",
                    "pinball",
                    "rolling_coverage",
                    "rolling_width",
                    "interval_score",
                ]
            ]
            .mean()
            .to_dict(),
            "n": len(s),
            "rolling_n": int(s.rolling_coverage.count()),
            "below": (s.actual < s.low).mean(),
            "above": (s.actual > s.high).mean(),
        }
    policy = scores(managed).sort_values("qlike")
    for name in policy.index:
        logs = [e for e in events if e["policy"] == name]
        policy.loc[name, "updates"] = sum(e["decision"] == "promote" for e in logs)
        for action in ["reject", "rollback"]:
            policy.loc[name, action] = sum(e["decision"] == action for e in logs)
        policy.loc[name, "seconds"] = sum(e["seconds"] for e in logs)
    comparisons = {}
    for left, right in [
        ("GJR-t", "GARCH"),
        ("GJR-t", "Ridge"),
        ("GJR-t", "EWMA"),
        ("Scheduled", "Static"),
        ("Performance", "Scheduled"),
    ]:

        def series(name):
            if name in loss:
                return loss[name]
            return pd.Series(
                qlike(managed.actual**2, managed[name] ** 2), index=managed.index
            )

        comparisons[left + " vs " + right] = compare(series(left), series(right))
    a, b = ranks.index[:2]
    lead = compare(loss[a], loss[b])
    lead["pair"] = a + " vs " + b
    checks = gates(z)
    available = np.arange(len(p)) >= 63
    available &= (np.arange(len(p)) % 21) == 0
    future = loss.Ridge.shift(-21).rolling(21).mean()
    valid = z.notna().all(axis=1) & future.notna()
    reference = loss.Ridge.shift(h).rolling(126).mean()
    valid &= reference.notna()
    high = future > reference * 1.5
    alerts = {}
    for key in z:
        alert = (checks[key] > threshold) & valid & available
        alerts[key] = {
            "count": int(alert.sum()),
            "precision": float(high[alert].mean()) if alert.any() else None,
        }
    return {
        "comparisons": comparisons,
        "lead": lead,
        "coverage_ci": bootstrap(p.coverage),
        "crossings": int(p.crossed.sum()),
        "unavailable": int(z.isna().any(axis=1).sum()),
        "models": ranks.to_dict("index"),
        "zones": zones,
        "policies": policy.to_dict("index"),
        "events": events,
        "alerts": alerts,
        "prevalence": float(high[valid & available].mean()),
        "transitions": int(stress.diff().iloc[1:].sum()),
        "persistence": float(stress.eq(stress.shift()).iloc[1:].mean()),
    }
