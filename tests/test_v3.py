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


def test_saved_candidate_and_shadow():
    from afrie.models import ridge
    from afrie.v2.signals import CORE, signals

    idx = pd.bdate_range("2000", periods=1500)
    panel = pd.DataFrame(
        np.random.default_rng(9).normal(0, 0.01, (1500, 3)),
        index=idx,
        columns=list("ABC"),
    )
    y = target(panel.A, 5)
    x = signals(panel, "A")[CORE]
    predictions, events = policies(
        panel, "A", 5, y.iloc[950:-5].to_frame("actual"), -100, True
    )

    def independent_fit(cut, dates):
        train = x.iloc[cut - 760 : cut - 4]
        target_var = y.loc[train.index].pow(2)
        model = ridge().fit(train, np.log(target_var + 1e-12))
        return np.sqrt(
            np.exp(model.predict(x.loc[dates]))
            * (target_var / np.exp(model.predict(train))).mean()
        )

    versions = {0: 950}
    for e in events:
        if e["policy"] != "Drift":
            continue
        date = pd.Timestamp(e["date"])
        if e["decision"] == "promote":
            versions[e["version"]] = e["fit_cut"]
            dates = idx[idx.get_loc(date) : idx.get_loc(date) + 20]
            np.testing.assert_allclose(
                predictions.Drift.loc[dates], independent_fit(e["fit_cut"], dates)
            )
        if e["decision"] == "rollback":
            assert idx.get_loc(date) - 950 - e["previous"] >= 24
            np.testing.assert_allclose(
                predictions.Drift.loc[date],
                independent_fit(versions[e["version"]], [date])[0],
            )
    assert len(versions) > 1


def test_degenerate_inputs_and_timing(monkeypatch):
    from afrie.v2 import econometrics as econ
    from afrie.v2.monitor import gates

    class Invalid:
        convergence_flag = 1

        def fit(self, **kwargs):
            return self

    monkeypatch.setattr(econ, "arch_model", lambda *args, **kwargs: Invalid())
    with pytest.raises(RuntimeError, match="convergence"):
        econ.conditional(pd.Series([1, 2, 3]), 1, 2, 1)
    z = pd.DataFrame({"input": [1.0, 2.0, 3.0, 0.0, 5.0]})
    assert gates(z).iloc[2:, 0].tolist() == [1.0, 0.0, 0.0]
    p = pd.DataFrame({"actual": [1.0, np.nan], "Ridge": 1.0, "low": 0.5, "high": 1.5})
    assert np.isnan(calibration(p, 1).coverage.iloc[1])
    with pytest.raises(ValueError):
        qlike(-1, 2)
    with pytest.raises(ValueError):
        bootstrap(np.ones(30))


def test_backtest_known_answer():
    from scipy.stats import chi2, norm

    from afrie.v2.tails import tails

    hits = np.arange(200) % 10 == 0
    actual = exceptions(hits)
    assert actual["coverage_p"] == pytest.approx(
        chi2.sf(2 * (20 * np.log(2) + 180 * np.log(0.9 / 0.95)), 1)
    )
    assert actual["independence_p"] is not None
    x = pd.DataFrame(np.random.default_rng(56).normal(0, 0.01, (500, 3)))
    w = np.array([1.0, 0.0, 0.0])
    d = tails(x, w)
    sample = x[0].iloc[-252:]
    assert d["tail"]["Gaussian"][0] == pytest.approx(
        norm.ppf(0.95) * sample.std() - sample.mean()
    )
    assert d["tail"]["Historical"][1] == pytest.approx(
        -sample[sample <= sample.quantile(0.05)].mean()
    )
    assert set(d["tail"]) == {"Historical", "Gaussian", "Student t"}


def test_duplicate_panel_and_quote_validation():
    import io
    from zipfile import ZipFile

    from afrie.market import parse

    for row in [
        "2026-01-02,2,2,2",
        "2026-01-01,0,1,2",
        "2026-01-01,,2,2",
        "2026-01-03,1,2,3",
    ]:
        buffer = io.BytesIO()
        with ZipFile(buffer, "w") as archive:
            archive.writestr(
                "eurofxref-hist.csv", "Date,USD,JPY,GBP\n2026-01-02,1,2,3\n" + row
            )
        with pytest.raises(ValueError):
            parse(buffer.getvalue())


def test_calibration_replay():
    from unittest.mock import patch

    import afrie.v2.monitor as monitoring
    from afrie.v2.monitor import calibrate

    x = pd.DataFrame(
        np.random.default_rng(33).normal(0, 0.01, (2100, 1)), columns=["USD"]
    )
    with patch.object(monitoring, "simulate", wraps=simulate) as sim:
        threshold = calibrate(x, 5, 2000)
        assert {args.args[1] for args in sim.call_args_list} == set(range(3000, 3100))
    x.iloc[2000:] = 0.3
    assert threshold == calibrate(x, 5, 2000)
    assert threshold > 0
