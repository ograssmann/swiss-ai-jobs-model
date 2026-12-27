# Notes to the report

Background, assumptions and sources for each page of the report.

## Page 2: Maximilian and Marcel

Dedication.

## Page 3: AI changes work. Nobody knows where it leads.

- The first card describes the public debate. It is not a result of this analysis.
- Reports: the head of Anthropic said in May 2025 that AI could remove half of all entry-level office jobs and raise US unemployment to 10 to 20% within one to five years (Axios). In Switzerland, 43% of employees worried about the effect of AI on their own job (EY European AI Barometer, 2025, 500 people asked in Switzerland).
- “Many of these reports look at AI alone” is the assessment of the author. The media were not counted or analysed.
- 33 uncertain inputs: each has a range and a likelihood, see pages 21 and 22.
- 423 input values: 204 for the 17 professions, 28 for population, retirements and beginners, 79 for the ranges of the 33 inputs, 36 for the start and the past shift between professions, 47 for employers and age groups, and 29 for the jobs of immigrants. The 141 values for the test with the past are not included.
- 16,384 scenarios: random combinations of all inputs. In 76% of them, Switzerland has more jobs than people in 2035. The middle scenario has 94,000 missing workers; 80% of the scenarios lie between 264,000 missing and 92,000 too many.
- AI twice as fast: the middle scenario has 3,000 people too many, which is about zero compared with 4.9 million jobs.

## Page 4: AI is one force of many, and they all interact with each other.

Each number is the average of the 16,384 scenarios of the model, in workers, rounded. All numbers: page 11. Number in the middle: the result when all forces are added, including 93,000 workers less needed because pay rises. It is an average; the middle scenario has 94,000 missing.

- AI: jobs that firms no longer need because AI saves working time. The range is wide: 80% of the scenarios lie between 65,000 and 457,000.
- Robots: the same for robots, mostly in manual work.
- Ageing: 853,000 people retire and 513,000 young people start.
- Immigration: people who arrive minus people who leave, only those who work.
- New demand has three causes: AI and robots lower prices, so customers can buy more (104,000 jobs); immigrants also buy goods and services (138,000); older people need more care (32,000).
- The model calculates each year from the result of the year before. A shortage or a surplus in a profession changes pay, the choice of young people (three years later) and the moves between professions. If many people have no work, spending and growth slow down.
- Too many workers: the model has no pay cuts, only no extra rise. About 18% of these people change to a field with a shortage each year.
- Free for other jobs: working time that AI or robots save, counted in workers. Some of these people are dismissed and search for a new job.
- Higher pay: if workers are missing, pay rises. Some firms then manage with fewer people.
- Search and vacancies: people who look for a new job after a job loss or stop working (13,000), and the situation in 2026 (12,000).
- Not shown as numbers: young people can avoid AI-exposed jobs, and these jobs then run short (page 10). Moves between professions change the professions, not the total.

## Page 5: Most likely: young people find jobs in every profession.

Share of the 16,384 scenarios in which each statement is true. It is a probability only as far as the ranges of the inputs are right (pages 21 to 26).

- Words: scale of the IPCC. Very likely: 90 to 100%. Likely: 66 to 100%. Very unlikely: 0 to 10%.
- Statement 1 is true if at least 5% of all workers are too many in their profession, or lost their job through AI and are still without work. The limit of 5% is an own choice. Middle scenario: 0.3%. If AI is twice as fast: 6%.
- Statement 2 is true if fewer jobs open than young people start, in all work except manual work, from 2026 to 2035. Openings: people who retire plus the change in the number of jobs. In the middle scenario, 1.7 jobs open for each young person. Immigrants and people who change jobs also compete for them. This is not counted.
- Statement 3: a profession offers a job if it has fewer than 2.5% too many workers. 92% is the average of 17 professions. All 17 at the same time: 65%. If AI is twice as fast: 84% on average, but only 38% in IT.
- Statement 4: more jobs than people in all professions together. Middle scenario in 2035: 94,000 missing.
- Statement 5: a larger gap, or a smaller surplus, than in work with information. AI at half speed: 24%. Half as many beginners in AI-exposed jobs: 34%.
- Statement 6: average of the group, at least 0.5% missing. AI twice as fast: 17%.

## Page 6: Three kinds of work, three different outlooks.

The 17 professions of the model in three groups. Managers are not in a group, because hardly anybody starts as a manager.

- Jobs for every 10 beginners: jobs that open from 2026 to 2035 (people who retire plus the change in the number of jobs), divided by the young people who start in this group. Middle scenario. If AI is twice as fast: people 17, hands 16, information 11. Example, work with people, average: 16 jobs open for every 10 beginners. 10 go to beginners, 3 to immigrants, commuters and people who change jobs (after shorter working hours), and 3 stay open. In the 39 of 100 scenarios with enough workers, the others fill nearly all of the remaining jobs. This is not counted.
- In 100 scenarios: share of the 16,384 scenarios for 2035. Too few or too many: at least 2.5% of the jobs in the whole group. Enough: everything between.
- Workers missing in the middle scenario: people 3%, hands 1%, information 2% of today’s jobs.
- Minutes saved: lowest and highest profession in each group, 8-hour day, AI at the speed measured so far.
- The groups are averages. Inside each group, the professions differ a lot (page 7).

## Page 7: 17 professions: too few or just enough workers.

Box plot of the 16,384 scenarios. Line: minimum to maximum. Box: 25% and 75% percentile. Black mark: median (50%).

- The minimum and the maximum are single scenarios. They depend on the number of scenarios: with more scenarios, the line becomes longer. The box and the median do not change.
- 80% of the scenarios (10% to 90% percentile): for example −7% to +6% in IT. All values: professions.csv in the repository.
- Enough: between 2.5% too few and 2.5% too many. Smaller gaps close quickly through pay and job changes.
- Many boxes end at 0% because pay and job changes close a small gap or surplus.
- Pay: BFS salary survey 2024. AI minutes: AI at the speed measured so far.

## Page 8: In 8 of 12 scenarios, Switzerland lacks people to fill the jobs.

Each column: 16,384 scenarios with the named input fixed and all others varied. The cells show the median for each profession. The medians of the professions do not add up exactly to the median of all professions.

- 8 of 12: the median shows a shortage of more than 10,000 workers. About balanced: AI fast (+3,000) and half as many beginners with fast AI (+5,000). Too many workers: AI very fast (+98,000) and worst case (+390,000).
- Chance of a shortage: share of the scenarios in the column with more jobs than people.
- Thousands of workers: page 18.

## Page 9: Health, care and farming almost never have too many workers.

- Shares of the 16,384 scenarios. They are probabilities only as far as the ranges of the inputs are right.
- Too many in trades: jobs fell from 2015 to 2025, and robots can do a part of the work. In IT: AI.
- Managers are not shown, because the model fills open manager jobs from other professions.

## Page 10: If young people avoid AI-exposed jobs, these jobs run short too.

What is tested: from 2030 on, 15% or 50% fewer young people start to work in the five fields most exposed to AI (office, IT, business, engineering and science, law and culture). All other inputs vary, only the speed of AI is fixed.

- Reallocation: nobody disappears. All of them start in the other fields, in proportion to the size and the pay of these fields. Management is excluded, because nobody starts there.
- Pay in the avoided fields: pay rises faster where the choice makes workers scarcer. 1% more pay lowers the demand for workers by about 0.55% (Lichter et al. 2015) and brings about 1% more beginners three years later (derived from Schweri and Hartog, 2015; French students react much less, Beffy et al. 2012).
- With AI at the speed measured so far, half as many beginners mean clear shortages in all five fields. With AI twice as fast, the surplus disappears.
- A third: fields with fewer newcomers, 2035, compared with the same scenarios in which pay does not react (15% fewer newcomers: 37%, half as many: 35%).

## Page 11: Ageing is the strongest force, AI and immigrants help most.

Each force is the average over the 16,384 scenarios. The averages add up to the average balance of -86,000. The middle scenario has -94,000, because a few scenarios have many workers too many.

- Ranges (80% of the scenarios), thousand: AI 65 to 457; immigrants 215 to 479; hours -200 to -64; robots 9 to 117; growth -160 to -55.
- Situation in 2026: more vacancies and more unemployed than the average of 2011 to 2019.
- Promotions, moves between professions and the random error have an average of zero in the total.

## Page 12: The model counts the jobs to fill and the people who can fill them.

The example in one sentence: until 2035, about 116,000 office jobs must be filled, but only about 103,000 of these gaps close, so about 13,000 workers are missing. The averages of the forces add up exactly to the average gap.

- The average (2.1%) is a little different from the middle scenario on page 7 (−1.9%).
- People retire, young people start: ages of the population (UN) and of the workers in each profession (Eurostat).
- AI saves work: how much of the work AI can do (Eloundou et al.) and how fast people start to use it (St. Louis Fed). Time saved leads to fewer jobs only after 1 to 5 years.
- More demand: lower prices thanks to AI, and the spending of immigrants. In office jobs, growth adds nothing, because the US forecast sees fewer of them (BLS).
- Other trends: from 2015 to 2025, office jobs fell by 11%, but the model expected +6%. A part of this difference is carried forward.
- Method for data scientists: page 16.

## Page 13: The model gives a direction, not a promise.

- Growth: the model gives 1.5% a year for Switzerland, the same as the IMF expects (World Economic Outlook, October 2026).
- New job titles: Autor et al., 2024.
- The model tends to overstate shortages, because growth, new demand and shorter hours overlap in part.
- It was prepared with Claude, a model of Anthropic, which is one of the AI companies. The model does not depend on any single AI company.
- Test with the past: page 23. Error by profession: typical difference between the model and the observed change of jobs from 2015 to 2025, scaled to nine years.
- Limits for data scientists: page 26.
- Next steps: ask experts for the ranges of the inputs, use a Swiss table of immigrants by profession, and repeat the test with older data.

## Page 14: Five abilities keep their value in every profession.

- The choice of the five abilities and the column “How it is trained” are conclusions of the author. The right column shows the evidence.
- Fewer than 1% of workers need advanced AI skills such as programming or model development (Green and Lamby, 2023, quoted by the OECD).
- The evidence on social skills is not clear: in four EU countries, 20% of managers who use software to manage people say it lowers the need for empathy, 12% say it raises it. The OECD says it is too early for a firm conclusion.
- Protected jobs: the formula of Pizzinelli et al. counts communication, responsibility, physical presence, important decisions, little routine and long training.

## Page 16: The model counts people and jobs year by year, in 16,384 scenarios.

This page follows the usual structure of the documentation of simulation models (ODD protocol).

- G: gap between people who can work and jobs, thousand people. ε: unexplained part of the total (normal, standard deviation 37,000 after five years, growing with the square root of time) and error by profession.
- Young, retired: population by single year of age (UN) times the share who work, split by the age structure of the profession.
- AI: saved time follows limit / (1 + exp(−z)). The slope comes from the US surveys, the limit from the share of tasks open to AI. The time becomes fewer jobs after a delay, reduced for protected jobs. In care and schools, it stays with people unless the input “job cuts” is above zero.
- Demand: growth, care for older people, the spending of immigrants, and lower prices (share of the savings that is spent again).
- Pay: where workers are missing, pay rises by an additional amount each year; the elasticity of labour demand is about −0.55.
- Random errors: 8 for main groups of occupations and 16 for single professions.
- 41 tests run automatically on GitHub.

## Page 17: Known numbers and 33 uncertain inputs give 16,384 scenarios.

The model as a machine: known numbers go in on the left, the dials are turned, and the results come out on the right.

- Known: all jobs in Switzerland, in 17 groups of professions, managers included. Jobs by profession and age (Eurostat, 4.89 million). About 95,000 people retire and 57,000 start to work each year, the average for 2027 to 2035 (UN population by age). Median pay by profession (BFS salary survey 2024). Known does not mean exact: the age at retirement is assumed to stay as today.
- Dials: seven of the 33 inputs. Left and right number: 10% of the values are lower, 10% are higher. Needle: middle value. Robots: share of what robots could do. Job choice: change in the number of young people who start in AI-exposed jobs from 2030. Pay: additional rise where workers are missing.
- Result: balance of workers and jobs in 2035. Middle scenario 94,000 missing. 80% of the scenarios lie between 264,000 missing and 92,000 too many. 195 scenarios (1.2%) lie outside the range of the chart.

## Page 18: Only fast AI would close the gap.

The 12 scenarios show what happens if single inputs are known. They are examples and not equally likely.

- AI twice as fast: about balanced (+3,000), shortage in 49% of the scenarios. So fast AI fills the gap that ageing leaves.
- More immigrants and weak demand come close to balance, too (−16,000 and −17,000).
- “Only” refers to the single changes in this list.
- Many robots: share of the work that robots could do in theory (McKinsey). 18% follows the same speed as AI.
- Weak demand: half of the expected economic growth per person, and half of the savings are passed on as lower prices.
- Worst case: also job cuts in care and schools. All four changes together are very unlikely: +390,000.
- For comparison, AI stays as in 2026: −202,000, shortage in 97%.

## Page 19: Population data are solid, data on the speed of AI are thin.

- The dots are own assessment.
- Retirements: people who reach 65, multiplied by the share who work today. The model does not know the exact retirement age of each profession.
- The AI scores come from US job descriptions of 2023. Swiss tasks can differ, and newer AI can do more.
- Speed of AI: workers report the time themselves. The newest value (1.5%, fourth quarter of 2026) is lower than the one used here.
- There is no good Swiss table of immigrants by detailed profession in the data.

## Page 20: AI will probably save about 5% of working time by 2031.

- New data after this calculation (St. Louis Fed, 22 December 2026): 2.2% in the second, 2.1% in the third and 1.5% in the fourth quarter of 2026. If the value stays low, AI spreads much more slowly than the expected path. One quarter of a survey can also be chance.
- Model: logistic curve, S(t) = limit / (1 + exp(-k x (t - t0))). This is the standard model for the spread of technology.
- Speed k = 0.20 per year, from the share of work hours saved in the US: 1.6% in the third quarter of 2024 and 2.2% in the second quarter of 2026 (St. Louis Fed). Two points only, reported by workers themselves, so the speed is uncertain. Slow and fast use half and twice this speed.
- Limit: 19.3% of working time = average AI score 0.39 on a scale from 0 to 1, x half of the time. New abilities of AI or robots could raise it.
- Start: 2.0% for Switzerland in 2026. This is an assumption. Measured for early 2026: Germany 1.2%, Netherlands 1.7%, United Kingdom 1.8%, United States 2.3% (Bick and others). In Switzerland 41% of employed people used generative AI at work in 2025, about as many as in the US.
- Saved time is not the same as fewer jobs. It can also mean better work, more output or shorter days.
- After 2031 the paths differ so much that they should be read as a range, not as a forecast.

## Page 21: Nine inputs explain most of the uncertainty.

The table is the file priors.csv in the repository. The same file controls the model, so the table and the calculation cannot differ.

- Speed of AI, 1 = US trend since 2023: Speed of AI compared with the US trend of 2023 to 2026 (80% of the values between 0.5 and 2). Source: Bick et al. 2026 (speed 1); width: author.
- Net immigration: Net immigration. Source: BFS 2025 and 2026; mean of 2011 to 2025: 67.
- Working hours per person: Change of working hours per person. Source: BFS 2025.
- Error of the total, 2035: Error of the total that the model cannot explain. Source: 5-year error of 37 times the square root of 9/5.
- Extra pay rise where workers are missing: Additional pay rise where workers are missing. Source: author; checked in the backtest.
- New jobs through economic growth: New jobs through economic growth. Source: economiesuisse 2024.
- Jobs created per 100 immigrants at work: Jobs created by the spending of immigrants. Source: author; BFS 2026.
- Work of robots in 2035: Work done by robots. Source: McKinsey 2026 (25% of the potential = 171).
- Time saved in open tasks: Share of the time in open tasks that AI can save. Source: Eloundou et al. 2024.
- Fewer jobs per 1% more pay: Fewer jobs in % if pay rises by 1%. Source: Lichter et al. 2015.
- More people of working age at work: More people of working age who work. Source: Eurostat 2025 (2015 to 2025: 4).
- More cross-border commuters: More cross-border commuters. Source: BFS 2026 (2015 to 2026: 10).
- Savings passed on as lower prices: Share of the savings that lowers prices. Source: author.
- Savings that create new jobs: Share of the savings that creates new jobs. Source: BFS 2026.
- Shortage at the start, factor: Shortage at the start. Source: Eurostat 2025 (vacancies above the mean of 2011 to 2019).
- Share of net immigrants who work: Share of net immigrants who work. Source: BFS 2024.
- Reaction time of employers (1 to 5 years): Reaction time of employers (100 = 1 to 5 years). Source: author.

## Page 22: The other 16 inputs change the total only a little.

The table is the file priors.csv in the repository. The same file controls the model, so the table and the calculation cannot differ.

- Surplus at the start, factor: Surplus at the start. Source: Eurostat 2025 (unemployed above the mean of 2011 to 2019).
- New jobs for the care of older people: Jobs for the care of older people. Source: Mercay et al. 2021.
- Error by profession that becomes a gap: Part of the error by profession that becomes a gap. Source: Eurostat 2015 to 2025; share: author.
- Strength of the protection of jobs: Strength of the protection of jobs. Source: Pizzinelli et al. 2023.
- Large firms that make the cuts: Share of large firms that make the cuts. Source: author.
- Job changes that absorb cuts: Share of job changes that absorb cuts. Source: author.
- Job cuts from saved time in care, schools: Share of the saved time in health and teaching that leads to fewer jobs. Source: author.
- Unemployment at which growth stops: Unemployment at which growth stops. Source: author.
- Part of this error that repeats the past: 1: same direction as 2015 to 2025; 0: random direction. Source: author.
- Fewer beginners in AI-exposed fields: Fewer beginners in AI-exposed fields from 2030. Source: Goller et al. 2025 (first signs).
- Income lost without work: Income lost without work. Source: author.
- People who stop working after a dismissal: People who stop working after a dismissal (100 = study). Source: Fluder et al. 2017.
- Moves from surplus to scarce fields: Surplus workers who change to a field with a shortage. Source: author; BFS 2024.
- Speed of finding a new job: Speed of finding a new job (100 = study). Source: Fluder et al. 2017.
- Pay reaction where fewer beginners start: Pay reaction where fewer young people start. Source: author.
- Beginners per 1% more pay: Reaction of the choice of young people to pay. Source: Schweri and Hartog 2015; Beffy et al. 2012.

## Page 23: The model is close for the total, but not for single occupations.

- Observed: unemployed (Eurostat, labour force survey) minus vacancies (vacancy rate times jobs).
- Model: only population, migration and commuters are known; everything else has its middle value. With the model’s own values for migration and commuters, the total for 2015 to 2025 would be -84,000 instead of -20,000.
- 80% range: uncertain inputs plus the error of the total. 6 of 7 periods lie inside. This is not independent evidence, because the size of the error was taken from the same periods.
- Without the reaction of pay, the total for 2015 to 2025 would be −102,000. So the test also supports this mechanism, but only for one decade.
- Occupations: rank correlation 0.9 for nine groups, but this is mainly the order of growth, not its size. The Eurostat survey changed in 2021, so a part of the difference can come from the data.
- Weighting the scenarios by their fit to 2015 to 2020 and 2020 to 2025 changes the share with a shortage from 77% to 79%.
- US comparison: sum of absolute differences of employment shares 9.6 (forecast) and 11.5 (simple rule) for the major groups (BLS).

## Page 24: The speed of AI explains about 30% of the uncertainty.

- First-order index: share of the variance that disappears if the input is known. Total index: share that remains if all other inputs are known, so it includes interactions. The estimators are those of Saltelli et al. (2010) and Jansen (1999).
- Design: 2,048 base points, 34 factors, 73,728 model runs. The random errors by profession count as one factor. For this analysis, the inputs are independent, because the indices are not defined clearly for correlated inputs.
- Standard error of the total index (bootstrap): at most 1.2 points for all professions.
- The first-order indices add up to 94% of the variance of the total: the model is nearly additive.
- All values: sensitivity_2035.csv in the repository.

## Page 25: Four of the six answers stay the same in all 18 tests.

- Each row changes one part of the method and leaves the rest as in the main calculation.
- All ranges 50% wider: the distance from the median is multiplied by 1.5. Shares are limited to 0 to 100%.
- Flat ranges: every value between the 2.5% and the 97.5% quantile is equally likely. The median of robots, job cuts in care and AI ability rises, therefore the shortage falls.
- AI 50% faster or half speed: the whole distribution of the speed is moved.
- Pay does not react: this variant does not fit the past (page 23).
- The words follow the IPCC scale.
- Statement 3 is the average of 17 professions. The lowest profession lies between 56% and 92%.
- All values: statements_robustness_2035.csv and robustness_2035.csv in the repository.

## Page 26: The largest weakness: the ranges of the inputs.

- Before a submission to a journal, three things are missing: ranges set by several experts, a second test with older data, and a check of the code by a person who was not involved.
- The analysis and the code were prepared with Claude, an AI model of Anthropic, an AI company. The model does not depend on any single AI company, but this is a possible conflict of interest and has to be named.
- economiesuisse: scenario of November 2024, repeated in 2026. KOF: survey of 103 economists, March 2026, as reported by the SME portal; the definition is not stated there.
- The order of the limitations is the assessment of the author.
