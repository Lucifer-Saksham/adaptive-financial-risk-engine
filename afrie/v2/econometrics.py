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
    variance = fit.conditional_volatility[-1] ** 2
    out = []
    for ret in values[t:end]:
        variance = w + (a + gamma * (ret < 0)) * ret**2 + b * variance
        future = [variance]
        for _ in range(1, h):
            future.append(w + (a + b + gamma / 2) * future[-1])
        out.append(np.sqrt(252 * np.mean(future)) / 100)
    return np.array(out)
