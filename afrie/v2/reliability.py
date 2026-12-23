import numpy as np
import pandas as pd

MODELS = [
    "Ridge",
    "GARCH",
    "HAR",
    "Historical",
    "EWMA",
    "GJR-t",
    "Extended",
    "Boost",
    "Regime",
    "Transfer",
    "Scaled",
    "LogCore",
    "LogExtended",
]


def qlike(v, f, relative=True):
    """Forecast-dependent loss minus a common reference, including at v=0."""
    v, f = np.broadcast_arrays(np.asarray(v, float), np.asarray(f, float))
    if (
        not np.isfinite(v).all()
        or not np.isfinite(f).all()
        or (v < 0).any()
        or (f <= 0).any()
    ):
        raise ValueError("Invalid variance")
    with np.errstate(over="raise", divide="raise", invalid="raise"):
        score = np.log(f) + v / f
        reference = np.maximum(v, 1e-12)
        return score - (np.log(reference) + v / reference) if relative else score


def losses(p):
    return pd.DataFrame(
        {m: qlike(p.actual**2, p[m] ** 2) for m in MODELS if m in p}, index=p.index
    )


def scores(p):
    actual = p.actual.to_numpy()
    rows = {}
    for name in p.drop(columns="actual"):
        pred = p[name].to_numpy()
        if (pred <= 0).any() or (actual < 0).any() or not len(pred):
            raise ValueError("Invalid volatility")
        loss = qlike(actual**2, pred**2)
        rows[name] = {
            "qlike": loss.mean(),
            "mae": np.abs(pred - actual).mean(),
            "rmse": np.sqrt(np.mean((pred - actual) ** 2)),
            "n": len(p),
            "extreme": int(sum(loss > 10)),
            "failures": 0,
        }
    return pd.DataFrame(rows).T


def standardise(raw):
    ref = raw.shift(21).rolling(126)
    scale = ref.std()
    # Suppress undefined contrasts instead of assigning a fictitious unit.
    return (raw.rolling(21).mean() - ref.mean()) / scale.where(
        scale
        > np.sqrt(np.finfo(float).eps)
        * ref.mean().abs().clip(lower=np.finfo(float).eps)
    )


def evidence(p, h):
    observed = (p.actual - p.Historical).shift(h)
    raw = pd.DataFrame({"input": p.Historical, "error": observed.abs()})
    z = standardise(raw)
    z["input"] = z.input.abs()
    return z
