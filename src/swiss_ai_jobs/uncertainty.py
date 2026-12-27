"""Ranges for all inputs, random scenarios, and the test with the years 2011 to 2025. Needs numpy and scipy."""
# HOW TO READ THIS FILE
# Nobody knows the exact value of an input, for example how fast AI will spread. So each input gets a range.
# 1. points():   random numbers between 0 and 1, one line for each scenario
# 2. inputs():   turns them into real values, for example "immigration 71,000 a year"
# 3. simulate(): runs the model for all scenarios
# 4. outputs():  counts, for example in how many scenarios workers are missing
from __future__ import annotations

import csv
import json
from importlib import resources

import numpy as np
from scipy.stats import beta, norm, qmc

from . import data as d
from . import ensemble as E
from . import model as M

# ------------------------------------------------------------------ preparation
# Read the ranges, the start values and the numbers of the past from the folder "data".
_read = lambda f: resources.files("swiss_ai_jobs").joinpath("data/" + f).read_text(encoding="utf-8")
PRIORS = list(csv.DictReader(_read("priors.csv").splitlines()))
START, PAST = json.loads(_read("start_and_shift.json")), json.loads(_read("backtest.json"))
NAMES = [p["name"] for p in PRIORS]
K = len(NAMES)
MAN, N, JOBS = M.MANAGERS, M.N, E.JOBS_I
# Random errors: some hit a whole main group of occupations, others hit only one profession.
GROUPS = [2, 3, 4, 5, 6, 7, 8, 9]                                  # main occupation groups without managers
SHARE = np.array([[d.ISCO[p.name].get(g, 0) for g in GROUPS] for p in M.PROFESSIONS])
OWN = [i for i in range(N) if i != MAN]
DIM = K + len(GROUPS) + len(OWN)                                   # inputs and random errors by profession
KIND = np.array([p.group for p in M.PROFESSIONS])
# TREND: in the past, jobs moved between professions in a way the model does not explain. ERROR: how big this usually is.
TREND = np.array(START["shift"])                                   # jobs 2015 to 2025, observed minus model, 9 years
ERROR = float(np.sqrt((TREND ** 2 / JOBS).sum() / JOBS.sum()))     # typical error by profession, share of the jobs
# These four inputs belong together: if AI spreads fast, robots probably spread fast, too.
LINKED = ("ai_speed", "ai_ability", "robots", "health_cuts")


# ------------------------------------------------------------------ from a random number to a value
# u is a number between 0 and 1. u = 0.5 gives the middle of the range, u = 0.1 a low value, u = 0.9 a high value.
# pert:            lowest, most likely and highest value
# normal:          average and spread, the well-known bell curve
# lognormal:       like a bell curve, but for factors: "half as fast" is as likely as "twice as fast"
# uniform:         all values between a and b are equally likely
# beta:            a share between 0 and 1
# triangular_down: low values are the most likely ones, high values are rare
def _transform(p, u):
    a, b, c = (float(p[k]) if p[k] else 0 for k in "abc")
    kind = p["distribution"]
    if kind == "pert":
        return a + (c - a) * beta.ppf(u, 1 + 4 * (b - a) / (c - a), 1 + 4 * (c - b) / (c - a))
    if kind == "normal":
        x = a + b * norm.ppf(u)
        # Inputs that cannot be negative are cut off at a small positive value or at zero.
        return x if a <= 0 else np.clip(x, 0.2 * a if b < 0.3 * a else 0, None)
    return {"lognormal": lambda: a * np.exp(b * norm.ppf(u)), "uniform": lambda: a + (b - a) * u,
            "beta": lambda: beta.ppf(u, a, b), "triangular_down": lambda: a + (b - a) * (1 - np.sqrt(1 - u))}[kind]()


# ------------------------------------------------------------------ links between the inputs
# 1 = always move together, 0 = no link. The linked inputs have 0.5, growth and immigration 0.4.
def correlation(link=0.5):
    c = np.eye(DIM)
    for a in LINKED:
        for b in LINKED:
            if a != b:
                c[NAMES.index(a), NAMES.index(b)] = link
    g, i = NAMES.index("growth"), NAMES.index("immigration")
    c[g, i] = c[i, g] = 0.8 * link
    return c


# ------------------------------------------------------------------ random scenarios
# Sobol points are spread more evenly than normal random numbers, so fewer scenarios are needed.
# The same "seed" always gives the same scenarios. Everybody can repeat the results.
def points(n, seed=1, link=0.5):
    """n points in the unit cube (scrambled Sobol sequence) with rank correlations between the linked inputs."""
    # "clip" avoids exactly 0 and 1. The second line builds in the links between the inputs.
    u = np.clip(qmc.Sobol(DIM, seed=seed).random(n), 1e-9, 1 - 1e-9)
    return norm.cdf(norm.ppf(u) @ np.linalg.cholesky(correlation(link)).T) if link else u


def inputs(u, spread=1.0, **fixed):
    """Values of all inputs. `spread`: factor for the distance from the median. `fixed`: inputs with one value."""
    x = {}
    # One column for each input. "spread" makes all ranges wider (1.5) or narrower (0.5), as a test.
    for j, p in enumerate(PRIORS):
        v = _transform(p, u[:, j])
        if spread != 1:
            mid = _transform(p, np.array(0.5))
            v = mid + spread * (v - mid)
            if float(p["a"]) >= 0:
                v = np.maximum(v, 0.05 * mid)
            if p["unit"] == "share":
                v = np.minimum(v, 1)
        x[p["name"]] = v
    # Fixed inputs get the same value in all scenarios. This answers questions like "what if AI is twice as fast?"
    for k, v in fixed.items():
        x[k] = np.full(len(u), float(v))
    # The random errors by profession.
    x["noise"] = norm.ppf(u[:, K:])
    return x


# ------------------------------------------------------------------ start values and errors by profession
def start_and_shift(x):
    # Start: vacancies are missing workers (minus), unemployed people are too many workers (plus).
    w = E.W["jobs"]
    start = (-x["start_vacancies"][:, None] * START["excess_vacancies"] * np.array(START["vacancy_weights"])
             + x["start_unemployed"][:, None] * START["excess_unemployed"] * w)
    z = np.zeros((len(start), N))                                  # half of the variance is common to a main group
    norm_ = np.sqrt((SHARE ** 2).sum(1))
    norm_[MAN] = 1
    # First line: error for a whole main group. Second line: error for one profession only. Managers have no error.
    z += x["noise"][:, :len(GROUPS)] @ (SHARE / norm_[:, None]).T * np.sqrt(0.5)
    z[:, OWN] += x["noise"][:, len(GROUPS):] * np.sqrt(0.5)
    z[:, MAN] = 0
    z = z * ERROR * JOBS
    free = np.where(np.arange(N) == MAN, 0, JOBS)
    z = z - z.sum(1, keepdims=True) * free / free.sum()            # jobs move between professions, the total stays
    # t = 1: the error continues as in the past. t = 0: it is random. The minus sign: more jobs mean more missing workers.
    t = x["shift_trend"][:, None]
    return start, -x["shift_size"][:, None] * (t * TREND + np.sqrt(1 - t ** 2) * z)


# ------------------------------------------------------------------ run the model
# The scenarios are calculated in blocks of 2,048, because all at once would need too much memory.
def simulate(x, block=2048, forces=False, **options):
    start, shift = start_and_shift(x)
    par = {k: v for k, v in x.items() if k in E.DEFAULT}
    out, total = [], {}
    for a in range(0, len(start), block):
        s = slice(a, a + block)
        r = E.run(len(start[s]), start[s], shift=shift[s], **{k: v[s] for k, v in par.items()}, **options)
        out.append(r["gap"])
        for k, v in r["forces"].items() if forces else ():
            total.setdefault(k, []).append(v)
    gap = np.concatenate(out)
    return (gap, {k: np.concatenate(v) for k, v in total.items()}) if forces else gap


# ------------------------------------------------------------------ count the results
def outputs(gap, enough=2.5, some=0.5):
    """`gap`: n x professions, thousand people. Returns the total, the three kinds of work and the five statements."""
    # pc: gap in % of the jobs of a profession. g: the same for work with people, hands and information.
    pc = 100 * gap / JOBS
    g = {k: 100 * gap[:, KIND == k].sum(1) / JOBS[KIND == k].sum() for k in ("people", "hands", "information")}
    total = gap.sum(1)
    # Each line gives "true" or "false" for every scenario. The average is the share of scenarios in which it is true.
    # s1: more jobs than people. s2: at most one profession has too many workers. s3: work with people and with hands
    # lack workers. s4: workers are scarcer in work with people than in work with information. s5: information lacks workers.
    return dict(total=total, percent=pc, **g, s1=total < 0, s2=(pc >= enough).sum(1) <= 1,
                s3=(g["people"] < -some) & (g["hands"] < -some), s4=g["people"] < g["information"], s5=g["information"] < -some,
                people_lack=g["people"] < -some, hands_lack=g["hands"] < -some)


# ---- test with the past -------------------------------------------------------------------------------------------
# Does the model work? It starts in the year 2015 and calculates 2025, which is known. Then both can be compared.
_z = lambda k: {int(y): v for y, v in PAST[k].items()}
_age, _emp, _rate, _mig, _une, _vac = map(_z, ("age_63_64", "workers", "employment_rate", "net_migration", "unemployed", "vacancies"))
OBSERVED = {y: _une[y] - _vac[y] for y in _une}                    # unemployed minus vacancies


# The real numbers of retirements and beginners of the past years. AI is off, because it played no role yet.
def past_inputs(a, b):
    at_work = {y: _emp[y] / _rate[y] * 100 for y in _emp}          # people of working age behind the survey
    share = E.FUTURE["retirements"][0] / (_age[2026] / 2)
    ret = [share * _age[y - 1] / 2 for y in range(a + 1, b + 1)]
    new = [r + _rate[a] / 100 * (at_work[y] - at_work[y - 1]) - d.IMMIGRANTS_WORKING * _mig[y]
           for r, y in zip(ret, range(a + 1, b + 1))]
    return dict(first=a + 1, retirements=ret, beginners=new, ai=False)


# actual=True: use the real immigration and the real commuters. actual=False: use only the usual inputs of the model.
def backtest(a, b, n=1, actual=True, **par):
    """Change of unemployed minus vacancies from year a to year b in the model, thousand. AI and robots are off."""
    if actual:
        par = {**par, "immigration": np.broadcast_to([_mig[y] for y in range(a + 1, b + 1)], (n, b - a)),
               "commuters": PAST["commuters_per_year"]}
    return E.run(n, None, past_inputs(a, b), **par)["balance"][:, -1]
