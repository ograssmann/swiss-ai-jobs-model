"""The fast code gives the same results as the detailed code."""
import pytest

np = pytest.importorskip("numpy")
from swiss_ai_jobs import ensemble, model

# Twelve very different cases. model.py and ensemble.py are two separate programs. If both give the same result,
# a programming error is unlikely.
CASES = {
    "middle": {}, "AI slow": {"ai_speed": 0.5}, "AI fast": {"ai_speed": 2}, "AI very fast": {"ai_speed": 2, "ai_ability": 100},
    "many robots": {"robots": 123}, "fewer immigrants": {"immigration": 30}, "more immigrants": {"immigration": 90},
    "weak demand": {"pass_through": 50, "growth": 6.5}, "15% fewer": {"avoid": 15}, "half as many": {"avoid": 50},
    "half, and fast AI": {"ai_speed": 2, "avoid": 50},
    "worst case": {"ai_speed": 2, "ai_ability": 100, "robots": 171, "pass_through": 50, "growth": 6.5, "health_cuts": True}}


@pytest.mark.parametrize("name", CASES)
def test_fast_code_equals_detailed_code(name):
    c = {k: float(v) for k, v in CASES[name].items()}
    a, b = model.run(**CASES[name])[-1], ensemble.run(1, **c)
    assert abs(a.balance - b["balance"][0, -1]) < 2.5          # thousand people, numerical integration differs
    assert np.abs(np.array(a.gap) - b["gap"][0, -1]).max() < 0.5


# Three scenarios together must give the same as three single calculations.
def test_many_scenarios_equal_single_runs():
    s = np.array([0.5, 1, 2])
    many = ensemble.run(3, ai_speed=s, avoid=np.array([0, 15, 50]))["balance"][:, -1]
    single = [ensemble.run(1, ai_speed=x, avoid=y)["balance"][0, -1] for x, y in zip(s, (0, 15, 50))]
    assert np.allclose(many, single)


# The forces must explain the whole gap. Nothing may be missing.
def test_forces_add_up():
    r = ensemble.run(2, ai_speed=np.array([1.0, 2.0]), robots=80.0, unexplained=np.array([10.0, -20.0]), avoid=20.0)
    f = r["forces"]
    assert np.allclose(sum(f.values()), r["gap"][:, -1])
