import duckdb
import pandas as pd
import pytest

from afrie.data import snapshot


def test_snapshot(tmp_path):
    f = pd.DataFrame({"session": [0, 1], "return": [0.01, -0.01]})
    with pytest.raises(PermissionError):
        snapshot(f, "NSE", tmp_path)
    with pytest.raises(ValueError):
        snapshot(f.iloc[::-1], "synthetic", tmp_path)
    p = snapshot(f, "synthetic", tmp_path)
    assert pd.read_parquet(p / "returns.parquet").equals(f)
    with duckdb.connect(str(p / "analysis.duckdb")) as db:
        assert (
            db.sql("select * from market_observations order by session").df().equals(f)
        )
    assert snapshot(f, "synthetic", tmp_path) == p
