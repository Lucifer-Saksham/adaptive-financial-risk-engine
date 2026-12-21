"""Offline-first ECB reference-rate replay. No user-controlled URLs."""

import hashlib
import io
from datetime import UTC, datetime
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
import requests

from .evaluation import scores, walk
from .governance import Manifest
from .lineage import load_fx, record_fx

URL = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip"
TERMS = (
    "https://www.ecb.europa.eu/services/using-our-site/disclaimer/html/index.en.html"
)
WINDOWS = {
    "Dot-com decline": ("2000-03-01", "2002-10-31"),
    "Global financial crisis": ("2008-01-01", "2008-12-31"),
    "COVID disruption": ("2020-02-01", "2020-04-30"),
    "Rate shock": ("2022-01-01", "2022-12-31"),
}


def parse(raw):
    if len(raw) > 5000000:
        raise ValueError("Archive too large")
    with ZipFile(io.BytesIO(raw)) as z:
        if len(z.infolist()) != 1:
            raise ValueError("Unexpected archive")
        item = z.infolist()[0]
        if item.filename != "eurofxref-hist.csv" or item.file_size > 12000000:
            raise ValueError("Unexpected member")
        df = pd.read_csv(z.open(item), usecols=["Date", "USD", "JPY", "GBP"]).set_index(
            "Date"
        )
    df.index = pd.to_datetime(df.index, format="%Y-%m-%d")
    if (
        df.index.hasnans
        or df.index.has_duplicates
        or not df.index.is_monotonic_decreasing
        or not np.isfinite(df.values).all()
        or (df <= 0).any().any()
    ):
        raise ValueError("Invalid reference rates")
    return df.sort_index()


def acquire():
    with requests.get(URL, timeout=(5, 20), stream=True, allow_redirects=False) as r:
        if r.status_code != 200:
            raise ValueError("ECB unavailable")
        buf = bytearray()
        for chunk in r.iter_content(65536):
            buf.extend(chunk)
            if len(buf) > 5000000:
                raise ValueError("Archive too large")
    parse(buf)
    return bytes(buf)


def build():
    path = Path("private/ecb.zip")
    path.parent.mkdir(exist_ok=True)
    if not path.exists():
        raw = acquire()
        with path.open("xb") as f:
            f.write(raw)
    raw = path.read_bytes()
    rates = parse(raw)
    key = hashlib.sha256(raw).hexdigest()
    manifest = Manifest(
        dataset_id="ECB-EUR",
        dataset_version=key,
        source_name="European Central Bank",
        source_url=URL,
        retrieved_at=datetime.fromtimestamp(path.stat().st_mtime, UTC),
        checksum_sha256=key,
        coverage_start=str(rates.index.min().date()),
        coverage_end=str(rates.index.max().date()),
        license_reference=TERMS,
        research_permission="allowed",
        ml_permission="allowed",
        limitations="Modified log returns. Retrospective reference rates only.",
        validation_status="passed",
        mode="retrospective",
        evidence={
            k: TERMS + " free use with attribution and disclosure of modification"
            for k in ["research_permission", "ml_permission"]
        },
    )
    manifest.require("research", "ml")
    folder = path.parent / key
    folder.mkdir(exist_ok=True)
    (folder / "manifest.json").write_text(manifest.model_dump_json(indent=2))
    rates.to_parquet(folder / "rates.parquet")
    r = np.log(rates.USD).diff().dropna()
    frame = pd.DataFrame({"session": range(len(r)), "return": r.values})
    p = walk(frame, 250, 63)
    p.index = r.index[p.index]
    record_fx(folder, p, r.index, manifest)
    (path.parent / "active.txt").write_text(key)
    print(key, len(rates))
    print(scores(p.loc["2020":]).to_string())
    for name, (a, b) in WINDOWS.items():
        print(name, len(p.loc[a:b]), scores(p.loc[a:b]).qlike.idxmin())


def replay():
    root = Path("private")
    key = (root / "active.txt").read_text()
    if hashlib.sha256((root / "ecb.zip").read_bytes()).hexdigest() != key:
        raise ValueError("ECB checksum mismatch")
    m = Manifest.model_validate_json((root / key / "manifest.json").read_text())
    m.require("research", "ml")
    if m.dataset_version != key or m.source_url != URL:
        raise ValueError("Wrong dataset")
    return load_fx(root / key)


if __name__ == "__main__":
    build()
