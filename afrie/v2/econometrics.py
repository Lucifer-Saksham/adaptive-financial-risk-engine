import numpy as np
from arch import arch_model


def conditional(r, t, end, h, asymmetric=False):
    values = r.to_numpy() * 100
    fit = arch_model(
        values[: t + 1],
        mean="Zero",
        p=1,
        q=1,
        o=int(asymmetric),
        dist="t" if asymmetric else "normal",
        rescale=False,
    ).fit(disp="off", show_warning=False)
    if fit.convergence_flag:
        raise RuntimeError("GARCH convergence failure")
    w, a, b = fit.params[["omega", "alpha[1]", "beta[1]"]]
    gamma = fit.params.get("gamma[1]", 0)
    if (
        not np.isfinite(fit.params).all()
        or w <= 0
        or min(a, b, a + gamma) < -1e-10
        or a + b + gamma / 2 >= 1
        or (asymmetric and fit.params["nu"] <= 2)
    ):
        raise RuntimeError(f"Invalid GARCH parameters {w=} {a=} {b=} {gamma=}")
    variance = fit.conditional_volatility[-1] ** 2
    return recursion(
        values[t:end], variance, w, max(a, 0), max(b, 0), max(gamma, -a), h
    )


def recursion(values, variance, w, a, b, gamma, h):
    """Zero mean, percentage units. Symmetric unit-variance innovations split the second moment equally."""
    out = []
    for ret in values:
        variance = w + (a + gamma * (ret < 0)) * ret**2 + b * variance
        future = [variance]
        for _ in range(1, h):
            future.append(w + (a + b + gamma / 2) * future[-1])
        out.append(np.sqrt(252 * np.mean(future)) / 100)
    return np.array(out)
