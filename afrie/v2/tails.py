import numpy as np
from scipy.special import xlogy
from scipy.stats import chi2, norm

from .portfolio import covariance


def exceptions(hits, alpha=0.05):
    if not 0 < alpha < 1 or not np.isin(hits, [0, 1]).all():
        raise ValueError("Invalid exception series")
    hits = np.asarray(hits, dtype=int)

    def ll(n, k, p):
        return xlogy(k, p) + xlogy(n - k, 1 - p)

    n = len(hits)
    k = hits.sum()
    if n < 100:
        raise ValueError("Too few outcomes")
    lr = 2 * (ll(n, k, k / n) - ll(n, k, alpha))
    result = {
        "n": n,
        "breaches": int(k),
        "rate": float(k / n),
        "coverage_p": float(chi2.sf(lr, 1)),
        "independence_p": None,
    }
    groups = [hits[1:][hits[:-1] == i] for i in (0, 1)]
    if min(map(len, groups)) >= 10:
        independent = ll(n - 1, hits[1:].sum(), hits[1:].mean())
        paired = sum(ll(len(g), g.sum(), g.mean()) for g in groups)
        result["independence_p"] = float(chi2.sf(max(0, 2 * (paired - independent)), 1))
    return result


def tails(r, w):
    rng = np.random.default_rng(42)
    daily = r @ w
    sample = daily.iloc[-252:]
    vol = sample.std()
    mu = sample.mean()
    draws = rng.standard_t(6, (2000, 63)) * np.sqrt(4 / 6) * vol + mu
    q = norm.ppf(0.95)

    def pair(loss):
        v = np.quantile(loss, 0.95)
        return [float(v), float(loss[loss >= v].mean())]

    detail = {
        "Historical": pair(-sample),
        "Gaussian": [float(q * vol - mu), float(vol * norm.pdf(q) / 0.05 - mu)],
        "Student t": pair(-draws[:, 0]),
    }
    tests = {}
    for method in ["sample", "shrink", "ewma"]:
        predicted = []
        for i in range(252, len(r), 21):
            obs = r.iloc[i - 252 : i]
            cov = covariance(obs, method)
            predicted.extend([q * np.sqrt(w @ cov @ w) - (obs @ w).mean()] * 21)
        tests[method] = exceptions(
            -daily.iloc[252:].values > np.array(predicted[: len(r) - 252])
        )
    return {
        "tail": detail,
        "backtest": tests,
        "paths": np.quantile(
            np.cumprod(1 + draws, axis=1), [0.05, 0.25, 0.5, 0.75, 0.95], axis=0
        ).tolist(),
    }
