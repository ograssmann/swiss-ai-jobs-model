"""Ranges, sampling and the test with the past."""
import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("scipy")
from swiss_ai_jobs import uncertainty as U


# No input may leave its range.
def test_inputs_stay_in_their_range():
    x = U.inputs(U.points(1024))
    for p in U.PRIORS:
        v = x[p["name"]]
        assert np.isfinite(v).all()
        if p["distribution"] in ("pert", "uniform"):
            assert v.min() >= float(p["a"]) and v.max() <= float(p["c"] or p["b"])


# The random errors move jobs between professions, but they must not create or delete jobs.
def test_error_by_profession_does_not_change_the_total():
    _, shift = U.start_and_shift(U.inputs(U.points(256)))
    assert np.abs(shift.sum(1)).max() < 1e-2


# The main result must stay near 76%.
def test_most_scenarios_show_a_shortage():
    o = U.outputs(U.simulate(U.inputs(U.points(1024)))[:, -1])
    assert 0.72 < o["s1"].mean() < 0.81


# The result of the test with the past must not change by accident.
def test_backtest():
    assert abs(U.backtest(2015, 2025)[0] + 19.5) < 0.2
