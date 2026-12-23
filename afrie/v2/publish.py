"""Validate the reviewed, transformed demo. New raw snapshots require fresh review."""

import hashlib
import json
import math
from pathlib import Path

from . import HORIZONS
from .reliability import MODELS

APPROVED = "2886679315f94db40bae4b14f1f958010ecb2caa102caa09bf91cc05ea211238"


def verify(data: dict):
    if data.get("snapshot") != APPROVED or data.get("version") != 3:
        raise PermissionError("Unreviewed release")
    if set(data) != {
        "version",
        "snapshot",
        "markets",
        "crises",
        "portfolios",
        "stress",
    }:
        raise PermissionError("Unexpected section")
    if set(data["markets"]) != {
        f"{a}-{h}" for a in ["USD", "GBP", "JPY"] for h in HORIZONS
    }:
        raise ValueError("Incomplete cohorts")

    def visit(value):
        if isinstance(value, dict):
            for key, item in value.items():
                if key.lower() in {
                    "returns",
                    "rates",
                    "raw",
                    "password",
                    "token",
                    "secret",
                    "ohlcv",
                    "private",
                }:
                    raise PermissionError(key)
                visit(key)
                visit(item)
        elif isinstance(value, list):
            if len(value) > 500:
                raise ValueError("Too many entries")
            for item in value:
                visit(item)
        elif isinstance(value, str):
            if len(value) > 96 or any(
                token in value for token in ["/", "\\", "@", "<", ">"]
            ):
                raise PermissionError("Unsafe text")
        elif value is not None and not math.isfinite(value):
            raise ValueError("Nonfinite result")

    visit(data)
    for cohort in data["markets"].values():
        if set(cohort) != {
            "comparisons",
            "lead",
            "coverage_ci",
            "crossings",
            "unavailable",
            "models",
            "zones",
            "policies",
            "events",
            "alerts",
            "prevalence",
            "transitions",
            "persistence",
            "transfer",
            "seconds",
            "rows",
            "threshold",
            "failure",
            "series",
        }:
            raise PermissionError("Unreviewed cohort fields")
        if set(cohort["policies"]) != {
            "Static",
            "Scheduled",
            "Drift",
            "Performance",
            "Dynamic",
            "Equal",
            "Switcher",
        } or set(cohort["alerts"]) != {"input", "error"}:
            raise PermissionError("Unreviewed policy or signal")
        if len(cohort["series"]) != 300 or set(cohort["models"]) != set(MODELS):
            raise ValueError("Unexpected resolution")
        allowed = (
            set(cohort["models"])
            | set(cohort["policies"])
            | {
                "low",
                "high",
                "actual",
                "stress",
                "coverage",
                "width",
                "pinball",
                "rolling_coverage",
                "lower",
                "upper",
                "date",
            }
            | {"signal_" + k for k in cohort["alerts"]}
        )
        if any(set(row) != allowed for row in cohort["series"]):
            raise PermissionError("Unexpected prediction field")
    if len(json.dumps(data)) > 6000000:
        raise ValueError("Export too large")


if __name__ == "__main__":
    blob = Path("web/public/research.json").read_bytes()
    verify(json.loads(blob))
    if (
        hashlib.sha256(blob).hexdigest()
        != "ac5a1c2d3e764427ddb3f99bdbf9e23037dac693067db525d0d78cde241a5282"
    ):
        raise PermissionError("Unreviewed artifact bytes")
