import io
import zipfile

import numpy as np
import pandas as pd
import pytest

from afrie.v2 import HORIZONS
from afrie.v2.forecast import forecast
from afrie.v2.management import policies
from afrie.v2.panel import ingest, panel
from afrie.v2.portfolio import budget, covariance, exposures, optimise
from afrie.v2.signals import signals, target
from afrie.v2.states import filtered
from afrie.v2.stress import stress
from afrie.v2.tails import exceptions, tails
from afrie.v2.uncertainty import calibration


def example():
    return pd.DataFrame(
        np.random.default_rng(43).normal(0, 0.009, (1250, 3)),
        columns=["USD", "GBP", "JPY"],
        index=pd.bdate_range("2000", periods=1250),
    )


@pytest.mark.parametrize("h", HORIZONS)
def test_horizon(h):
    r = example().USD
    y = target(r, h)
    assert np.isclose(y.iloc[100], np.sqrt(252 * (r.iloc[101 : 101 + h] ** 2).mean()))
    assert y.tail(h).isna().all()
    p = pd.DataFrame({"Ridge": 0.1, "actual": y, "low": 0.0, "high": 1.0})
    assert calibration(p, h).lower.first_valid_index() == r.index[124 + h]


def test_causal():
    r = example()
    t = r.copy()
    t.iloc[510:] *= 10
    assert filtered(r.USD).iloc[:510].equals(filtered(t.USD).iloc[:510])
    assert signals(r, "JPY").iloc[:510].equals(signals(t, "JPY").iloc[:510])


def test_portfolio():
    r = exposures(example())
    assert np.allclose(1 + r, np.exp(-example()))
    for m in ["sample", "shrink", "ewma"]:
        cov = covariance(r, m)
        assert np.linalg.eigvalsh(cov).min() > 0
        w = optimise(cov, True)
        assert np.isclose(w.sum(), 1) and min(w) >= 0
        assert np.ptp(w * (cov @ w) / (w @ cov @ w)) < 0.001
    b = budget(r, w)
    assert np.isclose(sum(b["contribution"]), b["vol"])
    assert all(es >= v for v, es in tails(r, w)["tail"].values())
    assert exceptions(np.zeros(200))["independence_p"] is None
    assert stress("contagion", 8).equals(stress("contagion", 8))


def test_ingest(tmp_path):
    raw = io.BytesIO()
    with zipfile.ZipFile(raw, "w") as z:
        z.writestr(
            "eurofxref-hist.csv", "Date,USD,JPY,GBP\n2025-01-03,2,3,4\n2025-01-02,1,2,3"
        )
    (tmp_path / "ecb.zip").write_bytes(raw.getvalue())
    folder = ingest(tmp_path)
    assert ingest(tmp_path) == folder
    assert np.isclose(panel(folder).USD.iloc[0], np.log(2))
    (folder / "rates.zip").write_bytes(b"corrupt")
    with pytest.raises(ValueError):
        panel(folder)


def test_future_invariance(tmp_path):
    r = example()
    g = r.copy()
    g.iloc[1100:] *= 1.8

    def run(x):
        p = forecast(x, "USD", 10, tmp_path, 250)
        m, _ = policies(x, "USD", 10, p, 0.1)
        return pd.concat(
            [
                p[
                    [
                        "GARCH",
                        "GJR-t",
                        "Ridge",
                        "Transfer",
                        "LogExtended",
                        "Scaled",
                        "LogCore",
                        "stress",
                        "low",
                        "high",
                        "Regime",
                    ]
                ],
                m.drop(columns="actual"),
            ],
            axis=1,
        )

    assert np.allclose(run(r).iloc[:120], run(g).iloc[:120])


def test_release_contract():
    import json
    from pathlib import Path

    from afrie.v2.publish import verify

    data = json.loads(Path("web/public/research.json").read_text())
    verify(data)
    with pytest.raises(PermissionError):
        verify({**data, "snapshot": "unknown"})
    data["markets"]["GBP-5"]["series"][0]["raw"] = 1
    with pytest.raises(PermissionError):
        verify(data)


def test_cli_and_denials(monkeypatch, tmp_path):
    import sys

    from afrie.v2.__main__ import main

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["afrie.v2", "ingest"])
    with pytest.raises(ValueError):
        from afrie.v2 import panel as m

        monkeypatch.setattr(m, "acquire", lambda: b"X" * 5000001)
        main()


def test_failures(monkeypatch, tmp_path):
    import afrie.v2.forecast as engine

    def failed(*args):
        raise RuntimeError("GARCH convergence failure")

    monkeypatch.setattr(engine, "conditional", failed)
    with pytest.raises(RuntimeError):
        engine.forecast(example(), "JPY", 20, tmp_path, 125)
    assert (tmp_path / "JPY-20-failed.json").exists()
