import numpy as np
import pandas as pd

SCENARIOS = ("stable", "shock", "mean", "gradual", "reversal", "clustering", "leverage")
CHANGE = 350


def simulate(scenario, seed):
    if scenario not in SCENARIOS:
        raise ValueError(scenario)
    rng = np.random.default_rng(seed)
    v = 1.0
    rows = []
    for i in range(600):
        t = i - CHANGE
        scale = 1.0
        if t >= 0:
            if scenario == "shock" or (scenario == "reversal" and t < 100):
                scale = 3.0
            if scenario == "gradual":
                scale += min(t / 150, 1) * 2
        z = rng.standard_t(7) * np.sqrt(5 / 7) * np.sqrt(v)
        rows.append(0.01 * scale * z + (0.008 if scenario == "mean" and t >= 0 else 0))
        v = 0.05 + 0.1 * z * z + 0.85 * v
        if t >= 0 and scenario == "clustering":
            v = 0.05 + 0.35 * z * z + 0.60 * v
        if t >= 0 and scenario == "leverage":
            v = 0.05 + (0.28 if z < 0 else 0.02) * z * z + 0.80 * v
    return pd.DataFrame({"session": range(len(rows)), "return": rows})
