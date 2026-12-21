import numpy as np

from afrie.evaluation import walk
from afrie.research import ablation, bands, paired_interval
from afrie.simulation import simulate


def test_research():
    f = simulate("stable", 17)
    p = walk(f)
    assert np.allclose(ablation(f).full, p.ridge)
    assert np.all(paired_interval(p, "historical") == 0)
    assert bands(p, "ridge").first_valid_index() == 304
    assert np.isfinite(paired_interval(p, "ridge")).all()
