import numpy as np
import pandas as pd

from .features import eligible, features, targets
from .models import ridge
from .monitoring import monitor


def policies(frame, start=200):
    x, y = features(frame), targets(frame)
    p = pd.DataFrame(index=y.loc[start:].index)
    events = []
    for policy in ["static", "scheduled", "adaptive"]:
        version = start

        def fit(t):
            a, b = eligible(x, y, t)
            return ridge().fit(a.tail(120), b.tail(120))

        model = fit(start)

        def forecast(m, t):
            return np.maximum(1e-6, m.predict(x.loc[t : p.index[-1]]))

        p[policy] = forecast(model, start)
        if policy == "static":
            continue
        for t in range(start + 50, len(y), 10):
            if policy == "scheduled" and (t - start) % 50:
                continue
            health = monitor(x.rv5, p[policy].loc[:t], y).health[t]
            if policy == "adaptive" and (
                health not in ("watch", "degraded") or t - version < 30
            ):
                continue
            # Validation origins occur after the incumbent fit and mature before decision.
            val = x.loc[t - 24 : t - 5]
            candidate = fit(t - 25)

            def loss(m, val=val):
                return float(
                    np.mean(abs(np.maximum(m.predict(val), 1e-6) - y.loc[val.index]))
                )

            old, new = loss(model), loss(candidate)
            accept = policy == "scheduled" or new < old
            events.append(
                {
                    "policy": policy,
                    "session": t,
                    "incumbent": version,
                    "candidate": t - 25,
                    "health": health,
                    "old_mae": old,
                    "new_mae": new,
                    "promote": accept,
                    "reason": "calendar"
                    if policy == "scheduled"
                    else "lower MAE"
                    if accept
                    else "no improvement",
                }
            )
            if accept:
                model = fit(t)
                version = t
                p.loc[t:, policy] = forecast(model, t)
    return p.assign(actual=y.loc[p.index]), pd.DataFrame(events)
