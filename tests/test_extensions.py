import pandas as pd
import pytest

from afrie.analytics import portfolio
from afrie.features import extended
from afrie.governance import generated, vintage_panel
from afrie.monitoring import persistent_health
from afrie.simulation import simulate


def test_extended_and_portfolio():
    assert (
        extended(simulate("stable", 1))
        .loc[:349]
        .equals(extended(simulate("leverage", 1)).loc[:349])
    )
    _, _, s = portfolio(7, 0.6, -0.15)
    assert s["Expected shortfall"] >= s["Daily VaR · 95%"] > 0
    assert s["Stress return"] == pytest.approx(-0.111)
    with pytest.raises(ValueError):
        portfolio(7, 2, -0.1)


def test_persistence():
    z = pd.DataFrame(
        {"input": [0] * 5, "prediction": [0] * 5, "loss": [None, 0, 4, 5, 6]}
    )
    assert persistent_health(z, 3).tolist() == [
        "Insufficient evidence",
        "Healthy",
        "Degrading",
        "Degrading",
        "Adaptation candidate",
    ]


def test_vintages():
    m = generated("a" * 64, 5)
    dates = pd.date_range("2020-02-01", periods=4, tz="UTC")
    r = pd.DataFrame(
        {
            "dataset_id": m.dataset_id,
            "dataset_version": m.dataset_version,
            "series_id": "a",
            "value": [1, 2],
            "observation_period": "2020-01-01",
            "release_at": dates[1],
            "vintage_at": [dates[1], dates[3]],
            "retrieved_at": dates[3],
            "availability_basis": "verified",
        }
    )
    a = vintage_panel(r, dates, m)
    assert pd.isna(a.a.iloc[0]) and a.a.tolist()[1:] == [1, 1, 2]
    with pytest.raises(ValueError):
        vintage_panel(r.assign(availability_basis="estimated"), dates, m)
