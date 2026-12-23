"""Per quote/horizon. No row-level source observations leave the local store."""

import duckdb
import numpy as np
import pandas as pd

from .reliability import MODELS

PERFORMANCE = """
WITH individual AS (
SELECT model, day, ln(pred*pred) + (actual/pred)^2
 - ln(greatest(actual*actual,1e-12))-actual*actual/greatest(actual*actual,1e-12) AS loss,
 abs(pred-actual) AS error FROM forecasts JOIN targets USING(day)
), means AS (
SELECT model,count(*) AS n, avg(loss) AS qlike, avg(error) AS mae,
 sqrt(avg(error*error)) AS rmse FROM individual GROUP BY model)
SELECT *,rank() over(order by qlike) AS place FROM means ORDER BY place
"""
FAILURE = """
WITH individual AS (
SELECT day,model,pred,actual,ln(pred*pred)+(actual/pred)^2
 -ln(greatest(actual*actual,1e-12))-actual*actual/greatest(actual*actual,1e-12) AS loss
FROM forecasts JOIN targets USING(day) WHERE model=?)
SELECT *,loss/nullif(sum(loss) OVER(),0) AS share,
 count(*) FILTER(WHERE loss>10) OVER() AS extremes
FROM individual ORDER BY loss DESC, day LIMIT 1
"""
BANDS = """
SELECT CASE WHEN stress>=.65 THEN 'Stress' ELSE 'Normal' END AS regime,
count(*) AS n,avg(CAST(actual BETWEEN low AND high AS INTEGER)) AS coverage,
avg(high-low) AS width FROM targets GROUP BY regime
"""
POLICY = """
WITH costs AS (SELECT policy, count(*) FILTER(WHERE decision='promote') AS promotions,
count(*) FILTER(WHERE decision='reject') AS rejected,
count(*) FILTER(WHERE decision='rollback') AS rollbacks,sum(seconds) AS seconds
FROM events GROUP BY policy),
outcomes AS (SELECT policy,count(*) AS n,avg(ln(pred*pred)+(actual/pred)^2
 -ln(greatest(actual*actual,1e-12))-actual*actual/greatest(actual*actual,1e-12)) AS qlike
FROM managed JOIN targets USING(day) GROUP BY policy)
SELECT * FROM outcomes LEFT JOIN costs USING(policy)
"""


def analyse(p, m, logs):
    if (
        p.index.has_duplicates
        or not p.index.equals(m.index)
        or not p.actual.equals(m.actual)
    ):
        raise ValueError("Duplicate or mismatched grain")

    def long(frame, key):
        return (
            frame.rename_axis("day")
            .reset_index()
            .melt("day", var_name=key, value_name="pred")
        )

    with duckdb.connect() as db:
        db.register("forecasts", long(p[MODELS], "model"))
        db.register(
            "targets",
            p[["actual", "stress", "low", "high"]].rename_axis("day").reset_index(),
        )
        db.register("managed", long(m.drop(columns="actual"), "policy"))
        db.register(
            "events", pd.DataFrame(logs, columns=["policy", "decision", "seconds"])
        )
        return (
            db.sql(PERFORMANCE).df(),
            db.execute(FAILURE, ["Extended"]).df().iloc[0],
            db.sql(BANDS).df(),
            db.sql(POLICY).df(),
        )


def reconcile(p, m, stats):
    ranks, failure, bands, policies = analyse(p, m, stats["events"])

    def match(x, y):
        if not np.isclose(x, y, rtol=1e-9, atol=1e-11):
            raise ValueError(f"SQL mismatch {x} vs {y}")

    for row in ranks.itertuples():
        model = stats["models"][row.model]
        for col in ["n", "qlike", "mae", "rmse"]:
            match(getattr(row, col), model[col])
        model["rank"] = int(row.place)
    for row in bands.itertuples():
        for col in ["coverage", "width", "n"]:
            match(getattr(row, col), stats["zones"][row.regime][col])
    for row in policies.fillna(0).itertuples():
        policy = stats["policies"][row.policy]
        for col, key in zip(
            ["qlike", "n", "seconds", "rejected", "rollbacks", "promotions"],
            ["qlike", "n", "seconds", "reject", "rollback", "updates"],
        ):
            match(getattr(row, col), policy[key])
    match(failure.extremes, stats["models"]["Extended"]["extreme"])
    stats["failure"] = {
        "date": str(failure.day.date()),
        "forecast": float(failure.pred),
        "actual": float(failure.actual),
        "loss": float(failure.loss),
        "share": float(failure.share),
        "corrected": float(p.LogExtended.loc[failure.day]),
    }
