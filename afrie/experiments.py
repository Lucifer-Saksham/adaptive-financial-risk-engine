import hashlib
import json
import subprocess
import time
import uuid
from pathlib import Path

import pandas as pd

from .adaptation import policies
from .data import snapshot
from .evaluation import scores, walk
from .features import features
from .monitoring import monitor
from .simulation import CHANGE, SCENARIOS, simulate


def run(scenario, seed):
    f = simulate(scenario, seed)
    p = walk(f)
    q, e = policies(f)
    z = monitor(features(f).rv5, q.static, q.actual)
    return f, p, q, e, z


def detection(z, scenario):
    alarms = z.health.isin(["watch", "degraded"])
    ready = z.health != "warming"
    control = ready if scenario == "stable" else ready & (z.index < CHANGE)
    hits = z.index[
        alarms
        & ~alarms.shift(fill_value=False)
        & (z.index >= CHANGE)
        & (z.index < CHANGE + 60)
    ]
    return {
        "false_alarm_fraction": float(alarms[control].mean()),
        "delay": None if scenario == "stable" or hits.empty else int(hits[0] - CHANGE),
        "miss": None if scenario == "stable" else hits.empty,
    }


def register(scenario, seed, root="runs"):
    start = time.perf_counter()
    path = Path(root) / uuid.uuid4().hex
    path.mkdir(parents=True)

    def digest(b):
        return hashlib.sha256(b).hexdigest()

    config = {
        "scenario": scenario,
        "seed": seed,
        "protocol": "synthetic-v2",
        "start": 200,
        "step": 50,
    }
    record = {
        "config": config,
        "config_hash": digest(json.dumps(config, sort_keys=True).encode()),
        "code": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip(),
        "lock": digest(Path("requirements.lock").read_bytes()),
        "scope": "local synthetic only",
        "status": "started",
    }

    def save():
        (path / "experiment.json").write_text(
            json.dumps(record, indent=2, allow_nan=False)
        )

    save()
    try:
        f, p, q, e, z = run(scenario, seed)
        key = snapshot(f, "synthetic", Path(root) / "snapshots-v3").name
        for name, table in zip(
            ["forecast", "policies", "events", "health"], [p, q, e, z]
        ):
            table.to_parquet(path / (name + ".parquet"))
        from .registry import persist

        persist(path, key, record, f, p, q, e, z)
        record.update(
            snapshot=key,
            metrics=scores(p).to_dict("index"),
            policies=scores(q).to_dict("index"),
            detection=detection(z, scenario),
            status="complete",
        )
    except Exception:
        record["status"] = "failed"
        raise
    finally:
        record["seconds"] = time.perf_counter() - start
        save()
    return record


if __name__ == "__main__":
    rows = []
    for s in SCENARIOS[:5]:
        for seed in [107, 117, 127]:
            r = register(s, seed)
            rows.append(
                dict(
                    scenario=s,
                    seed=seed,
                    **r["detection"],
                    **{k: v["mae"] for k, v in r["policies"].items()},
                )
            )
    print(pd.DataFrame(rows).to_string(index=False))
