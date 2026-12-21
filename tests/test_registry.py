import duckdb
import pytest

from afrie.experiments import register
from afrie.governance import Manifest, generated


def test_rights():
    m = generated("a" * 64, 500)
    m.require("ml")
    for use in ["redistribution", "model_export", "public_output", "other"]:
        with pytest.raises(PermissionError):
            m.require(use)
    with pytest.raises(ValueError):
        Manifest.model_validate({**m.model_dump(), "evidence": {}})


def test_registry(tmp_path):
    register("stable", 107, tmp_path)
    with duckdb.connect(
        str(next(tmp_path.glob("*/registry.duckdb"))), read_only=True
    ) as db:
        assert db.sql(
            "select count(*) from forecasts join model_registry using(model_version_id) where training_session_cutoff<=origin_session"
        ).fetchall()[0] == (3555,)
