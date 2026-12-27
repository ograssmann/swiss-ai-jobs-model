"""The model for thousands of scenarios at once, every parameter uncertain.

The yearly calculation is the same as in `model.run`. In addition: a starting gap (today's vacancies and unemployed),
a change of the share of people who work, a gradual value for job cuts in health and teaching, and an unexplained
part taken from the backtest. All parameters are arrays with one value per scenario (needs numpy).
"""
from __future__ import annotations

# HOW TO READ THIS FILE: read model.py first. It has the same ten steps, one after the other, for one scenario.
# Here, every variable is a table: one line for each scenario, one column for each of the 17 professions.
# One command calculates all scenarios together. This is much faster than a loop over all scenarios.
import math

import numpy as np

from . import data as d
from . import model as m

# ------------------------------------------------------------------ preparation
# DEFAULT: the value of each input if nothing else is given.
N = m.N
DEFAULT = dict(ai_speed=1, ai_ability=50, protection=100, health_cuts=0, robots=0, reaction_time=100, concentration=18,
               absorb=50, exit_rate=100, find_rate=100, move=15, immigration=60, immigrant_spending=40, commuters=5,
               pass_through=100, growth=13, care=3.4, income_loss=30, growth_stop=3, hours=-0.3, pay=0.5, avoid=0,
               pay_reaction=0.5, choice_elasticity=1, participation=0, immigrants_working=100 * d.IMMIGRANTS_WORKING,
               demand_elasticity=d.DEMAND_ELASTICITY, spending_loop=d.SPENDING_LOOP, unexplained=0)
# First year in which young people react to AI, years until pay changes their choice, shortage (in %) used for the pay rule.
AVOID_FROM, CHOICE_DELAY, PAY_REFERENCE = 2030, 3, 3.5
FUTURE = dict(first=2027, retirements=m._Y["retirements"], beginners=m._Y["beginners"], ai=True)

# Takes one column of the table of professions and turns it into a list of 17 numbers.
_a = lambda f: np.array([f(p) for p in m.PROFESSIONS], float)
JOBS_I, LIMIT, START = _a(lambda p: p.jobs), _a(lambda p: p.ai_limit), _a(lambda p: p.ai_start)
RET, BEG, CUTF = _a(lambda p: p.share_retiring), _a(lambda p: p.share_beginners), _a(lambda p: p.job_cut_factor)
STAYS, EXPOSED = _a(lambda p: p.saved_time_stays) > 0, _a(lambda p: p.ai_exposed) > 0
# W: how a number for all of Switzerland is split between the professions (see model.py).
W = {k: np.array(v) for k, v in dict(jobs=m.W_JOBS, growth=m.W_GROWTH, care=m.W_CARE, robots=m.W_ROBOTS,
                                     promotion=m.W_PROMOTION, immigrants=m.W_IMMIGRANTS).items()}
MIX, AGE = np.array(m._EMPLOYER_MIX), np.array(m._AGE_MIX)
MAN = m.MANAGERS


# S-curve: share of working time saved by AI, for all scenarios and professions. Same as model.time_saved.
def _saved(year, speed, ability):
    limit = np.maximum(LIMIT * ability / 50, START * 1.05)
    s = START / limit
    z = np.log(s / (1 - s)) + d.AI_SLOPE * speed * (year - 2026.5)
    return limit / (1 + np.exp(-z))


# Saved time that already led to fewer jobs. Same as model._saved_and_used, with 32 points on the time axis.
def _used(year, speed, ability, lag, nodes=32):
    """Saved time that has led to fewer jobs: past savings weighted by the reaction time (`lag`, D x 1)."""
    x = (np.arange(nodes) + 0.5) * 8 / nodes
    k = np.exp(-x)
    return sum(kj * _saved(year - xj * lag, speed, ability) for xj, kj in zip(x, k)) / k.sum()


def run(n: int = 1, start=None, inputs: dict = FUTURE, shift=None, **changes) -> dict:
    """Run `n` scenarios. Returns gap (n x years x professions) and balance (n x years), thousand people.

    `start`: gap at the start, `shift`: jobs that move between professions over the whole period (n x professions).
    `forces`: contribution of each step to the gap in the last year (n x professions). The unexplained part grows with
    the square root of time, like the error of a random walk.
    """
    # Bring every input into the same shape: one line for each scenario. A single number is used for all scenarios.
    col = {}
    for k, v in {**DEFAULT, **changes}.items():
        v = np.asarray(v, float)
        col[k] = v if v.ndim == 2 else np.broadcast_to(v, (n,)).reshape(n, 1)
    # If young people react to AI: calculate first without this reaction. The difference is the shortage that it causes.
    reference = None
    if col["avoid"].any():
        reference = run(n, start, inputs, shift, **{**changes, "avoid": 0})["gap"]
    # From here on, p.ai_speed, p.immigration and so on are the inputs of all scenarios.
    p = type("P", (), col)
    T = len(inputs["retirements"])
    at = lambda v, t: v[:, t:t + 1] if v.shape[1] > 1 else v       # a parameter may differ by year
    # The state at the start. "gap" begins with the vacancies and the unemployed people of today.
    # "searching" and "left" have a third dimension: the six age groups.
    gap = np.zeros((n, N)) if start is None else np.array(np.broadcast_to(start, (n, N)), float)
    supply = np.broadcast_to(JOBS_I, (n, N)).copy() + gap
    searching, left = np.zeros((n, N, 6)), np.zeros((n, N, 6))
    slump, idle = np.zeros((n, 1)), np.zeros((n, 1))
    pay_index, pay_history = np.zeros((n, N)), []
    # G keeps the gap of every year. This is the result.
    G = np.zeros((n, T, N))
    age = d.AGE_GROUPS
    # F adds up each force separately. "add" notes a change in F and gives it back, so that it can be added to the gap.
    F = {}                                             # sum of each force over all years and professions

    def add(name, delta):
        F[name] = F.get(name, 0) + np.broadcast_to(delta, (n, N))
        return delta

    add("start", gap)
    # AI already saves some time today. "used" is this starting value for each of the five employer groups.
    if inputs["ai"]:
        lags = [h.reaction_years * p.reaction_time / 100 for h in d.EMPLOYERS]
        used = [_used(inputs["first"] - 0.5, p.ai_speed, p.ai_ability, g) for g in lags]
    # ------------------------------------------------ one round = one year
    for t in range(T):
        year = inputs["first"] + t
        before = gap.copy()
        # STEP 1: young people start to work, older people retire.
        ret, new = inputs["retirements"][t], np.broadcast_to(inputs["beginners"][t] * BEG, (n, N))
        # Young people react to AI: some avoid the five AI-exposed fields and choose other professions.
        # Large and well-paid professions attract more of them. The total number of young people does not change.
        if p.avoid.any() and year >= AVOID_FROM:
            attract = (1 + pay_history[max(0, t - CHOICE_DELAY)] / 100) ** p.choice_elasticity
            out = np.where(EXPOSED, new * p.avoid / 100, 0)
            stay = new - out
            w = np.where(EXPOSED, 0, stay * attract)
            # Nobody starts as a manager because of this reaction.
            w[:, MAN] = 0
            stay = stay + out.sum(1, keepdims=True) * w / w.sum(1, keepdims=True)
            z = stay * attract
            z[:, MAN] = 0
            z = (new.sum(1, keepdims=True) - stay[:, MAN:MAN + 1]) * z / z.sum(1, keepdims=True)
            z[:, MAN] = stay[:, MAN]
            new = np.where(p.avoid > 0, z, new)
        # More beginners: gap up. More retirements: gap down.
        gap = gap + add("young", new) + add("retired", -ret * RET)
        # STEP 2: immigrants, working hours, commuters, and a higher or lower share of people who work.
        imm = at(p.immigration, t) * p.immigrants_working / 100
        gap = (gap + add("immigrants", imm * W["immigrants"]) + add("hours", at(p.hours, t) / 100 * m.JOBS * W["jobs"])
               + add("commuters", at(p.commuters, t) * W["jobs"]) + add("participation", at(p.participation, t) * W["jobs"]))
        # Until here, only the number of people changed. "supply" keeps it.
        supply = supply + gap - before
        # Immigrants also buy goods and services. This creates jobs, so the gap goes down.
        gap = gap + add("immigrant_spending", -imm * p.immigrant_spending / 100 * W["jobs"])
        # STEP 3: AI saves work.
        cut_all = np.zeros((n, 1))
        if inputs["ai"]:
            # Protection, and the special case of health and teaching: only a small part of the saved time leads to fewer jobs.
            factor = (1 - p.protection / 100 * (1 - CUTF)) * np.where(STAYS, p.health_cuts, 1)
            retire = ret * RET / JOBS_I
            dismissed = np.zeros((n, N))
            for e, h in enumerate(d.EMPLOYERS):
                # u: used time now. used[e]: used time one year ago. c: the jobs cut in this year.
                u = _used(year + 0.5, p.ai_speed, p.ai_ability, lags[e])
                c = JOBS_I * MIX[:, e] * factor * (u - used[e])
                used[e] = u
                # If enough people leave anyway, nobody must be dismissed.
                # Small firms: the chance that nobody leaves in the right moment. Large firms: the cuts hit only some of them.
                leave = retire + h.quits * p.absorb / 100
                if h.size:
                    part = (1 - h.owners) * np.exp(-leave * h.size)
                else:
                    rate = c / np.where(MIX[:, e] > 0, JOBS_I * MIX[:, e], 1)
                    part = np.where(rate > 0, np.maximum(0, 1 - leave * p.concentration / 100
                                                         / np.where(rate > 0, rate, 1)), 0)
                gap = gap + add("ai", c)
                cut_all += c.sum(1, keepdims=True)
                dismissed += c * part
            # STEP 4: after a dismissal, some people search for a new job, and some stop working. Older people more often.
            change = np.zeros((n, N))
            for j, a in enumerate(age):
                # lost: dismissed people of this age group. stay: the share who stop working. k: share who still search after a year.
                # z: people who search at the end of the year. q: people who stopped working and are not 65 yet.
                lost = dismissed * AGE[:, j]
                stay = np.minimum(1, a.leaves * p.exit_rate / 100)
                h = 12 / a.months * p.find_rate / 100
                k = np.exp(-h)
                z = searching[:, :, j] * k + (1 - stay) * lost * (1 - k) / h
                q = left[:, :, j] * math.exp(-1 / a.years_to_65) + stay * lost
                change += z - searching[:, :, j] + q - left[:, :, j]
                searching[:, :, j], left[:, :, j] = z, q
            gap, supply = gap + add("search", -change), supply - change
        # STEP 5: robots save work, too. Lower prices bring new demand, and this creates new jobs.
        robots = p.robots / 9
        gap = gap + add("robots", robots * W["robots"]) + add("lower_prices", -(cut_all + robots) * p.pass_through / 100
                                                              * p.spending_loop * W["jobs"])
        # STEP 6: people without work spend less. Economic growth and care for older people create jobs.
        # "unexplained" and "shift" are random errors: the model does not know everything, and this makes the ranges honest.
        s = idle * m.JOBS * p.income_loss / 100 * p.spending_loop
        gap = (gap + add("slump", (s - slump) * W["jobs"])
               + add("growth", -at(p.growth, t) * np.maximum(0, 1 - idle * 100 / p.growth_stop) * W["growth"])
               + add("care", -p.care * W["care"]) + add("unexplained", p.unexplained * (math.sqrt(t + 1) - math.sqrt(t)) / math.sqrt(T) * W["jobs"])
               + (0 if shift is None else add("shift", shift / T)))
        slump = s
        # STEP 7: firms fill open manager jobs with their own people. The gap moves to the other professions.
        v = np.maximum(0, -gap[:, MAN:MAN + 1])
        fill = np.zeros((n, N))
        fill[:, MAN:MAN + 1] = v
        fill = fill - v * W["promotion"]
        gap, supply = gap + add("promotion", fill), supply + fill
        # STEP 8: where workers are missing, pay rises, and firms manage with fewer workers.
        v = np.minimum(np.maximum(0, -gap), p.demand_elasticity * p.pay / 100 * JOBS_I)
        gap = gap + add("pay", v)
        pay_index = pay_index + v / (p.demand_elasticity * JOBS_I) * 100
        # A shortage that is bigger because young people avoid a profession brings an additional pay rise.
        if reference is not None:
            extra = 100 * (gap - reference[:, t]) / JOBS_I
            rise = -p.pay_reaction * extra / PAY_REFERENCE
            rise = np.where(extra >= 0, -np.minimum(p.pay, -rise), rise)
            v = np.where((gap < 0) & (p.avoid > 0), np.minimum(-gap, p.demand_elasticity * rise / 100 * JOBS_I), 0)
            gap = gap + add("pay", v)
            pay_index = pay_index + v / (p.demand_elasticity * JOBS_I) * 100
        # Keep the pay of this year. Three years later, it changes the choice of young people (step 1).
        pay_history.append(pay_index)
        # STEP 9: some people change from professions with too many workers to professions with a shortage.
        # np.where(few > 0, few, 1) only prevents a division by zero.
        up, down = np.maximum(0, gap), np.maximum(0, -gap)
        many, few = up.sum(1, keepdims=True), down.sum(1, keepdims=True)
        moving = np.minimum(many * p.move / 100, few)
        moved = moving * (down / np.where(few > 0, few, 1) - up / np.where(many > 0, many, 1))
        gap, supply = gap + add("moves", moved), supply + moved
        # STEP 10: results of the year. "idle" is used in step 6 of the next year.
        # people with no work: too many in their field, or dismissed and searching
        idle = (np.maximum(0, gap).sum(1, keepdims=True) + searching.sum((1, 2))[:, None]) / supply.sum(1, keepdims=True)
        G[:, t] = gap
    return dict(gap=G, balance=G.sum(2), forces=F)
