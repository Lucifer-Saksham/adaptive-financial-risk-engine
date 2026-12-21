import numpy as np

from afrie.evaluation import scores

from .reliability import evidence, losses


def bootstrap(d):
    rng = np.random.default_rng(42)
    n = len(d)
    if n < 40:
        raise ValueError("Short sample")
    ix = (rng.integers(n, size=(1000, int(np.ceil(n / 40)), 1)) + np.arange(40)) % n
    means = np.asarray(d)[ix.reshape(1000, -1)[:, :n]].mean(axis=1)
    return np.quantile(means, [0.025, 0.975]).tolist()


def assess(p, h, managed, events, threshold):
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
            **s[["coverage", "width", "pinball", "rolling_coverage"]].mean().to_dict(),
            "n": len(s),
            "below": (s.actual < s.low).mean(),
            "above": (s.actual > s.high).mean(),
        }
    policy = scores(managed).sort_values("qlike")
    for name in policy.index:
        logs = [e for e in events if e["policy"] == name]
        policy.loc[name, "updates"] = sum(e["decision"] == "promote" for e in logs)
        policy.loc[name, "seconds"] = sum(e["seconds"] for e in logs)
    z = evidence(p, h)
    future = loss.Ridge.shift(-21).rolling(21).mean()
    valid = z.notna().all(axis=1) & future.notna()
    high = future > loss.Ridge.shift(h).rolling(126).mean() * 1.5
    alerts = {}
    for key in z:
        alert = (z[key] > threshold) & valid
        alerts[key] = {
            "count": int(alert.sum()),
            "precision": float(high[alert].mean()) if alert.any() else None,
        }
    return {
        "models": ranks.to_dict("index"),
        "zones": zones,
        "policies": policy.to_dict("index"),
        "events": events,
        "alerts": alerts,
        "prevalence": float(high[valid].mean()),
        "transitions": int(stress.diff().iloc[1:].sum()),
        "persistence": float(stress.eq(stress.shift()).iloc[1:].mean()),
    }
