"""The key statements of the report (page 5), about five minutes. Needs numpy and scipy.

Run: python examples/statements.py. Writes results/statements.csv, statements_robustness_2035.csv and
statements_by_profession.csv. Definitions: src/swiss_ai_jobs/statements.py
"""
import os
import sys
from multiprocessing import Pool

import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from results import N, SMALL, VARIANTS, save

from swiss_ai_jobs import uncertainty as U
from swiss_ai_jobs.statements import statements

# Each case fixes one or more inputs. All others vary.
CASES = {"All inputs uncertain": {}, "AI slow": dict(ai_speed=0.5), "AI fast": dict(ai_speed=2),
         "AI very fast": dict(ai_speed=2, ai_ability=100), "No net immigration": dict(immigration=0)}


# One case, for 2030 (4 years) or 2035 (9 years).
def case(item):
    name, years = item
    return name, 2026 + years, *statements(U.inputs(U.points(N), **CASES[name]), years)


# One test of the method, as in results.py. If a statement stays true in all tests, it is robust.
def variant(item):
    name, kind, value = item
    u = U.points(SMALL, link=value) if kind == "link" else U.points(SMALL)
    x = U.inputs(u, spread=value) if kind == "spread" else U.inputs(u)
    if kind == "speed":
        x["ai_speed"] = x["ai_speed"] * value
    if kind == "fixed":
        x.update({k: np.full(SMALL, float(v)) for k, v in value.items()})
    if kind == "uniform":
        for j, p in enumerate(U.PRIORS):
            lo, hi = U._transform(p, np.array([0.025, 0.975]))
            x[p["name"]] = lo + (hi - lo) * u[:, j]
    return name, statements(x)[0]


# Run all cases and tests on all processors, then save three tables and print a summary.
if __name__ == "__main__":
    with Pool(os.cpu_count()) as pool:
        cases = pool.map(case, [(c, y) for c in CASES for y in (4, 9)], chunksize=1)
        variants = pool.map(variant, VARIANTS, chunksize=1)
    save("statements.csv", [dict(case=c, year=y, **s) for c, y, s, _ in cases])
    save("statements_robustness_2035.csv", [dict(variant=n, **s) for n, s in variants])
    save("statements_by_profession.csv", [dict(case=c, year=y, **r) for c, y, _, t in cases for r in t])
    for c, y, s, _ in cases:
        print(f"{c:24}{y}  " + "  ".join(f"{k} {100 * s[k]:.0f}%" for k in ("mass", "n1", "n2", "n3", "n4", "n5")))
