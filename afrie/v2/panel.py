import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from afrie.market import TERMS, URL, acquire, parse


def ingest(root: Path = Path("private"), refresh: bool = False):
    source = root / "ecb.zip"
    raw = acquire() if refresh or not source.exists() else source.read_bytes()
    rates = parse(raw)
    if len(rates) < 2 or (rates.index.day_of_week > 4).any():
        raise ValueError("Invalid observation calendar")
    key = hashlib.sha256(raw).hexdigest()
    base = root / "v2"
    folder = base / key
    folder.mkdir(parents=True, exist_ok=True)
    archive = folder / "rates.zip"
    if not archive.exists():
        with archive.open("xb") as fp:
            fp.write(raw)
    if archive.read_bytes() != raw:
        raise ValueError("Archive changed")
    marker = base / "current"
    if (
        marker.exists()
        and marker.read_text() == key
        and (folder / "manifest.json").exists()
    ):
        return folder
    previous = pd.DataFrame()
    if marker.exists():
        prev = marker.read_text()
        if len(prev) != 64 or not all(c in "0123456789abcdef" for c in prev):
            raise ValueError("Invalid pointer")
        previous = pd.read_parquet(base / prev / "rates.parquet")
    shared = previous.index.intersection(rates.index)
    meta = {
        "snapshot": key,
        "source": URL,
        "terms": TERMS,
        "mode": "retrospective",
        "release_at": None,
        "vintage_at": None,
        "ingested_at": datetime.now(UTC).isoformat(),
        "quotes": list(rates),
        "base": "EUR",
        "rows": len(rates),
        "new": len(rates) - len(shared),
        "revised": int((previous.loc[shared] != rates.loc[shared]).any(axis=1).sum())
        if len(shared)
        else 0,
        "missing_weekdays_including_holidays": len(
            pd.bdate_range(rates.index.min(), rates.index.max()).difference(rates.index)
        ),
        "convention": "foreign units per EUR, log differences",
        "export": "reviewed summaries only",
    }
    returns = np.log(rates).diff().iloc[1:]
    rates.to_parquet(folder / "rates.parquet")
    returns.to_parquet(folder / "returns.parquet")
    with duckdb.connect(str(folder / "panel.duckdb")) as db:
        db.register("obs", returns.reset_index())
        db.execute("create or replace table returns as select * from obs")
    (folder / "manifest.json").write_text(json.dumps(meta, indent=2))
    marker.write_text(key)
    return folder


def panel(folder):
    raw = (folder / "rates.zip").read_bytes()
    if hashlib.sha256(raw).hexdigest() != folder.name:
        raise ValueError("Bad digest")
    r = pd.read_parquet(folder / "returns.parquet")
    if not r.equals(np.log(parse(raw)).diff().iloc[1:]):
        raise ValueError("Returns mismatch")
    return r
