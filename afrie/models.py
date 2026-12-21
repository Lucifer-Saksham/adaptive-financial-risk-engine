import numpy as np
from arch import arch_model
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from .features import eligible


def ridge():
    return make_pipeline(StandardScaler(), Ridge(alpha=10))


def predict(frame, x, y, t, end):
    train, label = eligible(x, y, t)
    test = x.loc[t:end]
    if len(train) < 60 or test.empty:
        raise ValueError("Insufficient history")
    r = frame["return"].to_numpy() * 100
    fit = arch_model(r[: t + 1], mean="Zero", rescale=False).fit(
        disp="off", show_warning=False
    )
    if fit.convergence_flag:
        raise RuntimeError("GARCH failed to converge")
    w, a, b = fit.params
    v = fit.conditional_volatility[-1] ** 2
    ew = r[0] ** 2
    for z in r[:t]:
        ew = 0.94 * ew + 0.06 * z * z
    out = test[["rv22"]].rename(columns={"rv22": "historical"})
    g = []
    e = []
    for i in test.index:
        ew = 0.94 * ew + 0.06 * r[i] ** 2
        e.append(np.sqrt(252 * ew) / 100)
        v = w + a * r[i] ** 2 + b * v
        h = [v]
        for _ in range(4):
            h.append(w + (a + b) * h[-1])
        g.append(np.sqrt(252 * np.mean(h)) / 100)
    out["ewma"] = e
    out["garch"] = g
    with threadpool_limits(limits=1):
        for name, model in [
            ("ridge", ridge()),
            ("har", LinearRegression()),
            (
                "boost",
                HistGradientBoostingRegressor(
                    max_iter=40, random_state=7, early_stopping=False
                ),
            ),
        ]:
            cols = list(train)[:3] if name == "har" else list(train)
            out[name] = model.fit(train[cols], label).predict(test[cols])
    if not np.isfinite(out).all().all():
        raise ValueError("Nonfinite forecast")
    return out.clip(lower=1e-6)
