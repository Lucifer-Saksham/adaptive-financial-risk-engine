from afrie.experiments import register
from afrie.simulation import simulate


def test_lab(tmp_path):
    a = simulate("stable", 7)
    b = simulate("shock", 7)
    assert (
        a.equals(simulate("stable", 7)) and a[:350].equals(b[:350]) and not a.equals(b)
    )
    r = register("shock", 7, tmp_path)
    assert r["status"] == "complete" and r["metrics"]["ridge"]["n"] == 395


def test_continuing_alarm_is_not_detection():
    import pandas as pd

    from afrie.experiments import detection

    z = pd.DataFrame({"health": ["watch"] * 100}, index=range(330, 430))
    assert detection(z, "shock")["miss"]
    z.loc[360, "health"] = "healthy"
    assert detection(z, "shock")["delay"] == 11
