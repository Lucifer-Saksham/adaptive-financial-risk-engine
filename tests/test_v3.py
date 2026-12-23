import numpy as np
import pandas as pd
import pytest

from afrie.simulation import simulate
from afrie.v2.analytics import analyse, reconcile
from afrie.v2.econometrics import recursion
from afrie.v2.forecast import scaled
from afrie.v2.management import better, policies
from afrie.v2.monitor import episode, monitor
from afrie.v2.portfolio import covariance
from afrie.v2.reliability import MODELS, qlike, standardise
from afrie.v2.signals import target
from afrie.v2.statistics import assess, bootstrap, compare, holm
from afrie.v2.tails import exceptions
from afrie.v2.uncertainty import calibration


def test_loss():
    assert qlike(2, 2) == 0
    assert qlike(2, 1) == pytest.approx(1 - np.log(2))
    assert qlike(1, 2) == pytest.approx(np.log(2) - 0.5)
    assert qlike(0, 2, False) == pytest.approx(np.log(2))
    assert np.isfinite(qlike(1, 1e-100))
    for f in [0, -1, np.nan, np.inf]:
        with pytest.raises(ValueError):
            qlike(1, f)
    for v in [0, 1, 10]:
        assert qlike(v, 2) - qlike(v, 3) == pytest.approx(
            qlike(v, 2, False) - qlike(v, 3, False)
        )


def test_recursion_and_scale():
    for g in [0, 0.1]:
        first = 0.2 + (0.1 + g) * 4 + 0.6
        assert recursion([-2], 1, 0.2, 0.1, 0.6, g, 2)[0] == pytest.approx(
            np.sqrt(126 * (first + 0.2 + (0.7 + g / 2) * first)) / 100
        )
    x = pd.Series(np.ones(150))
    y = x * 2
    y[126:] = 8
    assert scaled(x, y, 5)[130] == 2
    assert scaled(x, y, 5)[131] > 2


def test_inference():
    a = pd.Series(np.arange(140.0))
    assert compare(a, a)["p"] == 1
    assert compare(a + 2, a)["ci"] == [2, 2]
    assert bootstrap(a) == bootstrap(a)
    for b in [a[::-1], a.shift(1), a.iloc[1:]]:
        with pytest.raises(ValueError):
            compare(a, b)
    rows = [{"p": p} for p in [0.04, 0.01, 0.03]]
    holm(rows)
    assert [r["adjusted"] for r in rows] == pytest.approx([0.06, 0.03, 0.06])


def test_detector():
    z = pd.DataFrame({"input": np.ones(600), "error": np.zeros(600)})
    assert standardise(z).isna().all().all()
    assert episode(z, 350, 1)["detected"] == 0
    assert episode(z, 350, 0.5)["alarms"] == 4
    z.iloc[349] = 0
    assert episode(z, 350, 0.5)["delay"] == 21
    assert (
        simulate("shock", 2000).iloc[:350].equals(simulate("stable", 2000).iloc[:350])
    )
    assert exceptions(np.ones(125))["coverage_p"] >= 0
    with pytest.raises(ValueError):
        exceptions([2] * 125)
    assert np.linalg.eigvalsh(covariance(pd.DataFrame(np.ones((30, 3))))).min() > 0


def test_regression():
    idx = pd.bdate_range("2000", periods=200)
    p = pd.DataFrame(
        {m: np.ones(200) * (1 + i / 100) for i, m in enumerate(MODELS)}, index=idx
    )
    p = p.assign(
        actual=2.0, low=0.2, high=1.8, stress=np.arange(200) % 2, crossed=False
    )
    p = p.join(calibration(p, 5))
    m = p[["actual"]].assign(Static=1.0, Scheduled=1.1, Performance=1.2)
    logs = [{"policy": "Scheduled", "decision": "promote", "seconds": 0.1}] * 2
    s = assess(p, 5, m, logs, 1, pd.DataFrame({"input": np.arange(200)}, index=idx))
    reconcile(p, m, s)
    assert s["zones"]["All"]["interval_score"] == pytest.approx(5.6)
    assert s["models"]["Ridge"]["qlike"] == pytest.approx(3 - np.log(4))
    assert s["failure"]["share"] == pytest.approx(0.005)
    with pytest.raises(ValueError):
        analyse(pd.concat([p, p]), m, logs)
    with pytest.raises(ValueError):
        calibration(p.assign(low=3.0), 5)


def test_policy_lineage():
    assert better(np.array([1.0]), np.array([1.0]), np.array([2.0]))
    idx = pd.bdate_range("2000", periods=1500)
    r = pd.DataFrame(
        np.random.default_rng(9).normal(0, 0.01, (1500, 3)),
        index=idx,
        columns=list("ABC"),
    )

    def run(panel):
        p = target(panel.A, 5).iloc[950:-5].to_frame("actual")
        return policies(panel, "A", 5, p, -100, True)

    m, e = run(r)
    assert all(
        v["fit_cut"] == idx.get_loc(v["date"]) - 45
        for v in e
        if v["policy"] == "Drift" and v["decision"] in ("promote", "reject")
    )
    assert {"promote", "rollback", "reject"} <= {v["decision"] for v in e}
    for name in ["Drift", "Performance", "Scheduled"]:
        dates = [
            idx.get_loc(v["date"])
            for v in e
            if v["policy"] == name and v["decision"] in ("promote", "reject")
        ]
        assert min(np.diff(dates)) >= 63
    changed = r.copy()
    changed.iloc[1301:] *= 2
    q, _f = run(changed)
    assert (
        m.drop(columns="actual")
        .loc[: idx[1300]]
        .equals(q.drop(columns="actual").loc[: idx[1300]])
    )
    assert monitor(r.A, 5).iloc[:1301].equals(monitor(changed.A, 5).iloc[:1301])
