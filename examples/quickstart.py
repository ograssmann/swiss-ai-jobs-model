"""Three questions to the model. Run: python examples/quickstart.py (needs numpy and scipy)"""
import numpy as np

from swiss_ai_jobs import uncertainty as U

points = U.points(4096)                                        # 4,096 scenarios, a fast look; the report uses 16,384


# Calculates one question and prints the answer. "fixed" are the inputs you decide yourself. All others vary.
# total: gap for all professions in 2035, one number for each scenario. Minus means: workers are missing.
def show(question, **fixed):
    total = U.outputs(U.simulate(U.inputs(points, **fixed))[:, -1])["total"]
    print(f"{question}\n  middle scenario {np.median(total):+.0f},000 workers; more jobs than people in {100 * (total < 0).mean():.0f}% of the scenarios")


# Change these lines, or add your own question.
show("How many workers are missing in 2035?")
show("What if AI is twice as fast?", ai_speed=2)
show("What if only 30,000 immigrants come each year?", immigration=30)
