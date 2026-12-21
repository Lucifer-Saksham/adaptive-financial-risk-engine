"""Record date-based model lineage and separate retrospective outcomes."""

import hashlib
import json
import subprocess
import uuid
from pathlib import Path

import pandas as pd

from .evaluation import scores
from .research import bands


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def record_fx(folder, p, dates, manifest):
    run = folder / uuid.uuid4().hex
    run.mkdir()
    rows = []
    models = []
    for model in p.columns.drop("actual"):
        bounds = bands(p, model)
        for offset in range(0, len(p), 63):
            part = p.iloc[offset : offset + 63]
            origin = part.index[0]
            key = f"{run.name}-{model}-{offset}"
            models.append(
                {
                    "model_version_id": key,
                    "family": model,
                    "fit_cutoff": origin,
                    "last_eligible_label_origin": dates[dates.get_loc(origin) - 5],
                    "snapshot": manifest.dataset_version,
                    "export_permission": "denied",
                }
            )
            rows.append(
                pd.DataFrame(
                    {
                        "model_version_id": key,
                        "origin": part.index,
                        "information_cutoff": part.index,
                        "horizon": 5,
                        "target_end": dates[dates.get_indexer(part.index) + 5],
                        "predicted_volatility": part[model],
                        "predicted_variance": part[model] ** 2,
                        "lower": bounds.lower.loc[part.index],
                        "upper": bounds.upper.loc[part.index],
                        "mode": "retrospective",
                    }
                )
            )
    pd.concat(rows).to_parquet(run / "forecasts.parquet", index=False)
    pd.DataFrame(models).to_parquet(run / "model_registry.parquet", index=False)
    p.actual.to_frame().to_parquet(run / "targets.parquet")
    p.to_parquet(run / "replay.parquet")
    metrics = scores(p)
    metrics.to_parquet(run / "evaluation_metrics.parquet")
    git = subprocess.run(
        ["git", "rev-parse", "HEAD"], text=True, capture_output=True, check=False
    )
    metadata = {
        "snapshot": manifest.dataset_version,
        "experiment_id": run.name,
        "git": git.stdout.strip() or "unversioned",
        "lock": checksum(Path("requirements.lock")),
        "seed": 7,
        "start": 250,
        "refit": 63,
        "horizon": 5,
        "hashes": {item.name: checksum(item) for item in run.glob("*.parquet")},
    }
    (run / "experiment.json").write_text(json.dumps(metadata, indent=2))
    (folder / "latest").write_text(run.name)
    return run


def load_fx(folder):
    name = (folder / "latest").read_text()
    if uuid.UUID(hex=name).hex != name:
        raise ValueError("Invalid experiment id")
    run = folder / name
    metadata = json.loads((run / "experiment.json").read_text())
    path = run / "replay.parquet"
    if (
        metadata["snapshot"] != folder.name
        or metadata["experiment_id"] != name
        or checksum(path) != metadata["hashes"]["replay.parquet"]
    ):
        raise ValueError("Snapshot mismatch")
    return pd.read_parquet(path)
