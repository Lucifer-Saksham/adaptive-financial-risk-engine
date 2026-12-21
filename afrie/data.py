import hashlib
from pathlib import Path

import duckdb
import numpy as np

from .governance import generated


def validate(frame):
    if (
        list(frame) != ["session", "return"]
        or frame.empty
        or not np.array_equal(frame.session, np.arange(len(frame)))
        or not np.isfinite(frame["return"]).all()
    ):
        raise ValueError("Invalid ordered returns")


def snapshot(frame, source, root):
    if source != "synthetic":
        raise PermissionError(source)
    validate(frame)
    raw = frame.to_csv(index=False).encode()
    key = hashlib.sha256(raw).hexdigest()
    folder = Path(root) / key
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "raw.csv"
    if path.exists() and path.read_bytes() != raw:
        raise ValueError("Checksum mismatch")
    if not path.exists():
        path.write_bytes(raw)
    frame.to_parquet(folder / "returns.parquet", index=False)
    with duckdb.connect(str(folder / "analysis.duckdb")) as db:
        db.execute("create or replace table market_observations as select * from frame")
    manifest = generated(key, len(frame))
    manifest.require("research", "ml")
    meta = folder / "manifest.json"
    if not meta.exists():
        meta.write_text(manifest.model_dump_json(indent=2))
    return folder
