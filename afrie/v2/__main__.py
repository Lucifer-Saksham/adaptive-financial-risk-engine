import argparse
import json
from pathlib import Path

import pandas as pd

from afrie.evaluation import walk

from . import HORIZONS
from .bundle import compile_results, crises, portfolios
from .forecast import forecast
from .monitor import calibrate
from .panel import ingest, panel
from .publish import APPROVED, verify
from .stress import study, summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["ingest", "fit", "stress", "report", "all"])
    parser.add_argument("--refresh", action="store_true")
    args = parser.parse_args()
    source = ingest(refresh=args.refresh)
    r = panel(source)
    if args.action == "ingest":
        return
    if source.name != APPROVED:
        raise ValueError("Supply the matching private ECB archive")
    root = Path("private/v3") / source.name
    root.mkdir(parents=True, exist_ok=True)
    if args.action in ["fit", "all"]:
        for asset in r:
            for h in HORIZONS:
                print("fit", asset, h, flush=True)
                forecast(r, asset, h, root)
    if args.action == "fit":
        return
    limits = {h: calibrate(r, h, len(r) - 1520) for h in HORIZONS}
    if args.action in ["stress", "all"]:
        print("stress", limits, flush=True)
        study(limits[5]).to_parquet(root / "stress.parquet")
        if args.action == "stress":
            return
    if args.action in ["report", "all"]:
        if not (root / "crisis.parquet").exists():
            p = walk(
                pd.DataFrame({"session": range(len(r)), "return": r.USD.values}),
                250,
                63,
            )
            p.index = r.index[p.index]
            p.to_parquet(root / "crisis.parquet")
        data = {
            "version": 3,
            "snapshot": root.name,
            "markets": compile_results(r, root, limits),
            "crises": crises(root),
            "portfolios": portfolios(r),
            "stress": summary(pd.read_parquet(root / "stress.parquet")),
        }
        verify(data)
        path = root / "research.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, allow_nan=False, separators=(",", ":")))
        print(path, path.stat().st_size)


if __name__ == "__main__":
    main()
