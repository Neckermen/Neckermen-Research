"""NKR-PRP-009: the price of believing the wrong chance, and the price of learning it on the way."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _check import save

from math import log2

xlog = lambda a, b: a * log2(b) if a else 0.0
entropy = lambda p: -xlog(p, p) - xlog(1 - p, 1 - p)
cost = lambda p, q: -xlog(p, q) - xlog(1 - p, 1 - q)

grid = [i / 100 for i in range(1, 100)]
for p in grid:
    assert min(grid, key=lambda q: cost(p, q)) == p
    assert all(cost(p, q) >= entropy(p) - 1e-12 for q in grid)
curve = [[q, round(cost(0.9, q), 4)] for q in [i / 20 for i in range(1, 20)] + [0.97, 0.99]]

# A learner that starts knowing nothing: chance of a one = (ones + 1/2) / (seen + 1).
# Its total depends only on how many zeros and ones there were, never on their order.
N, worst = 1000, 0.0
row = [0.0]
for n in range(1, N + 1):
    new = [0.0] * (n + 1)
    for ones in range(n + 1):
        new[ones] = row[ones - 1] - log2((ones - 0.5) / n) if ones else row[0] - log2((n - 0.5) / n)
    row = new
    for ones in range(n + 1):
        extra = row[ones] - n * entropy(ones / n)
        assert extra <= 0.5 * log2(n) + 1 + 1e-9
        worst = max(worst, extra - 0.5 * log2(n))
known = N * entropy(0.9)
save(__file__, {"entropy_90_10": round(entropy(0.9), 4), "cost_if_believed_50": round(cost(0.9, 0.5), 4), "cost_if_believed_10": round(cost(0.9, 0.1), 4),
                "cost_of_each_belief_when_the_truth_is_0.9": curve, "bits": N, "largest_extra_above_half_log2_n": round(worst, 4),
                "900_ones_in_1000": {"no_model": N, "chance_known_beforehand": round(known, 1), "learned_from_zero": round(row[900], 1)}})
