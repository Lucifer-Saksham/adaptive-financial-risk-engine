import json
from datetime import UTC, datetime

import duckdb
import pandas as pd

from .evaluation import scores
from .features import extended, features, targets
from .research import bands


def persist(path, key, record, frame, p, q, events, health):
    now = datetime.now(UTC)
    models = []
    rows = []
    for panel in [p, q]:
        for name in panel.columns.drop("actual"):
            versions = pd.Series(200, index=panel.index)
            if panel is p:
                versions.loc[:] = 200 + 50 * ((versions.index - 200) // 50)
            else:
                for event in events.itertuples():
                    if event.policy == name and event.promote:
                        versions.loc[event.session :] = event.session
            interval = bands(panel, name)
            for t in versions.unique():
                version = f"{path.name}-{name}-{t}"
                models.append(
                    {
                        "model_version_id": version,
                        "model_family": name,
                        "training_session_cutoff": int(t),
                        "dataset_snapshot_id": key,
                        "feature_set_version": "core-v1",
                        "code_commit": record["code"],
                        "dependency_lock_hash": record["lock"],
                        "export_permission": "denied",
                        "model_status": "simulation",
                        "random_seed": 7 if name == "boost" else None,
                    }
                )
            for i, v in panel[name].items():
                rows.append(
                    {
                        "forecast_id": f"{path.name}-{name}-{i}",
                        "experiment_id": path.name,
                        "model_version_id": f"{path.name}-{name}-{versions[i]}",
                        "instrument_id": "SIM",
                        "origin_session": i,
                        "information_cutoff": i,
                        "horizon_sessions": 5,
                        "target_end_session": i + 5,
                        "predicted_variance": v * v,
                        "predicted_volatility": v,
                        "lower_interval": interval.lower[i],
                        "upper_interval": interval.upper[i],
                        "interval_level": 0.9 if i >= 304 else None,
                        "feature_set_version": "core-v1",
                        "replay_mode": "synthetic",
                        "created_at": now,
                    }
                )
    manifest = json.loads(
        (path.parent / "snapshots-v3" / key / "manifest.json").read_text()
    )
    tables = {
        "dataset_registry": pd.DataFrame(
            [{**manifest, "evidence": json.dumps(manifest["evidence"])}]
        ),
        "market_observations": frame.assign(dataset_version=key),
        "extended_features": extended(frame)
        .rename_axis("origin_session")
        .reset_index(),
        "evaluation_metrics": pd.concat([scores(p), scores(q)])
        .rename_axis("model")
        .reset_index(),
        "experiments": pd.DataFrame(
            [
                {
                    "experiment_id": path.name,
                    "snapshot": key,
                    "configuration": json.dumps(record["config"]),
                    "config_hash": record["config_hash"],
                    "code_commit": record["code"],
                    "lock_hash": record["lock"],
                }
            ]
        ),
        "model_registry": pd.DataFrame(models),
        "forecasts": pd.DataFrame(rows),
        "feature_snapshots": features(frame)
        .rename_axis("origin_session")
        .reset_index(),
        "prediction_targets": targets(frame)
        .rename("realised_volatility")
        .rename_axis("origin_session")
        .reset_index(),
        "monitoring_events": health.rename_axis("session").reset_index(),
        "retraining_events": events,
    }
    with duckdb.connect(str(path / "registry.duckdb")) as db:
        db.execute(
            "create table factor_observations(market_id varchar,session_date date,factor_id varchar,factor_value double,unit varchar,available_at timestamptz,availability_basis varchar,dataset_id varchar,dataset_version varchar)"
        )
        db.execute(
            "create table macro_observations(series_id varchar,observation_period date,value double,unit varchar,frequency varchar,release_at timestamptz,vintage_at timestamptz,retrieved_at timestamptz,availability_basis varchar,dataset_id varchar,dataset_version varchar)"
        )
        for name, table in tables.items():
            db.register("records", table)
            db.execute(f"create table {name} as select * from records")
            db.unregister("records")
        db.execute("create unique index ids on forecasts(forecast_id)")
