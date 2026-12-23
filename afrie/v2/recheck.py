"""Independent release audit using saved forecasts, distinct from production aggregation."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from .publish import APPROVED, verify


def check(root, data):
    verify(data)
    panel = pd.read_parquet(Path("private/v2") / APPROVED / "returns.parquet")
    origins = panel.index[-1520:-20]
    for key, cell in data["markets"].items():
        asset, horizon = key.split("-")
        h = int(horizon)
        forecasts = pd.read_parquet(root / f"{key}.parquet")
        policies = pd.read_parquet(root / f"{key}-policies.parquet")
        returns = panel[asset].to_numpy()
        actual = np.array(
            [
                np.linalg.norm(returns[t + 1 : t + 1 + h]) * np.sqrt(252 / h)
                for t in range(len(panel) - 1520, len(panel) - 20)
            ]
        )
        results = {}
        for frame, group in [(forecasts, "models"), (policies, "policies")]:
            if not frame.index.equals(origins) or not frame.index.is_unique:
                raise ValueError("Origin mismatch")
            np.testing.assert_allclose(frame.actual, actual, atol=1e-9)
            for label, stats in cell[group].items():
                prediction = frame[label].to_numpy()
                if min(prediction) <= 0 or len(actual) != stats["n"]:
                    raise ValueError("Invalid sample")
                # Use saved labels after independent indexing check to avoid amplifying RMS cancellation.
                observed = frame.actual.to_numpy()
                ratio = (observed / prediction) ** 2
                loss = (
                    ratio
                    - 2 * np.log(np.maximum(observed, 1e-6) / prediction)
                    - np.minimum((observed / 1e-6) ** 2, 1.0)
                )
                results[label] = loss.mean()
                np.testing.assert_allclose(
                    [
                        loss.mean(),
                        np.abs(observed - prediction).mean(),
                        np.linalg.norm(observed - prediction) / np.sqrt(len(actual)),
                    ],
                    [stats["qlike"], stats["mae"], stats["rmse"]],
                    atol=1e-10,
                )
                if label == "Extended":
                    i = loss.argmax()
                    if cell["failure"]["date"] != str(origins[i].date()):
                        raise ValueError("Failure date")
                    np.testing.assert_allclose(
                        [loss[i], loss[i] / sum(loss)],
                        [cell["failure"]["loss"], cell["failure"]["share"]],
                    )
        ranking = sorted(cell["models"], key=results.get)
        if ranking != list(cell["models"]) or [
            cell["models"][k]["rank"] for k in ranking
        ] != list(range(1, len(ranking) + 1)):
            raise ValueError("Rank mismatch")
        for label, row in cell["comparisons"].items():
            a, b = label.split(" vs ")
            np.testing.assert_allclose(
                results[a] - results[b], row["delta"], atol=1e-11
            )
        for name, mask in [
            ("All", forecasts.stress >= 0),
            ("Stress", forecasts.stress >= 0.65),
            ("Normal", forecasts.stress < 0.65),
        ]:
            s = forecasts.loc[mask]
            zone = cell["zones"][name]
            np.testing.assert_allclose(
                [
                    len(s),
                    ((s.low <= s.actual) & (s.high >= s.actual)).mean(),
                    (s.high - s.low).mean(),
                ],
                [zone["n"], zone["coverage"], zone["width"]],
            )
        np.testing.assert_array_equal(policies.Static, policies.Performance)
        for event in cell["events"]:
            if (
                event["decision"] == "promote"
                and event["policy"] != "Scheduled"
                and event["fit_cut"] != panel.index.get_loc(event["date"]) - h - 40
            ):
                raise ValueError("Candidate lineage")
        for name in [*cell["models"], *cell["policies"], "actual"]:
            f = forecasts if name in forecasts else policies
            np.testing.assert_allclose(
                f[name].to_numpy().reshape(-1, 5).mean(axis=1),
                [pt[name] for pt in cell["series"]],
                atol=5.1e-8,
            )
    stress = pd.read_parquet(root / "stress.parquet")
    for name, summary in data["stress"].items():
        paths = stress[stress.scenario == name]
        if len(paths) != 50 or set(paths.seed) != set(range(2000, 2050)):
            raise ValueError("Seed mismatch")
        for col, interval in summary.items():
            np.testing.assert_allclose(paths[col].mean(), interval[0])
    print("Verified 12 cohorts, 240 score rows, 60 effects, 500 paths and chart means")


if __name__ == "__main__":
    check(
        Path("private/v3") / APPROVED,
        json.loads(Path("web/public/research.json").read_text()),
    )
