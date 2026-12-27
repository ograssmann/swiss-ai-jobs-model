"""Jobs and workers in 17 Swiss professions until 2035: AI, ageing and immigration in one model."""
# HOW TO READ THE CODE
# 1. data.py         the input data: professions, population, employers, age groups
# 2. model.py        the calculation for ONE scenario, year by year. Start here: it is written step by step
# 3. ensemble.py     the same calculation for thousands of scenarios at once (faster, but harder to read)
# 4. uncertainty.py  the 33 uncertain inputs: their ranges, the random scenarios, the test with the past
# 5. statements.py   how often each key statement of the report is true
# 6. cli.py          the commands for the terminal

# The most important word is GAP = people who can work minus jobs that must be filled, in thousand people.
# Minus: workers are missing. Plus: too many workers.
from .model import PROFESSIONS, Parameters, YearResult, gap_percent, group_percent, run

__version__ = "1.0.0"
__all__ = ["PROFESSIONS", "Parameters", "YearResult", "gap_percent", "group_percent", "run"]
