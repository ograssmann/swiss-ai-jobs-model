"""Yearly model of jobs and workers in 17 Swiss professions, 2027 to 2035.

For each profession the model keeps one number, the gap, in thousand people:
negative = workers are missing, positive = too many workers.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from functools import lru_cache

from . import data as d

# The first calculated year is 2027. The year 2026 is the starting point.
FIRST_YEAR, LAST_YEAR = 2027, 2035
YEARS = range(FIRST_YEAR, LAST_YEAR + 1)


# ------------------------------------------------------------------ parameters
# All assumptions in one place. To test your own assumption, change one value: run(ai_speed=2)
@dataclass(frozen=True)
class Parameters:
    """The 28 parameters. The default values are the middle of the ranges."""
    # AI
    ai_speed: float = 1             # 1 = measured US speed, 0.5 = half, 2 = twice as fast
    ai_ability: float = 50          # % of the time in tasks open to AI that AI can save in the end
    protection: float = 100         # % of the effect of job protection that counts
    health_cuts: bool = False       # True: saved time in health and teaching leads to fewer jobs
    robots: float = 0               # thousand jobs done by robots in 2035 (123 = 18%, 171 = 25% of the potential)
    # employers
    reaction_time: float = 100      # % of the reaction times in data.EMPLOYERS
    concentration: float = 18       # % of firms in which the job cuts of a year are concentrated
    absorb: float = 50              # % of normal job changes that firms can use to avoid dismissals
    # people after a job loss
    exit_rate: float = 100          # % of the observed shares who stay without work
    find_rate: float = 100          # % of the observed speed of finding a new job
    move: float = 15                # % of surplus workers who change to a field with a shortage each year
    # immigration and commuters
    immigration: float = 60         # thousand net immigrants a year
    immigrant_spending: float = 40  # jobs created by the spending of 100 immigrants who work
    commuters: float = 5            # thousand additional cross-border commuters a year
    # demand
    pass_through: float = 100       # % of the savings from AI that reach customers
    growth: float = 13              # thousand new jobs a year from economic growth
    care: float = 3.4               # thousand new jobs a year in care for older people
    income_loss: float = 30         # % of income that people without work lose
    growth_stop: float = 3          # growth stops when this % of workers has no work
    productivity: float = 1.1       # % normal productivity growth a year (only for GDP)
    # working hours and pay
    hours: float = -0.3             # % change of working hours a year
    pay: float = 0.5                # % additional pay rise a year where workers are missing
    # choice of young people
    avoid: float = 0                # % fewer beginners in the five AI-exposed fields
    avoid_from: int = 2030          # first year of this reaction
    pay_reaction: float = 0.5       # % additional pay rise a year for each `pay_reference` % of extra shortage
    pay_reference: float = 3.5      # % shortage at which pay rises by `pay_reaction`
    choice_elasticity: float = 1    # 1% more pay brings this % more beginners
    choice_delay: int = 3           # years until pay changes the number of beginners


# ------------------------------------------------------------------ result
# What the model returns for each year.
@dataclass
class YearResult:
    year: int
    gap: list[float]                # thousand people per profession
    balance: float                  # all professions, thousand people
    saved: float                    # share of working time saved by AI
    gdp: float                      # change of real GDP since 2026
    forces: dict[str, float] = field(default_factory=dict)  # sum of each force since 2027, thousand people


# ------------------------------------------------------------------ preparation
# Everything here is calculated once, when the program starts.
# _Y holds population, retirements and beginners. N is 17. JOBS is the number of all jobs, in thousand.
PROFESSIONS = d.load_professions()
_Y = d.load_years()
N = len(PROFESSIONS)
JOBS = sum(p.jobs for p in PROFESSIONS)
# Names of the forces. The model adds up how strongly each force changes the gap.
FORCES = ("ageing", "ai", "exit", "search", "immigration", "demand", "slump", "growth", "care", "hours",
          "commuters", "pay")


# Many numbers are known only for all of Switzerland, for example 13,000 new jobs a year. "Weights" say how such a
# number is split between the 17 professions. All weights together are 1.
def _share(f) -> list[float]:
    v = [f(p) for p in PROFESSIONS]
    t = sum(v)
    return [x / t for x in v]


# W_JOBS: by size. W_GROWTH: by how much a profession gains from growth. W_CARE: health and care only.
# W_ROBOTS: manual work only. W_PROMOTION: professions from which people become managers.
W_JOBS = _share(lambda p: p.jobs)
W_GROWTH = _share(lambda p: p.growth_weight)
W_CARE = _share(lambda p: p.jobs if p.saved_time_stays and p.name != "Teachers" else 0)
W_ROBOTS = _share(lambda p: p.jobs if p.name in d.ROBOT_FIELDS else 0)
W_PROMOTION = _share(lambda p: 0 if p.name in d.NO_PROMOTION else p.jobs)
MANAGERS = next(i for i, p in enumerate(PROFESSIONS) if p.name == "Managers")


def _immigrant_weights() -> list[float]:
    """Immigrants take the same kinds of jobs as foreigners in Switzerland do today."""
    # Step 1: how many people work in each main group?
    total: dict[int, float] = {}
    for p in PROFESSIONS:
        for k, v in d.ISCO[p.name].items():
            total[k] = total.get(k, 0) + p.jobs * v
    # Step 2: each main group receives its share of the immigrants and passes it on to its professions.
    # Step 3: scale the result, so that all shares together are 1.
    w = [sum(d.IMMIGRANT_JOBS[k] * p.jobs * v / total[k] for k, v in d.ISCO[p.name].items()) for p in PROFESSIONS]
    return [x / sum(w) for x in w]


W_IMMIGRANTS = _immigrant_weights()

# How many jobs of each profession are in small firms, medium firms, large firms, public administration, and health
# and education? This matters because these employers react to AI at different speeds.
# share of each profession in the five employer groups
_EMPLOYER_MIX = []
for _p in PROFESSIONS:
    _private = 1 - _p.share_public_admin - _p.share_health_education
    _EMPLOYER_MIX.append([s * _private for s in d.PRIVATE_SPLIT] + [_p.share_public_admin, _p.share_health_education])

# If a profession has more retirements than its size suggests, it has more older people.
# age mix of each profession: the share over 55 follows its share of all retirements
_AGE_TOTAL = sum(a.people for a in d.AGE_GROUPS)
_AGE = [a.people / _AGE_TOTAL for a in d.AGE_GROUPS]
_AGE_MIX = []
for _p in PROFESSIONS:
    # _k above 1: older than average. _k below 1: younger than average.
    _k = _p.share_retiring / (_p.jobs / JOBS)
    _old, _young = (_AGE[4] + _AGE[5]) * _k, 1 - _AGE[4] - _AGE[5]
    _AGE_MIX.append([a * _k if j > 3 else a * (1 - _old) / _young for j, a in enumerate(_AGE)])


# --------------------------------------------------------------------------- AI
@lru_cache(maxsize=None)
# The use of AI follows an S-curve: slow start, fast middle, then it slows down near a limit.
def time_saved(i: int, year: float, speed: float, ability: float) -> float:
    """Share of working time saved by AI in profession i. `year` is a decimal year. S-curve up to a limit."""
    # The limit: how much time AI can save at most in this profession. It is always a little above today's value.
    p = PROFESSIONS[i]
    limit = max(p.ai_limit * ability / 50, p.ai_start * 1.05)
    # Where on the curve is the profession today? s is the position between 0 and 1.
    s = p.ai_start / limit
    # Move along the curve: more years or a higher speed bring the profession closer to the limit.
    z = math.log(s / (1 - s)) + d.AI_SLOPE * speed * (year - 2026.5)
    return limit / (1 + math.exp(-z))


@lru_cache(maxsize=None)
# AI saves time today, but a firm needs time to change its organisation. So the number of jobs follows later.
def _saved_and_used(i: int, year: float, speed: float, ability: float, reaction: float) -> float:
    """Saved time that has already led to fewer jobs: past savings, weighted by the reaction time."""
    # Nearly no delay: saved time counts at once.
    if reaction < 0.05:
        return time_saved(i, year, speed, ability)
    # Look back in steps of three months. Recent savings count more than old ones, and k is this weight.
    # At the end, a / w is the weighted average.
    step = 0.25
    a = w = 0.0
    for n in range(math.ceil(8 * reaction / step)):
        u = (n + 0.5) * step
        k = math.exp(-u / reaction)
        a += k * time_saved(i, year - u, speed, ability)
        w += k
    return a / w


@lru_cache(maxsize=None)
def job_cuts(i: int, year: int, speed: float, ability: float, protection: float, reaction_time: float,
             absorb: float, concentration: float) -> tuple[float, float]:
    """Jobs cut through AI in one year, and the part of them cut by dismissal (thousand)."""
    # Some of the saved time does not lead to fewer jobs, for example because the law protects them.
    # factor: the part that does lead to fewer jobs.
    p = PROFESSIONS[i]
    factor = 1 - protection / 100 * (1 - p.job_cut_factor)
    # Share of the people in this profession who retire in this year.
    retire = _Y["retirements"][min(8, max(0, year - FIRST_YEAR))] * p.share_retiring / p.jobs
    cut = dismissed = 0.0
    # Each kind of employer is calculated separately, then the results are added up.
    for share, h in zip(_EMPLOYER_MIX[i], d.EMPLOYERS):
        # lag: the delay in years. c: jobs that this employer group cuts in this year (used time now minus one year ago).
        lag = h.reaction_years * reaction_time / 100
        c = p.jobs * share * factor * (_saved_and_used(i, year + 0.5, speed, ability, lag)
                                       - _saved_and_used(i, year - 0.5, speed, ability, lag))
        # People who leave anyway, by retirement or by changing jobs. If enough people leave, nobody must be dismissed.
        leave = retire + h.quits * absorb / 100
        if h.size:                      # small firms: nobody may leave in the year in which the job is cut
            part = (1 - h.owners) * math.exp(-leave * h.size)
        else:                           # large firms: cuts are concentrated in some firms
            rate = c / (p.jobs * share or 1)
            part = max(0, 1 - leave * concentration / 100 / rate) if rate > 0 else 0
        cut += c
        dismissed += c * part
    return cut, dismissed


# The heart of the program. One loop over nine years. In each year, ten steps change the gap of each profession.
# The result of one year is the start of the next year. This is how the forces influence each other.
# ------------------------------------------------------------------------ model
def run(p: Parameters = Parameters(), **changes) -> list[YearResult]:
    """Run the model. Returns one result per year, 2027 to 2035.

    >>> round(run()[-1].balance)
    -173
    """
    if changes:
        p = replace(p, **changes)
    # path without the reaction of young people: needed to find the additional shortage it causes
    reference = [r.gap for r in run(replace(p, avoid=0))] if p.avoid else None

    # Start: no gap, everybody has a job. Each list has 17 numbers, one for each profession.
    gap = [0.0] * N
    supply = [x.jobs for x in PROFESSIONS]
    forces = dict.fromkeys(FORCES, 0.0)
    # People after a dismissal, by profession and by six age groups: "searching" for a job, or "left" the labour market.
    searching = [[0.0] * 6 for _ in range(N)]
    left = [[0.0] * 6 for _ in range(N)]
    searching_total = 0.0
    # Memory for the next year: immigrants so far, jobs lost through less spending, share of people without work.
    migrants = slump = idle = 0.0
    # Pay in each profession compared with the start, in %, and its history. Young people react to it later.
    pay_index, pay_history = [0.0] * N, []
    out = []

    # Helper: split a total between the professions, add it to the gap, and note it in the list of forces.
    def spread(name, total, weights):
        forces[name] += total
        for i in range(N):
            gap[i] += total * weights[i]

    # ------------------------------------------------ one round = one year
    for t, year in enumerate(YEARS):
        before = gap[:]

        # 1. young people start to work, older people retire
        # More beginners than retirements: the gap goes up. More retirements than beginners: the gap goes down.
        beginners = _beginners(p, t, year, pay_history)
        for i, x in enumerate(PROFESSIONS):
            v = beginners[i] - _Y["retirements"][t] * x.share_retiring
            gap[i] += v
            forces["ageing"] += v

        # 2. immigrants, working hours, commuters
        # Not all immigrants work: children and other family members come, too.
        immigrants = p.immigration * d.IMMIGRANTS_WORKING
        migrants += p.immigration
        spread("immigration", immigrants, W_IMMIGRANTS)
        # Shorter working hours have the same effect as fewer people.
        spread("hours", p.hours / 100 * JOBS, W_JOBS)
        spread("commuters", p.commuters, W_JOBS)
        # Until here, only the number of people changed. "supply" keeps this number.
        for i in range(N):
            supply[i] += gap[i] - before[i]
        # Immigrants also buy things, rent flats and see a doctor. This creates jobs, so the gap goes down again.
        spread("immigration", -immigrants * p.immigrant_spending / 100, W_JOBS)

        # 3. AI saves work
        saved_jobs = 0.0
        dismissals = [0.0] * N
        # In health and teaching, saved time goes to patients and pupils. These professions lose no jobs, except in a test.
        for i, x in enumerate(PROFESSIONS):
            if x.saved_time_stays and not p.health_cuts:
                continue
            cut, dismissals[i] = job_cuts(i, year, p.ai_speed, p.ai_ability, p.protection, p.reaction_time,
                                          p.absorb, p.concentration)
            # Fewer jobs are needed, so the gap goes up.
            gap[i] += cut
            saved_jobs += cut
        forces["ai"] += saved_jobs

        # 4. after a dismissal: some people search for a new job, some stay without work
        for i, x in enumerate(PROFESSIONS):
            if x.saved_time_stays and not p.health_cuts:
                continue
            dz = dq = 0.0
            # lost: people of this age group who lose their job. stay: the share who stop working.
            for j, a in enumerate(d.AGE_GROUPS):
                lost = dismissals[i] * _AGE_MIX[i][j]
                stay = min(1, a.leaves * p.exit_rate / 100)
                # h: how many times a year a person would find a job. k: share of the people who still search after one year.
                h = 12 / a.months * p.find_rate / 100
                k = math.exp(-h)
                # z: people who search at the end of the year = still searching from before + new ones who have not found a job yet.
                # q: people who stopped working. Over the years they reach the age of 65 and no longer count.
                z = searching[i][j] * k + (1 - stay) * lost * (1 - k) / h
                q = left[i][j] * math.exp(-1 / a.years_to_65) + stay * lost
                dz += z - searching[i][j]
                dq += q - left[i][j]
                searching[i][j], left[i][j] = z, q
            # These people are not available for a job now, so the gap goes down.
            gap[i] -= dz + dq
            supply[i] -= dz + dq
            searching_total += dz
            forces["search"] -= dz
            forces["exit"] -= dq

        # 5. robots, and new demand through lower prices
        # Robots replace the same number of jobs every year, over nine years.
        robots = p.robots / 9
        if robots:
            for i in range(N):
                gap[i] += robots * W_ROBOTS[i]
        # Work gets cheaper, prices fall, customers buy more, and this creates new jobs in all professions.
        spread("demand", -(saved_jobs + robots) * p.pass_through / 100 * d.SPENDING_LOOP, W_JOBS)

        # 6. people without work spend less; growth and care create jobs
        # "idle" is the share of people without work in the year before. They earn less, so shops and firms sell less.
        # Only the change since the year before is added.
        s = idle * JOBS * p.income_loss / 100 * d.SPENDING_LOOP
        spread("slump", s - slump, W_JOBS)
        slump = s
        # If many people have no work, the economy grows more slowly. At "growth_stop" % it stops growing.
        spread("growth", -p.growth * max(0, 1 - idle * 100 / p.growth_stop), W_GROWTH)
        spread("care", -p.care, W_CARE)

        # 7. open manager jobs are filled by promotion
        # Firms fill open manager jobs with their own people. The gap moves from the managers to the other professions.
        v = max(0, -gap[MANAGERS])
        if v:
            gap[MANAGERS] += v
            supply[MANAGERS] += v
            for i, w in enumerate(W_PROMOTION):
                gap[i] -= v * w
                supply[i] -= v * w

        # 8. pay rises where workers are missing, and employers then want fewer workers
        for i, x in enumerate(PROFESSIONS):
            # Workers are missing: pay rises. For firms, workers get more expensive, so they manage with fewer.
            # min(...): higher pay can close the gap, but it can never turn a shortage into a surplus.
            if gap[i] < 0:
                v = min(-gap[i], d.DEMAND_ELASTICITY * p.pay / 100 * x.jobs)
                gap[i] += v
                forces["pay"] += v
                pay_index[i] += v / (d.DEMAND_ELASTICITY * x.jobs) * 100
        # Only if fewer young people choose AI-exposed jobs: compare with the same calculation without this reaction.
        # A bigger shortage than there brings an additional pay rise, a smaller one brings less.
        if reference:
            for i, x in enumerate(PROFESSIONS):
                if gap[i] >= 0:
                    continue
                extra = 100 * (gap[i] - reference[t][i]) / x.jobs
                rise = -p.pay_reaction * extra / p.pay_reference
                if extra >= 0:
                    rise = -min(p.pay, -rise)
                v = min(-gap[i], d.DEMAND_ELASTICITY * rise / 100 * x.jobs)
                gap[i] += v
                forces["pay"] += v
                pay_index[i] += v / (d.DEMAND_ELASTICITY * x.jobs) * 100
        # Keep the pay of this year. Three years later, it changes the choice of young people.
        pay_history.append(pay_index[:])

        # 9. some people change from fields with too many workers to fields with too few
        # up: too many workers. down: missing workers. Only a part (15%) of the surplus moves each year, and never more people
        # than there are open jobs.
        up, down = [max(0, v) for v in gap], [max(0, -v) for v in gap]
        many, few = sum(up), sum(down)
        moving = min(many * p.move / 100, few)
        if moving > 0:
            for i in range(N):
                v = -moving * up[i] / many + moving * down[i] / few
                gap[i] += v
                supply[i] += v

        # 10. results of the year
        # Share of people without work: too many in their profession, or still searching. Used in step 6 of the next year.
        many, few = sum(max(0, v) for v in gap), sum(max(0, -v) for v in gap)
        idle = (many + searching_total) / sum(supply)
        saved, gdp = _output(p, t, year, gap, supply)
        out.append(YearResult(year, gap[:], many - few, saved, gdp, dict(forces)))
    return out


def _beginners(p: Parameters, t: int, year: int, pay_history: list[list[float]]) -> list[float]:
    """Young people who start in each profession in one year."""
    # Normal case: the beginners choose their profession as today.
    new = [_Y["beginners"][t] * x.share_beginners for x in PROFESSIONS]
    if not p.avoid or year < p.avoid_from:
        return new
    # The total stays the same. Only the choice changes. Pay from three years ago makes a profession more or less attractive.
    total = sum(new)
    pay = pay_history[max(0, t - p.choice_delay)]
    attract = [(1 + v / 100) ** p.choice_elasticity for v in pay]
    # fewer start in the AI-exposed fields ...
    moved = 0.0
    for i, x in enumerate(PROFESSIONS):
        if x.ai_exposed:
            q = new[i] * p.avoid / 100
            new[i] -= q
            moved += q
    # ... and all of them start in other fields, by size and pay
    w = [0 if x.ai_exposed or i == MANAGERS else new[i] * attract[i] for i, x in enumerate(PROFESSIONS)]
    new = [v + moved * wi / sum(w) for v, wi in zip(new, w)]
    # better pay attracts more beginners; the total does not change
    z = [0 if i == MANAGERS else v * attract[i] for i, v in enumerate(new)]
    rest = total - new[MANAGERS]
    return [new[i] if i == MANAGERS else rest * v / sum(z) for i, v in enumerate(z)]


def _output(p: Parameters, t: int, year: int, gap: list[float], supply: list[float]) -> tuple[float, float]:
    """Share of time saved by AI, and change of real GDP since 2026."""
    # GDP grows with four things: more people, more of them at work, more output per hour through AI, and normal
    # productivity growth. Each profession counts with its pay.
    with_ai = at_work = full = start = saved = 0.0
    for i, x in enumerate(PROFESSIONS):
        s = time_saved(i, year + 0.5, p.ai_speed, p.ai_ability)
        saved += x.jobs * s / JOBS
        # People who really have a job.
        working = supply[i] - max(0, gap[i])
        # With AI, one hour of work brings more. Example: 10% of the time saved = 1 / 0.9 = 11% more output per hour.
        with_ai += x.median_pay * working * (1 - x.ai_start) / (1 - s)
        at_work += x.median_pay * working
        full += x.median_pay * supply[i]
        start += x.median_pay * x.jobs
    gdp = (full / start) * (at_work / full) * (with_ai / at_work) ** d.LABOUR_SHARE \
        * (1 + p.productivity / 100) ** (t + 1) - 1
    return saved, gdp


# ------------------------------------------------------------------ results in percent
def gap_percent(result: YearResult) -> dict[str, float]:
    """Gap of each profession in % of today's jobs."""
    return {x.name: 100 * g / x.jobs for x, g in zip(PROFESSIONS, result.gap)}


def group_percent(result: YearResult) -> dict[str, float]:
    """Gap of the three groups of professions in % of today's jobs."""
    out = {}
    for g in ("people", "hands", "information"):
        ix = [i for i, x in enumerate(PROFESSIONS) if x.group == g]
        out[g] = 100 * sum(result.gap[i] for i in ix) / sum(PROFESSIONS[i].jobs for i in ix)
    return out
