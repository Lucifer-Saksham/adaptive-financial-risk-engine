from pathlib import Path

import pandas as pd

from .simulation import SCENARIOS
from .validation import study


def report():
    frame = pd.DataFrame(study(range(900, 930), SCENARIOS))
    root = Path("runs")
    root.mkdir(exist_ok=True)
    frame.to_json(root / "replications.json", orient="records")
    frame["detected"] = frame.miss.map({False: 1, True: 0})
    result = (
        frame.groupby("scenario")[
            [
                "threshold",
                "false_alarm_fraction",
                "detected",
                "delay",
                "static",
                "40",
                "60",
                "promote40",
                "rollback40",
            ]
        ]
        .mean()
        .round(5)
    )
    (root / "research.md").write_text(
        "# Independent simulations · 30 seeds per scenario\n\nDetection delay conditional on detection. Columns 40 and 60 report challenger MAE by cooldown.\n\n```\n"
        + result.to_string()
        + "\n```\n"
    )
    print(result.to_string())


if __name__ == "__main__":
    report()
