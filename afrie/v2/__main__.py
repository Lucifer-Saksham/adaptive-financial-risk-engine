import argparse
import json
from pathlib import Path

import pandas as pd

from afrie.evaluation import walk

from . import HORIZONS
from .bundle import compile_results, crises, portfolios
from .forecast import forecast
from .panel import ingest, panel
from .stress import study, summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["ingest", "fit", "stress", "report", "all"])
    parser.add_argument("--refresh", action="store_true")
    args = parser.parse_args()
    if args.action in ["stress", "all"]:
        Path("private").mkdir(exist_ok=True)
        study().to_parquet("private/stress.parquet")
        if args.action == "stress":
            return
    root = ingest(refresh=args.refresh)
    r = panel(root)
    print(root.name, len(r))
    if args.action in ["fit", "all"]:
        for asset in r:
            for h in HORIZONS:
                forecast(r, asset, h, root)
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
            "version": 2,
            "snapshot": root.name,
            "markets": compile_results(r, root),
            "crises": crises(root),
            "portfolios": portfolios(r),
            "stress": summary(pd.read_parquet("private/stress.parquet")),
        }
        path = Path("web/public/research.json")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, allow_nan=False, separators=(",", ":")))
        print(path, path.stat().st_size)


if __name__ == "__main__":
    main()
