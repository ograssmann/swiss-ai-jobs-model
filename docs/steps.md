# Steps of the model

Ranges, tests and limits: [`methods.md`](methods.md).

The unit is one thousand people. `gap < 0` means that workers are missing, `gap > 0` that there are too many. The gap of
a year starts from the gap of the year before. The vacancies and the unemployed of today are the starting point.

## Steps in each year (`model.run`)

| Step | Calculation |
|---|---|
| Young people, retirements | People who reach working age or 65 (UN), multiplied by the share who work today, split by the age mix of each profession |
| Immigration | `immigration` × 62% who work, in the same kinds of jobs as foreigners today. 100 of them create `immigrant_spending` = 40 jobs through their spending |
| Hours, commuters | `hours` = −0.3% a year, `commuters` = 5,000 a year, spread by size |
| AI | Time saved follows an S-curve: `limit / (1 + exp(−z))`, `z = logit(start / limit) + 0.2017 × ai_speed × (year − 2026.5)`. The limit is the share of tasks open to AI, multiplied by `ai_ability` |
| Job cuts | Saved time becomes fewer jobs after the reaction time of the employer (1 to 5 years), reduced for protected jobs. In health and teaching, the time stays with patients and pupils, unless `health_cuts` is true |
| Dismissals | Small firms dismiss if nobody leaves in the same year. Large firms concentrate their cuts in 18% of the firms. Part of the people stay without work, by age |
| Robots | `robots` / 9 a year, spread over manual jobs and care |
| New demand | Savings × 73% spent × 78% in Switzerland × 71% paid to workers = 40% of the saved jobs come back |
| Growth, care | 13,000 and 3,400 jobs a year. Growth stops if more than 3% of the workers have no work |
| Promotion | Open manager jobs are filled from other professions, by size |
| Pay | Where workers are missing, pay rises by an additional 0.5% a year. 1% more pay lowers demand by 0.55% |
| Changes | 15% of the surplus workers change to a field with a shortage |

## Choice of young people

With `avoid` = 50, half as many young people start in the five fields most open to AI (office, IT, business,
engineering and science, law and culture) from 2030 on. All of them start in other fields instead, by size and pay.
Compared with the same run without this reaction, pay rises faster in fields that become scarcer: 0.5% a year for each
3.5% of additional shortage. 1% more pay brings 1% more beginners three years later (`choice_elasticity`, derived from
Schweri and Hartog 2015; French students react much less, Beffy et al. 2012).

## Values

The values in the table are the middle values. The 33 uncertain inputs with their ranges are in `src/swiss_ai_jobs/data/priors.csv`.

## Checks

- The code for one scenario (`model.py`) and the code for many scenarios (`ensemble.py`) give the same results (`tests/test_ensemble.py`).
- All forces add up to the balance.
- Test with past data: see [`methods.md`](methods.md).
