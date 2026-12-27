"""The key statements of the report."""
import csv
from pathlib import Path

import numpy as np
import pytest

from swiss_ai_jobs import statements as Z
from swiss_ai_jobs import uncertainty as U

RESULTS = Path(__file__).resolve().parents[1] / "results" / "statements.csv"


# The statements must use the same gap as the main calculation.
def test_same_gap_as_the_main_run():
    x = U.inputs(U.points(256))
    full = U.simulate(x)
    for years in (4, 9):
        assert np.allclose(Z.results(x, years)[0], full[:, years - 1])


# A smaller calculation must come close to the published table.
@pytest.mark.parametrize("years", (4, 9))
def test_statements_match_the_published_table(years):
    row = next(r for r in csv.DictReader(open(RESULTS)) if r["case"] == "All inputs uncertain" and int(r["year"]) == 2026 + years)
    s, table = Z.statements(U.inputs(U.points(2048)), years)
    assert len(table) == 17
    for k in ("mass", "n1", "n2", "n3", "n4", "n5"):
        assert abs(s[k] - float(row[k])) < 0.04


# Common sense: with faster AI, the economy must grow faster.
def test_faster_ai_raises_growth():
    u = U.points(256)
    slow, fast = (Z.statements(U.inputs(u, ai_speed=v))[0]["growth_median"] for v in (0.5, 2))
    assert fast > slow
