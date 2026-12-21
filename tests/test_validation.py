import numpy as np

from afrie.simulation import simulate
from afrie.validation import baseline, challenger


def test_rollback_and_spacing():
    f = simulate("shock", 701)
    x, y, p, _ = baseline(f)
    a, e = challenger(x, y, p, -1, 40)
    trials = e[e.action.isin(["promote", "reject"])]
    assert trials.decision.diff().dropna().min() >= 40
    assert "rollback" in e.action.values
    g = f.copy()
    g.loc[431:, "return"] *= 4
    b, _ = challenger(*baseline(g)[:3], -1, 40)
    assert np.allclose(a.loc[:430], b.loc[:430])
