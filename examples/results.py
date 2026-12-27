"""All published results, about five minutes. Needs numpy and scipy. Run: python examples/results.py

Writes tables to results/. Every number in the report that is marked "16,384 scenarios" comes from here.
"""
# HOW TO READ THIS FILE
# CASES:    the scenarios with one or more fixed inputs (for example "AI slow")
# VARIANTS: tests of the method (for example "all ranges 50% wider")
# The part at the end runs everything and saves the tables. The functions before it do the work.
import csv
import json
import os
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from swiss_ai_jobs import uncertainty as U

OUT = Path(__file__).resolve().parents[1] / "results"
# Number of scenarios for the results and for the tests. 3 and 8 are the positions of 2030 and 2035 in the list of years.
N, SMALL, Y2030, Y2035 = 16384, 8192, 3, 8
KEYS = ("s1", "s2", "s3", "s4", "s5", "people_lack", "hands_lack")
VERY_FAST = dict(ai_speed=2, ai_ability=100)
WEAK = dict(growth=6.5, pass_through=50)
CASES = {
    "All inputs uncertain": {}, "AI slow": dict(ai_speed=0.5), "AI fast": dict(ai_speed=2), "AI very fast": VERY_FAST,
    "No robots": dict(robots=0), "Many robots": dict(robots=123), "Fewer immigrants": dict(immigration=30),
    "More immigrants": dict(immigration=90), "Weak demand": WEAK, "Same job choice": dict(avoid=0),
    "Fewer beginners": dict(avoid=15), "Half as many beginners": dict(avoid=50), "Half, and fast AI": dict(avoid=50, ai_speed=2),
    "Worst case": dict(**VERY_FAST, **WEAK, robots=171, health_cuts=1), "AI stays as in 2026": dict(ai_speed=1e-6, ai_ability=1),
    "Expected speed, same choice": dict(ai_speed=1, avoid=0), "Expected speed, fewer beginners": dict(ai_speed=1, avoid=15),
    "Expected speed, half as many beginners": dict(ai_speed=1, avoid=50), "Fast AI, same choice": dict(ai_speed=2, avoid=0),
    "Fast AI, fewer beginners": dict(ai_speed=2, avoid=15),
    "Fewer jobs in care and schools": dict(health_cuts=1), "AI can do all open tasks": dict(ai_ability=100)}


# The most important numbers of one calculation: low, middle and high result, and how often each statement is true.
def summary(gap, weights=None):
    o = U.outputs(gap)
    i = np.argsort(o["total"])                                     # quantiles, weighted where weights are given
    share = np.cumsum(np.ones(len(i)) if weights is None else weights[i])
    q = [round(float(np.interp(v, share / share[-1], o["total"][i])), 1) for v in (0.1, 0.5, 0.9)]
    r = dict(p10=q[0], median=q[1], p90=q[2], **{k: round(float(np.average(o[k], weights=weights)), 4) for k in KEYS})
    r.update({k: round(float(np.median(o[k])), 2) for k in ("people", "hands", "information")})
    r["all_kinds_lack"] = round(float(np.average(o["s3"] & o["s5"], weights=weights)), 4)
    return r


# One case: all 16,384 scenarios with the fixed inputs of this case.
def case(name):
    gap = U.simulate(U.inputs(U.points(N), **CASES[name]))
    pc = 100 * gap[:, Y2035] / U.JOBS
    return name, summary(gap[:, Y2030]), summary(gap[:, Y2035]), np.median(pc, 0), (pc <= -2.5).mean(0), (pc >= 2.5).mean(0)


# One test of the method. "kind" says what is changed: the links, the ranges, the speed of AI, or single inputs.
def variant(item):
    name, kind, value = item
    u = U.points(SMALL, link=value) if kind == "link" else U.points(SMALL)
    x = U.inputs(u, spread=value) if kind == "spread" else U.inputs(u)
    if kind == "speed":
        x["ai_speed"] = x["ai_speed"] * value
    if kind == "fixed":
        for k, v in value.items():
            x[k] = np.full(SMALL, float(v))
    if kind == "uniform":
        # Flat ranges: every value between the lowest and the highest is equally likely.
        for j, p in enumerate(U.PRIORS):
            lo, hi = U._transform(p, np.array([0.025, 0.975]))
            x[p["name"]] = lo + (hi - lo) * u[:, j]
    gap = U.simulate(x)[:, Y2035]
    return name, summary(gap)


# The same calculation with other random scenarios. The results must be nearly the same.
def seed(s):
    return summary(U.simulate(U.inputs(U.points(N, seed=s)))[:, Y2035])


def _answers(u):
    o = U.outputs(U.simulate(U.inputs(u))[:, Y2035])
    return np.array([o[k] for k in ("total", "people", "hands", "information")])


# ------------------------------------------------------------------ which input matters most?
# Take two independent sets of scenarios, a and b. For each input, take set a, but use the values of set b for this one
# input. If the results change a lot, this input is important.
def sobol(base=2048):
    """First-order and total indices (Saltelli et al. 2010, Jansen 1999), all inputs independent."""
    from scipy.stats import qmc
    # Two independent sets of random numbers.
    raw = np.clip(qmc.Sobol(2 * U.DIM, seed=11).random(base), 1e-9, 1 - 1e-9)
    a, b = raw[:, :U.DIM], raw[:, U.DIM:]
    names = U.NAMES + ["random error by profession"]
    columns = [[j] for j in range(U.K)] + [list(range(U.K, U.DIM))]
    # One mixed set for each input.
    mixed = []
    for c in columns:
        m = a.copy()
        m[:, c] = b[:, c]
        mixed.append(m)
    with Pool(os.cpu_count()) as pool:
        ya, yb, *ym = pool.map(_answers, [a, b, *mixed])
    # "first": effect of the input alone. "total": effect together with the other inputs. The error comes from
    # repeating the calculation 300 times with a random selection of the scenarios.
    rng = np.random.default_rng(1)
    rows = []
    for name, y in zip(names, ym):
        row = dict(input=name)
        for i, k in enumerate(("total", "people", "hands", "information")):
            f = lambda s: (np.mean(yb[i, s] * (y[i, s] - ya[i, s])) / np.var(np.r_[ya[i, s], yb[i, s]]),
                           0.5 * np.mean((ya[i, s] - y[i, s]) ** 2) / np.var(np.r_[ya[i, s], yb[i, s]]))
            boot = np.array([f(rng.integers(0, base, base)) for _ in range(300)])
            first, tot = f(slice(None))
            row.update({f"{k}_first": round(first, 4), f"{k}_total": round(tot, 4), f"{k}_total_error": round(boot[:, 1].std(), 4)})
        rows.append(row)
    return sorted(rows, key=lambda r: -r["total_total"])


# ------------------------------------------------------------------ test with the past
def past(n=4096):
    """Ranges tested with the past. Known: migration, commuters, population. Unknown: everything else."""
    x = U.inputs(U.points(n))
    out = ("ai_speed", "ai_ability", "robots", "health_cuts", "immigration", "commuters", "unexplained", "avoid")
    # Ranges for the inputs that were unknown in the past. AI, robots and the choice of young people are off.
    par = {k: v for k, v in x.items() if k in U.E.DEFAULT and k not in out}
    z = np.random.default_rng(5).normal(size=n)
    rows, likelihood = [], np.zeros(n)
    # Seven periods. Compare what the model calculates (y) with what really happened (seen).
    # 37 = usual error of the model after five years, in thousand people. z makes it random.
    for a, b in ((2015, 2025), (2015, 2020), (2016, 2021), (2017, 2022), (2018, 2023), (2019, 2024), (2020, 2025)):
        seen = U.OBSERVED[b] - U.OBSERVED[a]
        y = U.backtest(a, b, n, **par)
        full = y + 37 * np.sqrt((b - a) / 5) * z
        q = np.quantile(full, (0.1, 0.5, 0.9))
        rows.append({"from": a, "to": b, "observed": round(seen, 1), "model": round(float(U.backtest(a, b)[0]), 1),
                     # Is the real value inside the range that covers 80% of the scenarios?
                     "no_change": 0, "p10": round(q[0], 1), "median": round(q[1], 1), "p90": round(q[2], 1),
                     "inside_80": int(q[0] <= seen <= q[2]), "model_own_inputs": round(float(U.backtest(a, b, actual=False)[0]), 1)})
        # Scenarios that fit the past better get a higher weight. This is only a test, the report uses equal weights.
        if (a, b) in ((2015, 2020), (2020, 2025)):
            likelihood += -0.5 * ((seen - y) / 37) ** 2
    w = np.exp(likelihood - likelihood.max())
    return rows, w / w.sum(), x


# Saves a table as a CSV file.
def save(name, rows):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)


# ------------------------------------------------------------------ tests of the method
# Values: name, kind of change, new value.
VARIANTS = [
    ("Main calculation", "fixed", {}), ("Inputs not linked", "link", 0), ("Inputs strongly linked (0.8)", "link", 0.8),
    ("All ranges 50% wider", "spread", 1.5), ("All ranges 50% narrower", "spread", 0.5), ("Flat ranges, no most likely value", "uniform", 0),
    ("AI 50% faster (median)", "speed", 1.5), ("AI at half speed (median)", "speed", 0.5),
    ("No robots", "fixed", dict(robots=0)), ("Zero shortage at the start", "fixed", dict(start_vacancies=0, start_unemployed=0)),
    ("All vacancies are a shortage", "fixed", dict(start_vacancies=3.6, start_unemployed=0)),
    ("Pay does not react", "fixed", dict(pay=1e-9)), ("Pay reacts twice as much", "fixed", dict(pay=1.0)),
    ("No error by profession", "fixed", dict(shift_size=0)), ("Error by profession 50%", "fixed", dict(shift_size=0.5)),
    ("Error repeats the past", "fixed", dict(shift_trend=1)), ("Same share of people at work", "fixed", dict(participation=0)),
    ("Immigration as in 2011 to 2025", "fixed", dict(immigration=67)), ("Growth without limits", "fixed", dict(growth_stop=100))]

# ------------------------------------------------------------------ run everything
# "Pool" uses all processors of the computer at the same time.
if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    names = [p.name for p in U.M.PROFESSIONS]
    with Pool(os.cpu_count()) as pool:
        cases = pool.map(case, CASES, chunksize=1)
        variants = pool.map(variant, VARIANTS, chunksize=1)
        seeds = pool.map(seed, range(1, 9), chunksize=1)
    # Results for each case.
    save("cases_2030.csv", [dict(case=c[0], **c[1]) for c in cases])
    save("cases_2035.csv", [dict(case=c[0], **c[2]) for c in cases])
    save("cases_by_profession_2035.csv", [dict(case=c[0], **dict(zip(names, c[3].round(2)))) for c in cases])
    # Tests of the method, other random scenarios, and the importance of each input.
    save("robustness_2035.csv", [dict(variant=n, **r) for n, r in variants])
    save("seeds_2035.csv", [dict(seed=i + 1, **r) for i, r in enumerate(seeds)])
    save("sensitivity_2035.csv", sobol())
    # Test with the past.
    rows, w, x = past()
    save("backtest.csv", rows)
    gap = U.simulate(x)[:, Y2035]
    fit = summary(gap, w)
    json.dump(dict(weighted_by_fit=fit, unweighted=summary(gap), effective_scenarios=round(float(1 / (w ** 2).sum()))),
              open(OUT / "weighted_by_fit.json", "w"), indent=1)
    # Main calculation: all inputs vary. How strong is each force?
    gap, forces = U.simulate(U.inputs(U.points(N)), forces=True)
    save("forces_2035.csv", [dict(force=k, all_professions=round(float(v.sum(1).mean()), 2), p10=round(float(np.quantile(v.sum(1), .1)), 1),
                                  p90=round(float(np.quantile(v.sum(1), .9)), 1), **dict(zip(names, v.mean(0).round(2)))) for k, v in forces.items()])
    # Results for each profession: from the lowest to the highest scenario.
    table = []
    for y, t in ((2030, Y2030), (2035, Y2035)):
        pc = 100 * gap[:, t] / U.JOBS
        q = np.quantile(pc, (0.1, 0.25, 0.5, 0.75, 0.9), axis=0).round(2)
        low, high = pc.min(0).round(2), pc.max(0).round(2)
        table += [dict(year=y, profession=n, minimum=low[i], p10=q[0, i], p25=q[1, i], median=q[2, i], p75=q[3, i], p90=q[4, i], maximum=high[i],
                       missing=round(float((pc[:, i] <= -2.5).mean()), 4), too_many=round(float((pc[:, i] >= 2.5).mean()), 4))
                  for i, n in enumerate(names)]
    save("professions.csv", table)
    # Results for each year, the ranges of the inputs, the three kinds of work, and the distribution of the results.
    total = gap.sum(2)
    save("by_year.csv", [dict(year=2027 + t, short=round(float((total[:, t] < 0).mean()), 4),
                              **{f"p{int(q * 100)}": round(float(np.quantile(total[:, t], q)), 1) for q in (.05, .1, .25, .5, .75, .9, .95)})
                         for t in range(9)])
    x = U.inputs(U.points(N))
    save("inputs.csv", [dict(input=p["name"], p10=round(float(q[0]), 3), median=round(float(q[1]), 3), p90=round(float(q[2]), 3))
                        for p in U.PRIORS for q in [np.quantile(x[p["name"]], (0.1, 0.5, 0.9))]])
    kinds = [dict(year=y, kind=k, **{f"p{int(q * 100)}": round(float(np.quantile(o[k], q)), 2) for q in (.1, .5, .9)},
                  missing=round(float((o[k] <= -2.5).mean()), 4), too_many=round(float((o[k] >= 2.5).mean()), 4))
             for y, t in ((2030, Y2030), (2035, Y2035)) for o in [U.outputs(gap[:, t])] for k in ("people", "hands", "information")]
    save("kinds_of_work.csv", kinds)
    h, e = np.histogram(total[:, Y2035], np.arange(-600, 801, 20))
    save("histogram_2035.csv", [dict(low=int(a), high=int(a) + 20, scenarios=int(k)) for a, k in zip(e[:-1], h)])
    # A short summary for the screen.
    for name, r2030, r2035, *_ in cases:
        print(f"{name:32}{r2035['p10']:7.0f}{r2035['median']:7.0f}{r2035['p90']:7.0f}  short {100 * r2035['s1']:.0f}%")
