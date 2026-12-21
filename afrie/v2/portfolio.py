import numpy as np
from scipy.optimize import minimize
from sklearn.covariance import LedoitWolf


def exposures(panel):
    if panel.isna().any().any() or not np.isfinite(panel).all().all():
        raise ValueError("Incomplete quote panel")
    return np.expm1(-panel)


def covariance(r, method="shrink"):
    if method == "shrink":
        cov = LedoitWolf().fit(r).covariance_
    elif method == "ewma":
        cov = np.cov(r.T, aweights=0.97 ** np.arange(len(r))[::-1])
    elif method == "sample":
        cov = r.cov().values
    else:
        raise ValueError(method)
    v, q = np.linalg.eigh(cov)
    return (q * np.maximum(v, 1e-12)) @ q.T


def optimise(cov, parity=False):
    n = len(cov)

    def objective(w):
        if parity:
            return np.var(w * (cov @ w) / (w @ cov @ w))
        return 1e5 * w @ cov @ w

    result = minimize(
        objective,
        np.ones(n) / n,
        bounds=[(0, 1)] * n,
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1},
        method="SLSQP",
        tol=1e-11,
    )
    if not result.success:
        raise RuntimeError(result.message)
    return result.x


def budget(r, w):
    w = np.asarray(w)
    if not np.isclose(w.sum(), 1) or min(w) < 0:
        raise ValueError("Long-only weights must sum to one")
    cov = covariance(r) * 252
    vol = np.sqrt(w @ cov @ w)
    marginal = cov @ w / vol
    wealth = (1 + r.assign(portfolio=r @ w)).cumprod()
    dd = wealth / wealth.cummax().clip(lower=1) - 1
    return {
        "weights": w.tolist(),
        "vol": float(vol),
        "marginal": marginal.tolist(),
        "contribution": (w * marginal).tolist(),
        "concentration": float(w @ w),
        "drawdown": dd.min().to_dict(),
        "correlation": r.corr().values.tolist(),
        "covariance": cov.tolist(),
        "rolling": (r @ w).rolling(63).std().dropna().mul(np.sqrt(252)).tolist(),
    }
