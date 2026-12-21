import numpy as np
import pandas as pd

from afrie.features import eligible, features, targets

f = pd.DataFrame(
    {"session": range(350), "return": np.random.default_rng(7).normal(0, 0.01, 350)}
)
x, y = features(f), targets(f)


def test_time():
    g = f.copy()
    g.loc[101:, "return"] = 1.0
    assert features(g).loc[:100].equals(x.loc[:100])
    assert eligible(x, y, 100)[0].index.max() == 95
    assert y.index.max() == 344 and np.isclose(
        y[100], np.sqrt(252 * np.mean(f["return"][101:106] ** 2))
    )


def test_models():
    from afrie.models import predict

    p = predict(f, x, y, 200, 210)
    assert p.shape == (11, 6) and (p > 0).all().all()
    assert np.allclose(p.iloc[0], predict(f, x, y, 200, 200).iloc[0])


def test_walk():
    from afrie.evaluation import scores, walk

    p = walk(f)
    assert list(p.index) == list(range(200, 345))
    assert scores(p, 220, 230).n.min() == 11
    assert scores(p.assign(perfect=p.actual)).loc["perfect", "qlike"] == 0
    g = f.copy()
    g.loc[241:, "return"] *= 2
    assert np.allclose(
        walk(g).drop(columns="actual").loc[:240], p.drop(columns="actual").loc[:240]
    )


def test_health():
    from afrie.monitoring import monitor

    a = pd.Series(np.ones(100))
    b = a.copy()
    b[60:] = 2
    z = monitor(b, a, b)
    assert z.health[64] != "degraded" and z.health[65] == "degraded"
    assert z.input[79] > 1 and monitor(a, b, a).prediction[79] > 1
    assert z.matured[64] == 60


def test_policy():
    from afrie.adaptation import policies

    p, e = policies(f)
    assert list(e.query("policy=='scheduled'").session) == [250, 300]
    assert (e.candidate + 25 == e.session).all()
    g = f.copy()
    g.loc[301:, "return"] *= 4
    assert np.allclose(p.loc[:300].iloc[:, :3], policies(g)[0].loc[:300].iloc[:, :3])
