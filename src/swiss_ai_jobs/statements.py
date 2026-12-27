"""The key statements of the report (page 5). Needs numpy and scipy.

mass  Mass unemployment: at least 5% of all workers are too many in their profession, or laid off through AI and still
      without work.
n1  Outside manual work, fewer jobs open than young people start to work (openings: retirements plus change of jobs).
n2  Without further AI and robots, Switzerland has more jobs than people.
n3  Health, care and teaching lack workers: at least 0.5% of the jobs, average of the four professions.
n4  With AI, GDP per person grows by at least 0.8% a year, as from 2010 to 2025. `n4_strict`: only cut jobs count.
n5  A profession has enough jobs: fewer than 2.5% too many workers. Average of the 17 professions.
"""
# HOW TO READ THIS FILE
# Each statement becomes a clear yes-or-no question. The model answers it in each scenario.
# "76%" means: the answer is yes in 76 of 100 scenarios.
from __future__ import annotations

import numpy as np
from scipy.stats import beta, qmc

from . import data as d
from . import ensemble as E
from . import model as M
from . import uncertainty as U

GROWTH_SINCE_2010 = 0.8                                            # % a year, real GDP per inhabitant (SECO)
PRODUCTIVITY = (0.6, 1.1, 1.6)                                     # % a year without further AI: low, likely, high
PAY = np.array([p.median_pay for p in M.PROFESSIONS], float)
POPULATION = M._Y["population"]                                    # without migration from 2026 on
# These forces change the number of people. All other forces change the number of jobs.
SUPPLY = ("start", "young", "retired", "immigrants", "hours", "commuters", "participation", "search", "promotion", "moves")
PEOPLE, HANDS = U.KIND == "people", U.KIND == "hands"


# ------------------------------------------------------------------ run the model for 4 or 9 years
def results(x, years=9):
    """Gap, people who can work and forces after `years` years (4: 2030, 9: 2035)."""
    start, shift = U.start_and_shift(x)
    par = {k: v for k, v in x.items() if k in E.DEFAULT}
    # A shorter period has a smaller error, so the errors are reduced.
    par["unexplained"] = par["unexplained"] * np.sqrt(years / 9)
    path = {**E.FUTURE, **{k: E.FUTURE[k][:years] for k in ("retirements", "beginners")}}
    # Calculate in blocks of 2,048 scenarios, then put the blocks together.
    out = []
    for a in range(0, len(start), 2048):
        s = slice(a, a + 2048)
        r = E.run(len(start[s]), start[s], path, shift=shift[s] * years / 9, **{k: v[s] for k, v in par.items()})
        out.append((r["gap"][:, -1], r["forces"]))
    force = {k: np.concatenate([f[k] for _, f in out]) for k in out[0][1]}
    gap = np.concatenate([g for g, _ in out])
    return gap, U.JOBS + sum(force[k] for k in SUPPLY if k in force), force


# ------------------------------------------------------------------ growth of GDP per person
def growth(x, gap, supply, force, years):
    """Growth of real GDP per inhabitant, % a year: all saved time is used, and only cut jobs count."""
    # Productivity growth without further AI is uncertain, too: each scenario gets its own value.
    low, likely, high = PRODUCTIVITY
    k = 4 * (likely - low) / (high - low)
    u = np.random.default_rng(3).permutation(qmc.Sobol(1, seed=7).random(len(gap))[:, 0])
    normal = (1 + (low + (high - low) * beta.ppf(u, 1 + k, 5 - k)) / 100) ** years
    # How much time AI saves at the start and at the end of the period.
    speed, ability = x["ai_speed"][:, None], x["ai_ability"][:, None]
    before, after = E._saved(2026.5, speed, ability), E._saved(2026.5 + years, speed, ability)
    # People who really have a job, counted with the pay of their profession, compared with the start.
    work = supply - np.maximum(0, gap)
    paid = (PAY * work).sum(1)
    labour = paid / (PAY * (U.JOBS + np.minimum(0, force["start"]))).sum(1)
    # Population at the end compared with the start, with immigration.
    people = (POPULATION[years] + years * x["immigration"]) / POPULATION[0]
    # gain: all saved time brings more output. cut: a stricter view, only the jobs that were cut count.
    gain = (PAY * work * (1 - before) / (1 - after)).sum(1) / paid
    cut = 1 + (PAY * np.maximum(0, force["ai"])).sum(1) / paid
    # Multiply all parts, divide by the population, and turn the result into growth in % a year.
    return [100 * ((labour * g ** d.LABOUR_SHARE * normal / people) ** (1 / years) - 1) for g in (gain, cut)]


# ------------------------------------------------------------------ answer the questions
def statements(x, years=9):
    gap, supply, force = results(x, years)
    # openings: jobs that become free = more jobs than today + people who retire. ratio: open jobs for each young person.
    openings = supply - gap - U.JOBS - force["retired"]
    young = force["young"]
    ratio = lambda k: openings[:, k].sum(1) / young[:, k].sum(1)
    percent = 100 * gap / U.JOBS
    people = 100 * gap[:, PEOPLE].sum(1) / U.JOBS[PEOPLE].sum()
    # The same scenarios again, but without further AI and without robots. What would happen without technical progress?
    none = results({**x, "ai_speed": np.full(len(gap), 1e-6), "robots": np.zeros(len(gap))}, years)[0].sum(1)
    per_person, strict = growth(x, gap, supply, force, years)
    enough = (percent < 2.5).mean(0)
    # People without work in %: too many in their profession, or still searching after a dismissal.
    no_work = 100 * (np.maximum(0, gap).sum(1) - force["search"].sum(1)) / U.JOBS.sum()
    # np.mean of yes and no gives the share of scenarios with "yes". np.median gives the middle scenario.
    s = dict(mass=np.mean(no_work >= 5), mass_median=np.median(no_work), n1=np.mean(ratio(~HANDS) < 1), n2=np.mean(none < 0), n3=np.mean(people < -0.5),
             n4=np.mean(per_person >= GROWTH_SINCE_2010), n5=enough.mean(),
             n1_information=np.mean(ratio(U.KIND == "information") < 1), n1_people=np.mean(ratio(PEOPLE) < 1),
             n1_hands=np.mean(ratio(HANDS) < 1), openings_per_young=np.median(ratio(~HANDS)),
             **{f"openings_{k}": np.median(ratio(U.KIND == k)) for k in ("people", "hands", "information")},
             n2_median=np.median(none), n3_clear=np.mean(people <= -2.5), n3_median=np.median(people),
             n4_strict=np.mean(strict >= GROWTH_SINCE_2010), growth_median=np.median(per_person),
             n5_lowest=enough.min(), n5_all=np.mean((percent < 2.5).all(1)), short=np.mean(gap.sum(1) < 0))
    # The same for each profession.
    table = [dict(profession=p.name, enough_jobs=round(float(e), 4), openings_below_young=round(float(b), 4),
                  openings_per_young=round(float(m), 2)) for p, e, b, m in
             zip(M.PROFESSIONS, enough, (openings < young).mean(0), np.median(openings / np.where(young > 0, young, 1), 0))]
    return {k: round(float(v), 4) for k, v in s.items()}, table
