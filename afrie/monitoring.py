import pandas as pd

from . import HORIZON


def monitor(signal, pred, actual, window=20):
    # Index by decision session. Unknown errors remain unavailable.
    err = (pred - actual.reindex(pred.index)).abs().shift(HORIZON)
    stats = pd.DataFrame(
        {"input": signal.reindex(pred.index), "prediction": pred, "loss": err}
    )
    current = stats.rolling(window)
    ref = current.mean().shift(window)
    z = (current.mean() - ref) / current.std().shift(window).clip(lower=1e-8)
    z[["input", "prediction"]] = z[["input", "prediction"]].abs()
    z["matured"] = err.expanding().count()
    z["health"] = "healthy"
    z.loc[z[["input", "prediction"]].max(axis=1) > 2.5, "health"] = "watch"
    z.loc[z.loss > 2.5, "health"] = "degraded"
    z.loc[z.loss.isna(), "health"] = "warming"
    return z


def persistent_health(z, threshold, days=3):
    if days < 1 or threshold <= 0:
        raise ValueError("Invalid persistence settings")
    health = pd.Series("Healthy", index=z.index)
    health.loc[z[["input", "prediction"]].max(axis=1) > threshold] = "Watch"
    bad = z.loss > threshold
    health.loc[bad] = "Degrading"
    health.loc[bad.rolling(days).sum() == days] = "Adaptation candidate"
    health.loc[z.loss.isna()] = "Insufficient evidence"
    return health
