import numpy as np
import pandas as pd


def filtered(r):
    """Fixed transition prior and trailing scale. No backward pass."""
    scale = r.rolling(252, min_periods=63).std().shift(1).clip(lower=1e-7)
    probability = 0.1
    path = []
    for z in (r / scale).to_numpy():
        if np.isfinite(z):
            prior = 0.02 * (1 - probability) + 0.92 * probability
            logodds = (
                np.log(prior / (1 - prior))
                + np.log(0.8 / 1.8)
                + 0.5 * z * z * (1 / 0.8**2 - 1 / 1.8**2)
            )
            probability = 1 / (1 + np.exp(-np.clip(logodds, -35, 35)))
        path.append(probability)
    return pd.Series(path, index=r.index, name="stress")
