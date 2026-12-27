# Method, tests and limits

For data scientists and reviewers. The order follows the ODD protocol for simulation models (Grimm et al. 2020,
[doi 10.18564/jasss.4259](https://doi.org/10.18564/jasss.4259)).

## 1. Purpose

How many workers will be missing, or too many, in 17 groups of professions in Switzerland until 2035, and how certain is this?
The model compares forces and ranges. It does not forecast single years.

## 2. State variables and scales

`G[i, t]`: gap in profession `i` at the end of year `t`, thousand people. `G < 0`: workers are missing.
17 professions (all jobs, 4.89 million), yearly steps, 2027 to 2035. Region, qualification and firms are not separate units;
four types of employers differ in size, reaction time and share of people who leave.

## 3. Process of one year

```
G[i,t] = G[i,t-1]
       + young[i,t] - retired[i,t]                       population by age (UN) x share who work x age mix of the profession
       + immigrants[i,t] + commuters[i,t] + participation[i,t]
       - hours[i,t]                                      fewer hours per person need more people
       - (growth + care + immigrant spending + lower prices)[i,t]
       + AI[i,t] - search[i,t] + robots[i,t]             search: dismissed people who look for work or leave
       + promotion[i,t] + pay[i,t] + moves[i,t]          reactions to the gap, in this order
       + error[t] x size[i] + shift[i] / 9
```

- AI: saved share of working time `s = L / (1 + exp(-z))`, `z = logit(s0 / L) + 0.2017 x ai_speed x (year - 2026.5)`,
  `L = limit[i] x ai_ability / 50`. Jobs fall after an exponential delay, multiplied by the job cut factor (protection).
  In health and teaching, only the share `health_cuts` of the saved time leads to fewer jobs.
- Pay: `min(max(0, -G), demand_elasticity x pay/100 x jobs)`.
- Moves: `move` % of the surplus workers go to fields with a shortage, as long as there is one.
- Growth stops gradually when the share without work reaches `growth_stop`.

Code: `ensemble.py`. Details of each step: [`steps.md`](steps.md).

## 4. Uncertainty

- 33 inputs. Distribution, values, basis and source of each: `src/swiss_ai_jobs/data/priors.csv`. This file drives the code.
- Basis: 10 inputs from data or a study, 11 with a source for the middle and a width set by the author, 12 judgements.
- 24 random errors: 8 for main groups of occupations, 16 for single professions (half of the variance each). They move jobs
  between professions and do not change the total.
- Sampling: 16,384 points of a scrambled Sobol sequence in 57 dimensions.
- Dependence: Gaussian copula, 0.5 among AI speed, AI ability, robots and job cuts in care and schools, 0.4 between growth and immigration.
- Error of the total: normal, standard deviation 37,000 after five years (from the backtest), growing with the square root of time.
- Error by profession: 12% of the jobs in nine years (backtest). The share `shift_size` of it becomes a gap, because in reality
  people follow the jobs. `shift_trend` mixes a repetition of the past with a random direction.

A share of the scenarios is a subjective probability. It holds if the ranges and the structure of the model are right.
Words follow the IPCC guidance note (Mastrandrea et al. 2010): likely 66 to 100%, more likely than not above 50%.

## 5. Results (`results/`)

| File | Content |
|---|---|
| `cases_2030.csv`, `cases_2035.csv` | main calculation and what-if cases (one or more inputs fixed): total, statements |
| `cases_by_profession_2035.csv` | median gap by profession in each case, % of the jobs |
| `professions.csv`, `kinds_of_work.csv`, `by_year.csv`, `histogram_2035.csv` | distributions |
| `forces_2035.csv` | mean contribution of each force; the sum is the mean gap |
| `sensitivity_2035.csv` | Sobol indices |
| `robustness_2035.csv`, `seeds_2035.csv` | variants of the method, other random seeds |
| `backtest.csv`, `weighted_by_fit.json` | test with the past |
| `inputs.csv` | 10%, 50% and 90% quantile of each input |

Statements: `s1` more jobs than people; `s2` at most one profession with a surplus of 2.5% or more; `s3` work with people and work with
hands both lack at least 0.5%; `s4` people are safer than information; `s5` information lacks at least 0.5%.

### Key statements (page 5 of the report)

Code: `src/swiss_ai_jobs/statements.py`, run with `examples/statements.py`. Results: `statements.csv` (2030 and 2035, five cases),
`statements_robustness_2035.csv` (18 variants), `statements_by_profession.csv`.

| | True if | Limits |
|---|---|---|
| `mass` | at least 5% of all workers are too many in their profession, or laid off through AI and still without work | the limit of 5% is an own choice |
| `n1` | outside manual work, fewer jobs open than young people start. Openings: retirements plus change of jobs since 2026 | counts all openings, not entry-level jobs; competition from immigrants and people who change jobs is left out |
| `n2` | more jobs than people, if AI stays as in 2026 and no further robots are used | |
| `n3` | health, care and teaching together lack at least 0.5% of the workers | average of four professions |
| `n4` | real GDP per person grows by at least 0.8% a year, the average of 2010 to 2025 (SECO, 22nd report of the Observatory) | assumes that all saved time becomes output. `n4_strict` counts only the work of cut jobs: 40% instead of 71% |
| `n5` | a profession has fewer than 2.5% too many workers; average of 17 professions | `n5_all` (all 17 at once): 65%; lowest: trades 78% |

The report uses `mass`, `n1`, `n5` and, from section 5, `s1`, `s4`, `s5`. The others (`n2`, `n3`, `n4`) are kept for other publications.

GDP per person = work of the people with a job, weighted with median pay, times the gain from AI to the power of the labour share (0.71),
times normal productivity (0.6 to 1.6% a year, most likely 1.1%, own range), divided by the population. Total GDP reaches its growth since 2010
(1.8% a year) in only 38% of the scenarios, because the population grows more slowly. The GDP part was not tested with the past.

## 6. Checks

1. Code: forces add up to the gap; the code for many scenarios gives the same results as the detailed code in 12 scenarios.
2. Sampling error: eight other seeds change the shares by less than one percentage point and the median by less than 3,000.
3. Past: start in 2015 with the real migration and commuters. Total 2015 to 2025: -20,000, observed -12,000. Six overlapping five-year
   periods: typical error 37,000, against 48,000 for the rule "nothing changes". 6 of 7 periods lie in the 80% range. This is **not**
   independent evidence, because the size of the error comes from the same periods.
4. Past, by occupation: the model expects growth in all nine groups. Clerical work (-11%), trades (-18%) and farming (-26%) fell.
5. Weighting: if scenarios count by their fit to 2015-2020 and 2020-2025, the share with a shortage rises from 77% to 79%.
6. Sensitivity: first-order indices (Saltelli et al. 2010) and total indices (Jansen 1999), 2,048 base points, inputs independent,
   bootstrap errors. AI speed about 30% of the variance of the total, immigration 17%, hours 12%.
7. Robustness: 18 variants. The share with a shortage stays between 54% and 92%. The other statements fall below 50% in at least one
   variant, except `s2` (lowest value 56%).

## 7. Limitations

- One author set the ranges. There was no structured elicitation with several experts. This is the largest weakness.
- One decade of data for the test; the reaction of pay is supported by this decade only (without it: -102,000).
- The Eurostat survey changed in 2021, which can explain a part of the changes by occupation.
- US data for task scores, speed of AI and growth by profession.
- The unemployed are spread by size of the profession, vacancies by the rate of the main sector.
- Partial equilibrium: wages, prices and immigration react in a simple way. No recession, no change of the law, no new professions.
- The analysis and the code were prepared with Claude, a model of the AI company Anthropic. This is a possible conflict of interest.

Before a submission to a journal: ranges from 10 to 20 experts, a second test with older data, and a replication by a person who
was not involved.

## 8. Reproduce

```bash
pip install -e ".[full]"
python examples/results.py       # about five minutes on two cores, fixed seeds
```
