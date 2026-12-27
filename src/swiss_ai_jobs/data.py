"""Input data: 17 professions, population by year, employers, job loss by age."""
from __future__ import annotations

import csv
from dataclasses import dataclass
from importlib import resources


# ------------------------------------------------------------------ professions
# One line of the table professions.csv. "frozen" means: nobody can change the values by mistake.
@dataclass(frozen=True)
class Profession:
    name: str
    group: str                    # people, hands, information, managers
    jobs: float                   # thousand people at work, 2025
    ai_limit: float               # highest share of working time AI can save (if ai_ability = 50)
    ai_start: float               # share of working time saved by AI in mid-2026
    share_retiring: float         # share of all retirements
    share_beginners: float        # share of all young people who start to work
    median_pay: float             # francs a month, full-time
    saved_time_stays: bool        # health and teaching: saved time goes to patients and pupils
    job_cut_factor: float         # part of the saved time that can lead to fewer jobs (protection)
    growth_weight: float          # weight in economic growth
    share_public_admin: float     # share of jobs in public administration
    share_health_education: float # share of jobs in health and education
    ai_exposed: bool              # one of the five fields most open to AI


# Reads one CSV file from the folder "data", line by line. Each line becomes a small dictionary: column name -> value.
def _rows(name: str):
    with resources.files(__package__).joinpath("data", name).open(encoding="utf-8") as f:
        yield from csv.DictReader(f)


# Turns professions.csv into a list of 17 professions.
def load_professions() -> list[Profession]:
    out = []
    for r in _rows("professions.csv"):
        # All columns except the name and the group are numbers.
        num = {k: float(v) for k, v in r.items() if k not in ("profession", "group")}
        out.append(Profession(
            r["profession"], r["group"], num["jobs_thousand"], num["ai_limit"], num["ai_start"],
            num["share_retiring"], num["share_beginners"], num["median_pay_chf"],
            bool(num["saved_time_stays"]), num["job_cut_factor"], num["growth_weight"],
            num["share_public_admin"], num["share_health_education"], bool(num["ai_exposed"])))
    return out


# Population, retirements and beginners for each year. The first line (2026) has the population only.
def load_years() -> dict[str, list[float]]:
    rows = list(_rows("years.csv"))
    return {
        "population": [float(r["population_thousand"]) for r in rows],              # 2026 to 2035
        "retirements": [float(r["retirements_thousand"]) for r in rows[1:]],        # 2027 to 2035
        "beginners": [float(r["beginners_thousand"]) for r in rows[1:]],            # 2027 to 2035
    }


# ------------------------------------------------------------------ fixed numbers from studies
# Speed of AI: slope of the S-curve per year, fitted to US surveys of working time saved (St. Louis Fed)
AI_SLOPE = 0.20172113029908548
# Share of net immigrants who work
IMMIGRANTS_WORKING = 0.62

# Example: AI saves 100 francs of labour cost. Prices fall by the same amount. People spend 73% of what they save,
# 78% of this in Switzerland, and 71% of this pays for work. Together: 0.40, so 100 saved jobs create 40 new jobs.
# How saved labour cost comes back as demand: share spent x share spent in Switzerland x share paid to workers
SPENT, DOMESTIC, LABOUR_SHARE = 0.7274, 0.7784, 0.712
SPENDING_LOOP = SPENT * DOMESTIC * LABOUR_SHARE

# 1% more pay lowers the demand for workers by 0.55% (Lichter et al. 2015)
DEMAND_ELASTICITY = 0.55


# ------------------------------------------------------------------ employers
# Small firms react fast. The public sector reacts slowly. This decides how fast saved time leads to fewer jobs.
@dataclass(frozen=True)
class Employer:
    name: str
    size: float           # average number of people (0: large, no whole-person limit)
    owners: float         # share of people who own the firm
    quits: float          # job changes a year without dismissals
    reaction_years: float # years until saved time leads to fewer jobs (own assumption)


# Values: name, size, share of owners, normal job changes a year, years until the firm reacts.
EMPLOYERS = [
    Employer("Private, 1 to 9 people", 2.1, 0.57, 0.128, 1),
    Employer("Private, 10 to 49 people", 19, 0, 0.128, 1),
    Employer("Private, 50 or more people", 0, 0, 0.128, 2.5),
    Employer("Public administration", 0, 0, 0.07, 5),
    Employer("Health and education", 0, 0, 0.106, 3),
]
# The 1st, 2nd and 3rd number belong to the first three employers above.
# Private jobs by size of firm (STATENT 2023)
PRIVATE_SPLIT = (0.247, 0.211, 0.542)


# ------------------------------------------------------------------ age groups
# Older people need more time to find a new job, and more of them stop working.
@dataclass(frozen=True)
class AgeGroup:
    people: float        # thousand people at work
    leaves: float        # share who stay without work after a job loss
    months: float        # months until a new job
    years_to_65: float


# From young to old. The last two groups are 55 to 59 and 60 to 64.
# Values: people, share who stop working after a job loss, months of search, average years until 65.
# After a job loss: under 60 Fluder et al. (2017); from 60 Oesch and Baumann (2015)
AGE_GROUPS = [
    AgeGroup(542.6, 0.058, 9, 99), AgeGroup(1016.7, 0.098, 10, 99), AgeGroup(1124.8, 0.114, 11, 99),
    AgeGroup(1047.7, 0.154, 13, 99), AgeGroup(533.2, 0.261, 15, 7.5), AgeGroup(621, 0.54, 79, 2.5),
]

# ------------------------------------------------------------------ immigrants
# The official statistics use nine main groups of occupations. The two tables below connect them to the 17 professions.
# Jobs of foreigners by main group of occupations, percent (BFS, 2023)
IMMIGRANT_JOBS = {1: 8.1, 2: 25.2, 3: 12.9, 4: 9.5, 5: 15, 6: 0.6, 7: 10.8, 8: 5.8, 9: 12}
# Main groups (ISCO-08, first digit) behind each profession
# Example: 80% of the IT specialists belong to main group 2 (academic), 20% to main group 3 (technicians).
ISCO = {
    "Office, logistics clerks": {4: 1}, "IT specialists": {2: 0.8, 3: 0.2},
    "Business specialists": {2: 0.47, 3: 0.53}, "Managers": {1: 1}, "Engineers, scientists": {2: 1},
    "Engineering technicians": {3: 1}, "Law, social work, culture": {2: 0.49, 3: 0.51},
    "Sales, security": {5: 1}, "Teachers": {2: 1}, "Doctors, nurses, therapists": {2: 1},
    "Medical assistants": {3: 1}, "Care, childcare": {5: 1}, "Hospitality, hair, caretakers": {5: 1},
    "Drivers, machine operators": {8: 1}, "Trades, construction": {7: 1}, "Farming": {6: 1},
    "Cleaners, helpers": {9: 1},
}
# ------------------------------------------------------------------ lists of professions
# Professions in which robots can do manual work
ROBOT_FIELDS = ("Medical assistants", "Care, childcare", "Hospitality, hair, caretakers",
                "Drivers, machine operators", "Trades, construction", "Farming", "Cleaners, helpers")
# Open manager jobs are not filled from these professions
NO_PROMOTION = ("Managers", "Cleaners, helpers", "Drivers, machine operators", "Farming")
