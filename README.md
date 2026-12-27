# Swiss AI jobs model

How many workers will be missing in Switzerland until 2035, and in which professions?

This model combines **AI, robots, ageing, immigration, demand and pay** in one calculation for 17 professions and every
year from 2027 to 2035. It is the basis of the white paper *AI, work and welfare in Switzerland*.

> **Not reviewed.** Other experts have not checked the model yet. It shows directions, not forecasts.

## The report

- [Report as PDF](report/AI-work-and-welfare-in-Switzerland.pdf) (29 pages, December 2026)
- [Notes to each page](report/notes.md): background, assumptions and sources

## Results

16,384 scenarios. 33 uncertain inputs vary at the same time, each with a range and a likelihood.

| | 2030 | 2035 |
|---|---|---|
| Middle scenario | 62,000 missing | 94,000 missing |
| 10% of the scenarios are lower than | 142,000 missing | 264,000 missing |
| 10% of the scenarios are higher than | 8,000 too many | 92,000 too many |
| Switzerland has more jobs than people | 87% | 76% |

Six key statements of the report (page 5):

| Share of the scenarios in which the statement is true | 2030 | 2035 | 18 tests, 2035 |
|---|---|---|---|
| 1. AI is going to lead to mass unemployment | below 1% | 4% | 0 to 12% |
| 2. Young people will struggle to find first work outside manual jobs | 1% | 5% | 0 to 14% |
| 3. In any of the 17 professions, I will most likely find a job in the future (average) | 99% | 92% | 83 to 98% |
| 4. Switzerland will have more jobs than people | 87% | 76% | 54 to 92% |
| 5. Work with people is safer than work with information | 59% | 69% | 32 to 87% |
| 6. Work with information lacks workers too | 76% | 67% | 43 to 90% |

Definitions and code: [`src/swiss_ai_jobs/statements.py`](src/swiss_ai_jobs/statements.py), explained in [`docs/methods.md`](docs/methods.md).

The percentages are shares of the scenarios. They are probabilities only as far as the ranges are right. In 18 tests of the method,
the result "more jobs than people" stays between 54% and 92%.
**Method, tests and limits for reviewers: [`docs/methods.md`](docs/methods.md).**

## Start

Python 3.10 or newer, with numpy and scipy. New to Python? See the step-by-step guide in
[`docs/getting-started.md`](docs/getting-started.md).

```bash
pip install -e ".[full]"
python examples/quickstart.py                           # three questions, a few seconds
python examples/results.py                              # all results, about five minutes
python examples/statements.py                           # the six key statements, about four minutes
```

Your own assumptions, in Python:

```python
import numpy as np
from swiss_ai_jobs import uncertainty as U

inputs = U.inputs(U.points(16384), ai_speed=2, immigration=40)      # two inputs fixed, the other 31 vary
total = U.outputs(U.simulate(inputs)[:, -1])["total"]               # 2035, thousand people, negative = workers are missing
print(np.median(total), (total < 0).mean())
```

## How it works

For each profession and year:

**gap = people who can work − jobs that must be filled**

1. Young people start to work, older people retire.
2. Immigrants and commuters arrive, working hours fall.
3. AI and robots save work. Firms react after 1 to 5 years.
4. Lower prices, economic growth and care for older people create new jobs.
5. Open manager jobs are filled by promotion.
6. Pay rises where workers are missing.
7. Some people change from fields with too many workers to fields with too few.

Each step in detail: [`docs/steps.md`](docs/steps.md).

The model uses **423 input values**: 204 for the professions (`professions.csv`), 28 for population, retirements and beginners
(`years.csv`), 79 for the ranges of the 33 inputs (`priors.csv`), 36 for the start (`start_and_shift.json`), and 76 for employers,
age groups and the jobs of immigrants (`data.py`). Another 141 values are used only for the test with the past (`backtest.json`). Data: [`docs/sources.md`](docs/sources.md).

## Limits

- The speed of AI is taken from US surveys. There is no comparable Swiss series.
- The reaction time of firms, the pay rises and the ranges of many inputs are assumptions of the author.
- Growth, new demand and shorter hours overlap in part, so the model tends to overstate shortages.
- A profession is an average of many jobs. Interest, talent and region are not included.
- The model ends in 2035.

## Files

**New to the code?** Every file explains itself in plain English, step by step. Start with
[`src/swiss_ai_jobs/model.py`](src/swiss_ai_jobs/model.py): it calculates one scenario, year by year.

| Path | Content |
|---|---|
| `src/swiss_ai_jobs/model.py` | the yearly steps, written out for one scenario |
| `src/swiss_ai_jobs/ensemble.py` | the same steps for thousands of scenarios at once |
| `src/swiss_ai_jobs/uncertainty.py`, `data/priors.csv` | the 33 inputs with their ranges, the test with the past |
| `src/swiss_ai_jobs/statements.py` | the key statements of the report, GDP per person |
| `src/swiss_ai_jobs/data.py`, `data/*.csv` | input data |
| `examples/` | scripts that calculate all results |
| `results/` | tables of the published results |
| `report/` | the report as PDF, and the notes to each page |
| `docs/` | step-by-step guide, steps of the model, method and tests, sources |
| `tests/` | automatic checks |

## Authorship and licence

Oliver Grassmann, December 2026. The code and the analysis were prepared with Claude, an AI model of Anthropic.

The code and the result tables have the MIT licence, see [`LICENSE`](LICENSE). The report in `report/` is not covered by it: all rights reserved, quotes with the source are welcome. The input values are
derived from public statistics and studies; the terms of these sources apply.
